"""Delete track stubs that DRC reports as dangling (router leftovers). Run with KiCad's python: fix_dangling.py drc.json"""
import json, os, sys
import pcbnew
d = json.load(open(sys.argv[1]))
pts = [(i["pos"]["x"], i["pos"]["y"]) for v in d.get("violations", []) if v["type"] == "track_dangling" for i in v["items"]]
b = pcbnew.LoadBoard("mse_control.kicad_pcb")
n = 0
for t in list(b.GetTracks()):
    if t.GetClass() != "PCB_TRACK":
        continue
    for x, y in pts:
        for p in (t.GetStart(), t.GetEnd()):
            if abs(pcbnew.ToMM(p.x) - x) < 0.02 and abs(pcbnew.ToMM(p.y) - y) < 0.02 and pcbnew.ToMM(t.GetLength()) < 3.0:
                b.Remove(t); n += 1
                break
        else:
            continue
        break
pcbnew.SaveBoard("mse_control.kicad_pcb", b)
print("removed dangling stubs:", n)
sys.stdout.flush()
os._exit(0)
