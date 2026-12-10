"""Remove the top/bottom GND pours (added by import_ses.py) so the board can go back to the autorouter.  KiCad python."""
import os, sys, pcbnew
b = pcbnew.LoadBoard("mse_control.kicad_pcb")
n = 0
for z in list(b.Zones()):
    if z.GetZoneName() in ("GND top", "GND bottom"):
        b.Remove(z); n += 1
pcbnew.SaveBoard("mse_control.kicad_pcb", b)
print("pours removed:", n); sys.stdout.flush(); os._exit(0)
