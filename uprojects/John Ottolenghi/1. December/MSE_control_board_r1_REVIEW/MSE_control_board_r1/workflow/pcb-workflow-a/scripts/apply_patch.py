"""Put the hand-patched connections from patch_tracks.json on the freshly imported board.  KiCad python.
For each entry, in order: lift the autorouted (unlocked) tracks and vias of the nets in "rip", then add the new tracks
and vias (locked, so later clean-up steps leave them alone)."""
import json, os, sys
import pcbnew
MM = pcbnew.FromMM
b = pcbnew.LoadBoard("mse_control.kicad_pcb")
try:
    patch = json.load(open("patch_tracks.json"))
except FileNotFoundError:
    patch = []
for e in patch:
    for netname in e.get("rip", []):
        n = 0
        for t in list(b.GetTracks()):
            if t.GetNetname() == "/" + netname and not t.IsLocked():
                b.Remove(t); n += 1
        print("lifted", netname, n, "items")
    net = b.FindNet("/" + e["net"])
    assert net is not None, e["net"]
    for layer, x1, y1, x2, y2 in e["tracks"]:
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(pcbnew.VECTOR2I(MM(x1), MM(y1))); t.SetEnd(pcbnew.VECTOR2I(MM(x2), MM(y2)))
        t.SetWidth(MM(e["width"])); t.SetLayer(b.GetLayerID(layer)); t.SetNet(net); t.SetLocked(True)
        b.Add(t)
    for x, y in e["vias"]:
        v = pcbnew.PCB_VIA(b)
        v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        try:
            v.SetWidth(pcbnew.F_Cu, MM(e["via"][0]))
        except TypeError:
            v.SetWidth(MM(e["via"][0]))
        v.SetDrill(MM(e["via"][1])); v.SetNet(net); v.SetLocked(True)
        b.Add(v)
    print("added", e["net"], len(e["tracks"]), "segments", len(e["vias"]), "vias")
pcbnew.SaveBoard("mse_control.kicad_pcb", b)
sys.stdout.flush(); os._exit(0)
