"""KiCad python: dump courtyard polygons, pads and refs of the board to layout.json (for review_plot.py)."""
import json, sys, pcbnew
b = pcbnew.LoadBoard("mse_control.kicad_pcb")
out = []
for fp in b.GetFootprints():
    poly = fp.GetCourtyard(pcbnew.F_CrtYd)
    pts = []
    if poly.OutlineCount():
        o = poly.Outline(0)
        pts = [(pcbnew.ToMM(o.CPoint(i).x), pcbnew.ToMM(o.CPoint(i).y)) for i in range(o.PointCount())]
    pads = []
    for p in fp.Pads():
        bb = p.GetBoundingBox()
        pads.append((p.GetNumber(), pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop()), pcbnew.ToMM(bb.GetRight()), pcbnew.ToMM(bb.GetBottom()), p.GetNetname()))
    pos = fp.GetPosition()
    out.append(dict(ref=fp.GetReference(), val=fp.GetValue(), x=pcbnew.ToMM(pos.x), y=pcbnew.ToMM(pos.y), rot=fp.GetOrientationDegrees(), crt=pts, pads=pads, dnp=fp.IsDNP()))
json.dump(out, open("layout.json", "w"))
print("dumped", len(out))
