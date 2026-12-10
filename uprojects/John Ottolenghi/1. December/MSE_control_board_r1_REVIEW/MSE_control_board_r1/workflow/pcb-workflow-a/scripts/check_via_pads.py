"""Find vias that sit in, or touch, an SMD pad.  Run with KiCad's python:

    check_via_pads.py [board.kicad_pcb]      (default mse_control.kicad_pcb)

Autorouted (unlocked) vias in or touching an SMD pad are ERRORS: the exit code is 1 and every one is listed.
Hand-drawn (locked) vias from placement.py / patch_tracks.json are listed as INFO only, because they are deliberate.
Through-hole pads and the footprints' own thermal vias are not checked (they are pads, not vias).
"""
import os, sys
import pcbnew

TOUCH = pcbnew.FromMM(0.0)          # 0 = overlapping or touching counts
board_file = sys.argv[1] if len(sys.argv) > 1 else "mse_control.kicad_pcb"
b = pcbnew.LoadBoard(board_file)

smd = []
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.GetAttribute() != pcbnew.PAD_ATTRIB_SMD:
            continue
        for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
            if p.IsOnLayer(layer):
                smd.append((fp.GetReference(), p.GetNumber(), p.GetNetname(), layer, p.GetEffectiveShape(layer),
                            p.GetBoundingBox()))

errors, info = [], []
for v in b.GetTracks():
    if v.GetClass() != "PCB_VIA":
        continue
    pos = v.GetPosition()
    r = v.GetWidth(pcbnew.F_Cu) // 2
    circle = pcbnew.SHAPE_CIRCLE(pos, r)
    vbox = pcbnew.BOX2I(pcbnew.VECTOR2I(pos.x - r, pos.y - r), pcbnew.VECTOR2I(2 * r, 2 * r))
    for ref, num, net, layer, shape, pbox in smd:
        if not pbox.Intersects(vbox):
            continue
        if shape.Collide(circle, TOUCH):
            kind = "same net" if net == v.GetNetname() else "OTHER NET"
            line = (f"via {v.GetNetname()} @({pcbnew.ToMM(pos.x):.2f}, {pcbnew.ToMM(pos.y):.2f}) "
                    f"on/touching {ref}.{num} [{net}] {pcbnew.LayerName(layer)} ({kind})")
            (info if v.IsLocked() else errors).append(line)

for l in info:
    print("  info  (hand-drawn) " + l)
for l in errors:
    print("  ERROR (autorouted) " + l)
print(f"vias in/touching SMD pads: autorouted {len(errors)}, hand-drawn {len(info)}")
sys.stdout.flush()
os._exit(1 if errors else 0)
