"""KiCad python dumps; plain python plots. usage:
   <kicad python> zoom_plot.py dump          -> tracks.json (tracks, vias, pads with nets and layers)
   python zoom_plot.py x0 y0 x1 y1 out.png   -> zoomed copper picture with pad numbers + net names"""
import sys, json
if sys.argv[1] == "dump":
    import pcbnew, os
    b = pcbnew.LoadBoard("mse_control.kicad_pcb")
    T = []
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA":
            p = t.GetPosition(); T.append(["via", pcbnew.ToMM(p.x), pcbnew.ToMM(p.y), pcbnew.ToMM(t.GetWidth(pcbnew.F_Cu)), t.GetNetname(), bool(t.IsLocked())])
        else:
            s, e = t.GetStart(), t.GetEnd()
            T.append(["trk", pcbnew.ToMM(s.x), pcbnew.ToMM(s.y), pcbnew.ToMM(e.x), pcbnew.ToMM(e.y), pcbnew.ToMM(t.GetWidth()), b.GetLayerName(t.GetLayer()), t.GetNetname(), bool(t.IsLocked())])
    P = []
    for fp in b.GetFootprints():
        for pd in fp.Pads():
            bb = pd.GetBoundingBox(); lay = "F" if pd.IsOnLayer(pcbnew.F_Cu) else "B"
            if pd.GetAttribute() == pcbnew.PAD_ATTRIB_PTH: lay = "T"
            P.append([fp.GetReference(), pd.GetNumber(), pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop()), pcbnew.ToMM(bb.GetRight()), pcbnew.ToMM(bb.GetBottom()), lay, pd.GetNetname()])
    json.dump(dict(T=T, P=P), open("tracks.json", "w")); print("dumped", len(T), len(P)); sys.stdout.flush(); os._exit(0)
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
x0, y0, x1, y1 = map(float, sys.argv[1:5])
d = json.load(open("tracks.json"))
fig, ax = plt.subplots(figsize=(12, 12 * (y1 - y0) / (x1 - x0)), dpi=110)
for r, n, l, t, rr, b, lay, net in d["P"]:
    if rr < x0 or l > x1 or b < y0 or t > y1: continue
    c = {"F": "#d04040", "B": "#4060d0", "T": "#c0a000"}[lay]
    ax.add_patch(Rectangle((l, t), rr - l, b - t, fc=c, ec="k", lw=0.3, alpha=0.6))
    ax.text((l + rr) / 2, (t + b) / 2, f"{r}.{n}\n{net.strip('/')[:9]}", fontsize=5, ha="center", va="center")
for it in d["T"]:
    if it[0] == "via":
        _, x, y, w, net = it[:5]
        if x0 <= x <= x1 and y0 <= y <= y1:
            ax.add_patch(Circle((x, y), w / 2, fc="#00a000", ec="k", lw=0.3)); ax.text(x, y, net.strip('/')[:7], fontsize=4)
    else:
        _, a, bb_, c, dd, w, lay, net = it[:8]
        if max(a, c) < x0 or min(a, c) > x1 or max(bb_, dd) < y0 or min(bb_, dd) > y1: continue
        ax.plot([a, c], [bb_, dd], color="#ff6060" if lay == "F.Cu" else "#6080ff", lw=w * 72 * 12 / (x1 - x0) / 25.4 * 1.0, alpha=0.7, solid_capstyle="round")
ax.set_xlim(x0, x1); ax.set_ylim(y1, y0); ax.set_aspect("equal"); ax.grid(alpha=0.3)
plt.tight_layout(); plt.savefig(sys.argv[5]); print("saved")
