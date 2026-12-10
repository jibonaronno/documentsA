"""Widen the router's power / motor tracks where there is room.  Run with KiCad's python.

    widen.py apply            set every unlocked segment of the listed nets to its target width (originals saved)
    widen.py fix drc.json     every segment that a DRC clearance / short / hole violation points at steps back down
                              (target -> middle -> original); repeat apply-free 'fix' rounds until DRC is clean
"""
import json, os, sys
import pcbnew

MM = pcbnew.FromMM
TARGET = {"VSYS": 1.0, "VBAT_F": 1.0, "+5V": 1.0, "+12V": 1.0, "DOCK_F": 1.5, "ENC_5V": 0.5, "+3V3": 0.5,
          "+3V3_AO": 0.4, "VSYS_PICO": 0.6, "GND": 0.5,
          "DOCK_RAW": 2.5, "JETSON_P": 2.5, "USBHUB_P": 2.5}       # 5 A outputs: 1.5 mm from the router -> 2.5 mm where it fits
for m in range(1, 5):
    for o in (1, 2):
        TARGET[f"M{m}_OUT{o}"] = 1.0
STORE = "widen_orig.json"
b = pcbnew.LoadBoard("mse_control.kicad_pcb")

if sys.argv[1] == "apply":
    orig = {}
    n = 0
    for t in b.GetTracks():
        if t.GetClass() != "PCB_TRACK" or t.IsLocked():
            continue
        net = t.GetNetname().lstrip("/")
        if net in TARGET and pcbnew.ToMM(t.GetWidth()) < TARGET[net] - 1e-6:
            orig[t.m_Uuid.AsString()] = pcbnew.ToMM(t.GetWidth())
            t.SetWidth(MM(TARGET[net]))
            n += 1
    json.dump(orig, open(STORE, "w"))
    print("widened segments:", n)
else:
    orig = json.load(open(STORE))
    d = json.load(open(sys.argv[2]))
    bad = set()
    for v in d.get("violations", []):
        if v["type"] not in ("clearance", "shorting_items", "hole_clearance", "copper_edge_clearance", "tracks_crossing",
                             "solder_mask_bridge"):
            continue
        for it in v["items"]:
            u = it.get("uuid")
            if u in orig:
                bad.add(u)
    n = 0
    for t in b.GetTracks():
        u = t.m_Uuid.AsString()
        if u in bad:
            net = t.GetNetname().lstrip("/")
            w = pcbnew.ToMM(t.GetWidth())
            mid = round((TARGET[net] + orig[u]) / 2, 3)
            t.SetWidth(MM(mid if w > mid + 1e-6 else orig[u]))
            n += 1
    print("stepped back:", n)
pcbnew.SaveBoard("mse_control.kicad_pcb", b)
sys.stdout.flush()
os._exit(0)
