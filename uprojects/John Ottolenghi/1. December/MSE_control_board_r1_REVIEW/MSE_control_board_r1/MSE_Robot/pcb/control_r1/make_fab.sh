#!/bin/bash
# Manufacturing outputs for the routed MSE4 control board r1 (build_all.sh runs this after finish.sh and the final checks).  usage: bash make_fab.sh
set -e
cd "$(dirname "$0")"
K="${KICAD_BIN:-$LOCALAPPDATA/Programs/KiCad/10.0/bin}"
P=MSE_control_r1
B=mse_control.kicad_pcb
rm -rf fab && mkdir -p fab/gerbers
"$K/kicad-cli.exe" pcb export gerbers --layers "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts" \
    --subtract-soldermask --no-protel-ext -o fab/gerbers/ $B >/dev/null
"$K/kicad-cli.exe" pcb export drill --format excellon --drill-origin absolute --excellon-units mm --excellon-separate-th \
    --generate-map --map-format pdf -o fab/gerbers/ $B >/dev/null
(cd fab/gerbers && python -c "import shutil; shutil.make_archive('../${P}_gerbers','zip','.')")
# pick and place: both sides, not-fitted parts, holes and test pads excluded
"$K/kicad-cli.exe" pcb export pos --format csv --units mm --side both --exclude-dnp -o fab/${P}_centroid_both_sides.csv $B >/dev/null
"$K/kicad-cli.exe" pcb export pos --format csv --units mm --side front --exclude-dnp -o fab/${P}_centroid_top.csv $B >/dev/null
"$K/kicad-cli.exe" pcb export pos --format csv --units mm --side back --exclude-dnp -o fab/${P}_centroid_bottom.csv $B >/dev/null
python make_bom.py | head -2
"$K/kicad-cli.exe" sch export pdf -o fab/${P}_schematic.pdf mse_control.kicad_sch >/dev/null
# assembly drawing: top page + bottom page (mirrored, as seen from below), references on the Fab layers, DNP crossed out
"$K/kicad-cli.exe" pcb export pdf --layers "F.Fab,Edge.Cuts,F.SilkS" --mode-single --crossout-DNP-footprints-on-fab-layers \
    --sketch-pads-on-fab-layers --include-border-title --scale 0 -o fab/_asm_top.pdf $B >/dev/null
"$K/kicad-cli.exe" pcb export pdf --layers "B.Fab,Edge.Cuts,B.SilkS" --mode-single --mirror --crossout-DNP-footprints-on-fab-layers \
    --sketch-pads-on-fab-layers --include-border-title --scale 0 -o fab/_asm_bottom.pdf $B >/dev/null
python - "$P" <<'PY'
import sys, pymupdf
P = sys.argv[1]
out = pymupdf.open()
for f in ("fab/_asm_top.pdf", "fab/_asm_bottom.pdf"):
    out.insert_pdf(pymupdf.open(f))
out.save(f"fab/{P}_assembly_drawing.pdf")
for i, side in enumerate(("top", "bottom")):
    pix = out[i].get_pixmap(dpi=200, alpha=False)
    pix.save(f"fab/{P}_assembly_{side}.png")
print("assembly drawing: 2 pages + PNGs")
PY
rm -f fab/_asm_top.pdf fab/_asm_bottom.pdf
for side in top bottom; do
    timeout 300 "$K/kicad-cli.exe" pcb render --side $side --width 2400 --height 1800 --quality high --floor --zoom 0.95 -o fab/${P}_render_${side}.png $B >/dev/null 2>&1 \
        || timeout 300 "$K/kicad-cli.exe" pcb render --side $side --width 2400 --height 1000 -o fab/${P}_render_${side}.png $B >/dev/null 2>&1 || echo "render $side failed"
done
timeout 300 "$K/kicad-cli.exe" pcb drc --schematic-parity --refill-zones --severity-all --format json -o drc_final.json $B >/dev/null
python - <<'PY'
import json, collections
d = json.load(open("drc_final.json"))
sev = collections.Counter((v["severity"], v["type"]) for v in d.get("violations", []))
err = sum(n for (s, t), n in sev.items() if s == "error")
print("FINAL DRC: errors", err, "| warnings", sum(n for (s, t), n in sev.items() if s != "error"), dict((t, n) for (s, t), n in sev.items()),
      "| unconnected:", len(d.get("unconnected_items", [])), "| schematic parity issues:", len(d.get("schematic_parity", [])))
PY
cp README_fab.txt fab/README.txt 2>/dev/null || true
ls fab
# ---- deliverable folder for Brett / PCBWay
DEST="${FAB_DEST:-$(cygpath "$USERPROFILE")/Downloads/MSE PCB r1}"
mkdir -p "$DEST"
cp fab/${P}_gerbers.zip fab/${P}_BOM.csv fab/${P}_BOM.xlsx fab/${P}_centroid_both_sides.csv fab/${P}_centroid_top.csv \
   fab/${P}_centroid_bottom.csv fab/${P}_schematic.pdf fab/${P}_assembly_drawing.pdf "$DEST"/
cp README_fab.txt "$DEST/README.txt"
cp POWER_UP_TEST_PLAN.md "$DEST/${P}_power-up_test_plan.md"
[ -f labelled.png ] && cp labelled.png "$DEST/${P}_labelled_board.png"
for side in top bottom; do [ -f fab/${P}_render_${side}.png ] && cp fab/${P}_render_${side}.png "$DEST"/; done
echo "copied to: $DEST"; ls "$DEST"
