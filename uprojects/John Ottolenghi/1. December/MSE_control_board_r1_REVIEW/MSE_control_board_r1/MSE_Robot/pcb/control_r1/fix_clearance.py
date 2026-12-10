"""Narrow router tracks that miss a clearance by a hair (Freerouting rounding).  KiCad python: fix_clearance.py drc.json"""
import json, os, sys
import pcbnew
d = json.load(open(sys.argv[1]))
uu = set()
for v in d.get("violations", []):
    if v["type"] == "clearance":
        for it in v["items"]:
            if "Track" in it["description"]:
                uu.add(it.get("uuid"))
b = pcbnew.LoadBoard("mse_control.kicad_pcb")
n = 0
for t in b.GetTracks():
    if t.GetClass() == "PCB_TRACK" and not t.IsLocked() and t.m_Uuid.AsString() in uu:
        w = pcbnew.ToMM(t.GetWidth())
        if w > 0.17:
            t.SetWidth(pcbnew.FromMM(max(0.16, round(w - 0.02, 3)))); n += 1
pcbnew.SaveBoard("mse_control.kicad_pcb", b)
print("narrowed:", n); sys.stdout.flush(); os._exit(0)
