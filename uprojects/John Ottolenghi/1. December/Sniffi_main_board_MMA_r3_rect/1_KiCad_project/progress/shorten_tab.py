"""2026-12-07 (Sniffi Design chat, Brett): the USB-lead tab touched the final case wall at its back corner.
Shorten the tab 2.0 mm: tip y -12.7 -> -10.7 (J3 holes unchanged; pad edge -10.3, copper-edge 0.4 mm).
Also drop J3's far-corner silk brackets and pull its courtyard inside the new tip. Zones refilled."""
import os, sys, pcbnew
PCB = sys.argv[1]; D = 2.0
b = pcbnew.LoadBoard(PCB); mm = pcbnew.ToMM; F = pcbnew.FromMM
V = lambda x, y: pcbnew.VECTOR2I(F(x), F(y))
n = 0
for d in list(b.GetDrawings()):
    if b.GetLayerName(d.GetLayer()) != "Edge.Cuts": continue
    s, e = d.GetStart(), d.GetEnd()
    sy, ey = mm(s.y), mm(e.y)
    if d.GetShapeStr() == "Arc" and min(sy, ey) < -11.0:            # the two tip corners
        d.Move(V(0, D)); n += 1
    elif d.GetShapeStr() == "Line":
        if abs(sy + 12.7) < 1e-3 and abs(ey + 12.7) < 1e-3:          # tip line
            d.Move(V(0, D)); n += 1
        elif abs(sy + 11.7) < 1e-3: d.SetStart(V(mm(s.x), -11.7 + D)); n += 1
        elif abs(ey + 11.7) < 1e-3: d.SetEnd(V(mm(e.x), -11.7 + D)); n += 1
print("edge items changed:", n, flush=True)
f = b.FindFootprintByReference("J3")
for g in list(f.GraphicalItems()):
    L = b.GetLayerName(g.GetLayer()); bb = g.GetBoundingBox()
    if L == "F.Silkscreen" and mm(bb.GetTop()) < -10.4:
        f.Remove(g); print("removed J3 silk", round(mm(bb.GetTop()), 2), round(mm(bb.GetBottom()), 2), flush=True)
    elif L == "F.Courtyard" and hasattr(g, "GetStart"):
        for get, set_ in ((g.GetStart, g.SetStart), (g.GetEnd, g.SetEnd)):
            p = get()
            if mm(p.y) < -10.45: set_(V(mm(p.x), -10.45))
# zone outlines left as they are: the fill is clipped by the board edge (copper-edge rule 0.3 mm)
# zones refilled afterwards by kicad-cli drc --refill-zones --save-board
pcbnew.SaveBoard(PCB, b)
bb = b.GetBoardEdgesBoundingBox(); print("edges bbox x %.2f..%.2f y %.2f..%.2f" % (mm(bb.GetLeft()), mm(bb.GetRight()), mm(bb.GetTop()), mm(bb.GetBottom())))
sys.stdout.flush(); os._exit(0)
