#!/bin/bash
# Full rebuild of the board (pcb-workflow-a), with a hard stop at the first failed check.
#
#   bash build_all.sh              schematic -> checks -> placed board -> finish.sh (saved route + patches + widen)
#                                  -> power audit -> fab package (only if the final DRC is clean)
#   bash build_all.sh --no-fab     same, but stop before make_fab.sh (nothing is written to Downloads)
#   bash build_all.sh --reroute    run Freerouting again into a NEW mse_control_passN.ses and finish with it.
#                                  Never makes the fab package: review the result, check patch_tracks.json still
#                                  applies, then make that pass the default in finish.sh.
#
# Environment (optional):
#   KICAD_BIN   KiCad bin folder   (default %LOCALAPPDATA%\Programs\KiCad\10.0\bin, else C:\Program Files\KiCad\10.0\bin)
#   SNIFFI_TOOLS  folder with jre25\ and freerouting\  (default %LOCALAPPDATA%\SniffiPcbTools; only for --reroute)
#   FAB_DEST    deliverable folder for make_fab.sh  (default %USERPROFILE%\Downloads\MSE PCB r1)
#   ALLOW_VIA_IN_PAD=1  rebuild an old route that has autorouted vias in/touching SMD pads with a warning, not a stop
set -euo pipefail
cd "$(dirname "$0")"

FAB=1; REROUTE=0
for a in "$@"; do
  case "$a" in
    --no-fab)  FAB=0 ;;
    --reroute) REROUTE=1; FAB=0 ;;
    *) echo "unknown option: $a"; exit 2 ;;
  esac
done

if [ -z "${KICAD_BIN:-}" ]; then
  for k in "$LOCALAPPDATA/Programs/KiCad/10.0/bin" "/c/Program Files/KiCad/10.0/bin"; do
    [ -x "$k/kicad-cli.exe" ] && KICAD_BIN="$k" && break
  done
fi
K="${KICAD_BIN:?KiCad 10 not found: set KICAD_BIN}"
export KICAD_BIN
KPY="$K/python.exe"
CLI="$K/kicad-cli.exe"
N=mse_control

step() { echo; echo "=== $*"; }
fail() { echo; echo "BUILD STOPPED: $*"; exit 1; }
# run a command, show its output, stop unless the output contains the expected text
expect() {
  local want="$1"; shift
  local out
  out=$("$@" 2>&1) || { echo "$out" | tail -20; fail "'$*' exited with an error"; }
  echo "$out" | tail -8
  grep -qE -- "$want" <<<"$out" || fail "'$*' did not report: $want"
}

"$CLI" version | sed 's/^/KiCad /'

# ---------------------------------------------------------------- 1. circuit
step "1. symbols, footprints, schematic"
expect "wrote mse.kicad_sym" timeout 120 python gen_symlib.py
timeout 120 python gen_fp.py | tail -3
expect "" timeout 120 python gen_sch.py
[ -f $N.kicad_sch ] || fail "gen_sch.py did not write $N.kicad_sch"

step "2. netlist, ERC, netlist == design.py, pads == pins, latch simulation"
timeout 300 "$CLI" sch export netlist --format kicadsexpr -o $N.net $N.kicad_sch >/dev/null
timeout 300 "$CLI" sch erc --severity-all --format json -o erc.json $N.kicad_sch >/dev/null
python - <<'PY' || fail "ERC has errors (erc.json)"
import json, collections, sys
d = json.load(open("erc.json"))
v = [x for s in d.get("sheets", []) for x in s.get("violations", [])]
c = collections.Counter(x["severity"] for x in v)
print("ERC:", c.get("error", 0), "errors,", c.get("warning", 0), "warnings")
for x in v[:10]:
    print("  ", x["severity"], x["type"], x["description"][:80])
sys.exit(1 if c.get("error", 0) else 0)
PY
expect "mismatches: 0$" python check_netlist.py $N.net
expect "^problems: 0$" timeout 120 "$KPY" check_pads.py
# optional behavioural sims: every *_sim.py must print a line "SIM PASS" (or the MSE latch_sim "NEW ... ends ON in 0 of")
for s in *_sim.py; do [ -e "$s" ] || continue; expect "SIM PASS|NEW .*ends ON in 0 of" python "$s"; done

# ---------------------------------------------------------------- 2. placed board
step "3. placed board (placement + hand copper), courtyard overlaps, DRC"
out=$(timeout 300 "$KPY" gen_pcb.py 2>&1) || { echo "$out" | tail -20; fail "gen_pcb.py exited with an error"; }
echo "$out" | grep -E "wrote|courtyard overlaps|^    " | head -20
grep -q "unplaced: \[\]" <<<"$out" || fail "parts not placed (see 'unplaced:' above)"
grep -q "courtyard overlaps: 0$" <<<"$out" || fail "courtyard overlaps"
timeout 600 "$CLI" pcb drc --refill-zones --severity-error --format json -o drc_placed.json $N.kicad_pcb >/dev/null
python - <<'PY' || fail "placed board has DRC errors (drc_placed.json)"
import json, sys
d = json.load(open("drc_placed.json"))
e = [v for v in d.get("violations", []) if v["severity"] == "error"]
print("placed board: DRC errors", len(e), "| unrouted connections", len(d.get("unconnected_items", [])), "(expected before routing)")
for v in e[:10]:
    print("  ", v["type"], v["description"][:80])
