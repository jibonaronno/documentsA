"""Import the autorouter session, add top/bottom ground pours, save. Run with KiCad's python."""
import os, sys
import pcbnew
from placement import ZONE_BOX
MM = pcbnew.FromMM
b = pcbnew.LoadBoard("mse_control.kicad_pcb")
ok = pcbnew.ImportSpecctraSES(b, "mse_control.ses")
for t in b.GetTracks():                      # the router sometimes leaves hair-thin stubs at pads
    if t.GetClass() == "PCB_TRACK" and t.GetWidth() < MM(0.15):
        t.SetWidth(MM(0.15))
for v in b.GetTracks():                      # imported vias sometimes get a netclass drill bigger than the router's
    if v.GetClass() == "PCB_VIA":            # padstack: keep >= 0.15 mm annular ring
        dia = pcbnew.ToMM(v.GetWidth(pcbnew.F_Cu)); dr = pcbnew.ToMM(v.GetDrillValue())
        if dia - dr < 0.3 - 1e-6:
            v.SetDrill(MM(round(dia - 0.3, 3)))
# NOTE: run on a board fresh from gen_pcb.py (no top/bottom pours yet, no patch tracks): see finish.sh
gnd = b.FindNet("/GND")
for layer, name in ((pcbnew.F_Cu, "GND top"), (pcbnew.B_Cu, "GND bottom")):
    z = pcbnew.ZONE(b)
    z.SetLayer(layer); z.SetNet(gnd)
    o = z.Outline(); o.NewOutline()
    for x, y in ZONE_BOX:
        o.Append(MM(x), MM(y))
    z.SetMinThickness(MM(0.25)); z.SetLocalClearance(MM(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    z.SetZoneName(name)
    b.Add(z)
pcbnew.SaveBoard("mse_control.kicad_pcb", b)
print("ses import:", ok, "tracks:", len(b.GetTracks()))
sys.stdout.flush()
os._exit(0)
