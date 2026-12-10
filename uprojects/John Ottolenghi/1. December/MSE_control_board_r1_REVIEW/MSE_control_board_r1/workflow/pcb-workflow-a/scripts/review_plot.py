"""Plot layout.json: courtyards, pads, refs  ->  review.png   (python review_plot.py [out.png] [--nets])"""
import json, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle
import placement as PL
d = json.load(open("layout.json"))
fig, ax = plt.subplots(figsize=(16, 12.5), dpi=110)
ax.add_patch(Rectangle((0, 0), PL.W, PL.H, fill=False, lw=1.5, ec="k"))
for f in d:
    col = "tab:blue"
    if f["ref"][0] == "J": col = "tab:green"
    if f["ref"][0] == "U": col = "tab:red"
    if f["ref"][0] in "QF": col = "tab:purple"
    if f["crt"]:
        ax.add_patch(Polygon(f["crt"], closed=True, fill=True, alpha=0.12, fc=col, ec=col, lw=0.8))
    for n, l, t, r, b, net in f["pads"]:
        ax.add_patch(Rectangle((l, t), r - l, b - t, fc="orange", ec="none", alpha=0.6))
    if f["crt"]:
        xs = [p[0] for p in f["crt"]]; ys = [p[1] for p in f["crt"]]
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    else:
        cx, cy = f["x"], f["y"]
    big = f["ref"][0] in "JU" or f["ref"] in ("F1", "Q1", "Q2")
    ax.text(cx, cy, f["ref"] + ("\n" + f["val"] if big else ""), ha="center", va="center", fontsize=7 if big else 4.5, color="k")
ax.set_xlim(-2, PL.W + 25); ax.set_ylim(PL.H + 2, -2); ax.set_aspect("equal")
ax.set_xticks(range(0, int(PL.W) + 1, 10)); ax.set_yticks(range(0, int(PL.H) + 1, 10)); ax.grid(alpha=0.3)
plt.tight_layout(); plt.savefig(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else "review.png")
print("saved")
