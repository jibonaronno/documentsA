"""2026-12-07 (Sniffi Design chat, Brett: "no tab, a rectangular board"). Run after shorten_tab.py.
  * Outline becomes a plain rectangle 114 x 48: the tab-side edge moves from y 0 to y -8.0 along the whole length (corner r 2).
  * J3 (8 USB-lead holes) and the copper above y -3.2 move 2.7 mm toward the board (holes now y -3.7 / -6.7).
    Every track that crosses the cut line is a straight vertical run, so it only gets shorter: no re-routing.
  * Two "no pour" rule areas keep the new strip bare outside the old tab, so the copper around the Bluetooth antenna
    (U5 keep-out x 53.3..87.7) is the same as on the tab board.
Zones are refilled afterwards by: kicad-cli pcb drc --refill-zones --save-board"""
import os, sys, pcbnew
PCB = sys.argv[1]
b = pcbnew.LoadBoard(PCB); mm = pcbnew.ToMM; F = pcbnew.FromMM
V = lambda x, y: pcbnew.VECTOR2I(F(x), F(y))
K, CUT, TOP = 2.7, -3.19, -8.0
# ---- 1. compress the tab copper
moved = short = 0
for t in b.GetTracks():
    if t.Type() == pcbnew.PCB_VIA_T:
        if mm(t.GetPosition().y) < CUT: t.Move(V(0, K)); moved += 1
        continue
    s, e = t.GetStart(), t.GetEnd(); ms, me = mm(s.y) < CUT, mm(e.y) < CUT
    if ms and me: t.Move(V(0, K)); moved += 1
    elif ms or me:
        assert s.x == e.x, ("not vertical", t.GetNetname(), mm(s.x), mm(s.y), mm(e.x), mm(e.y))
        if ms: t.SetStart(V(mm(s.x), mm(s.y) + K))
        else: t.SetEnd(V(mm(e.x), mm(e.y) + K))
        short += 1
print("tracks/vias moved:", moved, "vertical runs shortened:", short, flush=True)
j3 = b.FindFootprintByReference("J3"); j3.Move(V(0, K))
j3.Reference().SetPosition(V(103.4, -4.6))
print("J3 at", mm(j3.GetPosition().x), mm(j3.GetPosition().y), flush=True)
# ---- 2. outline
key = lambda d: (d.GetShapeStr(), round(mm(d.GetStart().x), 2), round(mm(d.GetStart().y), 2), round(mm(d.GetEnd().x), 2), round(mm(d.GetEnd().y), 2))
DROP = {("Line", 2.0, 0.0, 87.0, 0.0), ("Arc", 88.0, -9.7, 89.0, -10.7), ("Arc", 88.0, -1.0, 87.0, 0.0), ("Line", 88.0, -1.0, 88.0, -9.7),
        ("Line", 89.0, -10.7, 101.0, -10.7), ("Arc", 101.0, -10.7, 102.0, -9.7), ("Line", 102.0, -9.7, 102.0, -1.0),
        ("Arc", 103.0, 0.0, 102.0, -1.0), ("Line", 103.0, 0.0, 112.0, 0.0)}
n = 0; width = None
for d in list(b.GetDrawings()):
    if b.GetLayerName(d.GetLayer()) != "Edge.Cuts": continue
    k = key(d); width = d.GetWidth()
    if k in DROP: b.Remove(d); n += 1
    elif k == ("Arc", 0.0, 2.0, 2.0, 0.0) or k == ("Arc", 112.0, 0.0, 114.0, 2.0): d.Move(V(0, TOP)); n += 1
    elif k == ("Line", 0.0, 38.0, 0.0, 2.0): d.SetEnd(V(0, 2 + TOP)); n += 1
    elif k == ("Line", 114.0, 2.0, 114.0, 38.0): d.SetStart(V(114, 2 + TOP)); n += 1
assert n == 13, n
ln = pcbnew.PCB_SHAPE(b); ln.SetShape(pcbnew.SHAPE_T_SEGMENT); ln.SetLayer(pcbnew.Edge_Cuts); ln.SetWidth(width)
ln.SetStart(V(2, TOP)); ln.SetEnd(V(112, TOP)); b.Add(ln)
# ---- 3. keep the new strip bare outside the old tab
ls = pcbnew.LSET()
for L in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu): ls.AddLayer(L)
for x0, x1 in ((-1.0, 88.3), (101.7, 115.0)):
    z = pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetLayerSet(ls); z.SetZoneName("bare strip (no pour)")
    z.SetDoNotAllowZoneFills(True); z.SetDoNotAllowTracks(False); z.SetDoNotAllowVias(False); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    for x, y in ((x0, -9.0), (x1, -9.0), (x1, 0.3), (x0, 0.3)): z.AppendCorner(V(x, y), -1)
    b.Add(z)
pcbnew.SaveBoard(PCB, b)
print("saved", flush=True)
sys.stdout.flush(); os._exit(0)
