"""Export the placed board to Specctra DSN for the autorouter. Run with KiCad's python."""
import os, sys
import pcbnew
b = pcbnew.LoadBoard("mse_control.kicad_pcb")
ok = pcbnew.ExportSpecctraDSN(b, "mse_control.dsn")
print("dsn export:", ok, os.path.getsize("mse_control.dsn") if os.path.exists("mse_control.dsn") else None)
sys.stdout.flush()
os._exit(0)
