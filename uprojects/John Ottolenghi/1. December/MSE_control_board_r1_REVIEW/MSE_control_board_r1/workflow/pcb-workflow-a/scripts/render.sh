#!/bin/bash
# usage: render.sh [zoom]   -> preview.png of the board (pads, courtyards, outlines, references)
K="$LOCALAPPDATA/Programs/KiCad/10.0/bin"
"$K/kicad-cli.exe" pcb export svg --layers "${LAYERS:-F.Cu,F.CrtYd,F.Fab,Edge.Cuts}" --mode-single --page-size-mode 2 --exclude-drawing-sheet -o preview.svg mse_control.kicad_pcb >/dev/null 2>&1
python - "${1:-9}" <<'PY'
import sys, pymupdf
d = pymupdf.open("preview.svg")
z = float(sys.argv[1])
pix = d[0].get_pixmap(matrix=pymupdf.Matrix(z, z), alpha=False)
pix.save("preview.png")
print("preview.png", pix.width, pix.height)
PY
