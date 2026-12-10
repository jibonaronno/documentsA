#!/bin/bash
# Rebuild the routed board: fresh placed board + saved autorouter result + hand patches, clean up, widen power
# tracks, DRC to zero.   usage: bash finish.sh
set -e
cd "$(dirname "$0")"
K="${KICAD_BIN:-$LOCALAPPDATA/Programs/KiCad/10.0/bin}"
drc() { timeout 600 "$K/kicad-cli.exe" pcb drc --refill-zones --save-board --severity-error --format json -o drc.json mse_control.kicad_pcb >/dev/null; }
timeout 200 "$K/python.exe" gen_pcb.py 2>/dev/null | tail -1      # fresh placed board (hand copper, labels)
cp "${SES:-mse_control_pass2.ses}" mse_control.ses              # the autorouter result (default: the final pass)
timeout 200 "$K/python.exe" import_ses.py
timeout 200 "$K/python.exe" apply_patch.py 2>/dev/null     # hand-patched connections (patch_tracks.json)
drc; python drcsum.py drc.json 5 | head -2
timeout 200 "$K/python.exe" fix_clearance.py drc.json; drc
timeout 200 "$K/python.exe" fix_dangling.py drc.json; drc
echo "--- after import:"; python drcsum.py drc.json 10 | head -6
timeout 200 "$K/python.exe" widen.py apply; drc
for i in 1 2 3 4 5; do
  n=$(python -c "import json;d=json.load(open('drc.json'));print(len(d.get('violations',[])))")
  [ "$n" = "0" ] && break
  timeout 200 "$K/python.exe" widen.py fix drc.json; drc
done
echo "--- after widening:"; python drcsum.py drc.json 20
# final rounds with the FULL check (all severities + schematic parity); step back any widening that still collides
for i in 1 2 3 4 5; do
  timeout 600 "$K/kicad-cli.exe" pcb drc --schematic-parity --refill-zones --save-board --severity-all --format json -o drc_final.json mse_control.kicad_pcb >/dev/null
  n=$(python -c "import json;d=json.load(open('drc_final.json'));print(sum(1 for v in d['violations'] if v['severity']=='error'))")
  [ "$n" = "0" ] && break
  timeout 200 "$K/python.exe" widen.py fix drc_final.json 2>/dev/null
done
python -c "
import json,collections
d=json.load(open('drc_final.json'))
print('FINAL DRC:',dict(collections.Counter((v['severity'],v['type']) for v in d['violations'])),'| unconnected',len(d['unconnected_items']),'| schematic parity',len(d['schematic_parity']))"