sys.exit(1 if e else 0)
PY

# ---------------------------------------------------------------- 3. routing
SES=mse_control_pass2.ses
if [ $REROUTE = 1 ]; then
  step "4a. Freerouting (new pass)"
  T="${SNIFFI_TOOLS:-$LOCALAPPDATA/SniffiPcbTools}"
  J=$(ls -d "$T"/jre25/jdk-*/bin/java.exe 2>/dev/null | head -1) || true
  FR=$(ls "$T"/freerouting/freerouting-2.6.0.jar 2>/dev/null) || true
  [ -n "$J" ] && [ -n "$FR" ] || fail "Freerouting / JRE not found under $T"
  expect "dsn export: True" timeout 200 "$KPY" export_dsn.py
  i=3; while [ -e mse_control_pass$i.ses ]; do i=$((i + 1)); done
  SES=mse_control_pass$i.ses
  # no vias in or touching pads. Without these two settings Freerouting 2.6 copies the choice from the vias already on
  # the board ("The board's own vias decide: ... = true" in route.log); MSE r1 got 163 vias on SMD pads that way.
  timeout 1500 "$J" -Djava.awt.headless=true -jar "$FR" -de $N.dsn -do "$SES" --router.autorouter.max_passes=40 \
      --router.autorouter.via_in_pad=false --router.autorouter.via_touching_pad=false \
      --gui.enabled=false --usage_and_diagnostic_data.disable_analytics=true --api_server.enabled=false \
      > route.log 2>&1 || fail "Freerouting stopped (see route.log)"
  [ -s "$SES" ] || fail "Freerouting wrote no $SES"
  grep -E "Auto-routing stage completed|Job .* finished|via_in_pad|via_touching_pad" route.log | cut -c30-230 || true
  if grep -qE "via_(in|touching)_pad = true" route.log; then
    echo "WARNING: route.log says via-in-pad / via-touching-pad is still on; step 5b will check the result"
  fi
  echo "new route: $SES"
fi
[ -f "$SES" ] || fail "missing $SES"

step "4. finish.sh with $SES (import, patches, clean-up, widen, DRC to zero)"
SES="$SES" bash finish.sh 2>&1 | grep -v "swig/python detected a memory leak"

step "5. final check: errors, unconnected, schematic parity"
python - <<'PY' || fail "final DRC not clean (drc_final.json)"
import json, collections, sys
d = json.load(open("drc_final.json"))
v = d.get("violations", [])
err = [x for x in v if x["severity"] == "error"]
warn = collections.Counter(x["type"] for x in v if x["severity"] != "error")
unc, par = len(d.get("unconnected_items", [])), len(d.get("schematic_parity", []))
print(f"errors {len(err)} | unconnected {unc} | schematic parity {par} | warnings {sum(warn.values())} {dict(warn)}")
for x in err[:10]:
    print("  ", x["type"], x["description"][:80])
sys.exit(1 if err or unc or par else 0)
PY

step "5b. no autorouted vias in or touching SMD pads"
# KiCad's DRC allows same-net vias in pads, so it does not catch these. ALLOW_VIA_IN_PAD=1 lets an old route
# (e.g. MSE r1 pass2, 163 such vias) rebuild with a warning instead of a stop.
if ! timeout 200 "$KPY" check_via_pads.py 2>&1 | grep -v "swig/python detected" > via_pads.txt; then
  grep -E "ERROR" via_pads.txt | head -20; tail -1 via_pads.txt
  [ "${ALLOW_VIA_IN_PAD:-0}" = 1 ] && echo "WARNING: continuing because ALLOW_VIA_IN_PAD=1" \
    || fail "autorouted vias in/touching SMD pads (via_pads.txt). Fix them, or set ALLOW_VIA_IN_PAD=1 for an old route"
else
  tail -1 via_pads.txt
fi

step "6. power-copper audit (stops only on LOW pads not in audit_power_baseline.txt)"
timeout 200 "$KPY" zoom_plot.py dump >/dev/null 2>&1
python audit_power.py > audit_power.txt || fail "audit_power.py exited with an error"
python - <<'PY' || fail "new under-sized power copper (audit_power.txt)"
import sys
import os
base = set()
if os.path.exists("audit_power_baseline.txt"):
    base = {l.strip() for l in open("audit_power_baseline.txt", encoding="utf-8") if l.strip() and not l.startswith("#")}
low = [l for l in open("audit_power.txt", encoding="utf-8") if "<<< LOW" in l]
new = [l for l in low if l[:38].strip() not in base]
for l in low:
    print(("  NEW  " if l in new else "  known") + "  " + l.rstrip())
print(f"LOW pads: {len(low)} ({len(low) - len(new)} known from the baseline, {len(new)} new)")
sys.exit(1 if new else 0)
PY

# ---------------------------------------------------------------- 4. fab
if [ $FAB = 0 ]; then
  echo; echo "BUILD OK (no fab package: --no-fab / --reroute)"; exit 0
fi
step "7. fab package"
bash make_fab.sh
DEST="${FAB_DEST:-$(cygpath "$USERPROFILE")/Downloads/MSE PCB r1}"
expect "PACKAGE OK" timeout 300 "$KPY" check_package.py "$DEST"
echo; echo "BUILD OK: package in $DEST"
