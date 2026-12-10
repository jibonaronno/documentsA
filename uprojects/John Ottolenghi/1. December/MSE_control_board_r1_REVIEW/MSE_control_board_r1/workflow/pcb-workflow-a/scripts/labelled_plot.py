"""Labelled board picture for Brett: functional blocks, connector names, board size, mounting holes.
    python labelled_plot.py out.png          (needs layout.json)
"""
import json, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, FancyBboxPatch, Circle
import placement as PL

d = {f["ref"]: f for f in json.load(open("layout.json"))}


def bb(refs):
    xs, ys = [], []
    for r in refs:
        for p in d[r]["crt"]:
            xs.append(p[0]); ys.append(p[1])
    return min(xs), min(ys), max(xs), max(ys)


BLOCKS = [  # (title, refs, colour)
    ("BATTERY IN\n+ 20 A FUSE", ["J1", "F1", "R1"], "#e15759"),
    ("MAIN SWITCH\nLTC4368", ["Q1", "Q2", "R2", "U1", "D1", "C1", "C7", "C8", "D2"], "#f28e2b"),
    ("DOCK\nINPUT", ["F2", "U5", "Q4", "D5"], "#edc948"),
    ("5 V MODULE\nD36V50F5\n(hand-solder)", ["U6"], "#59a14f"),
    ("12 V MODULE\nS13V25F12\n(hand-solder)", ["U7"], "#8cd17d"),
    ("RASPBERRY\nPI PICO", ["U9"], "#4e79a7"),
    ("MOTOR\nDRIVER M1", ["U12", "C40"], "#b07aa1"),
    ("MOTOR\nDRIVER M2", ["U13", "C46"], "#b07aa1"),
    ("MOTOR\nDRIVER M3", ["U14", "C52"], "#b07aa1"),
    ("MOTOR\nDRIVER M4", ["U15", "C58"], "#b07aa1"),
    ("LIGHT / FAN\nSWITCHES", ["Q5", "Q6", "Q7", "Q8", "U18"], "#ff9da7"),
    ("ENCODER\nBUFFERS", ["U16", "U17"], "#9c755f"),
]
CONN = {"J1": "BATTERY XT60", "J2": "DOCK", "J3": "POWER BUTTON\n(5-way)", "J4": "JETSON\nPOWER", "J5": "USB HUB\n5 V",
        "J6": "SEN66", "J7": "USB-C\nJETSON", "J8": "LIDAR\n12 V", "J10": "MOTOR 1", "J11": "MOTOR 2", "J12": "MOTOR 3",
        "J13": "MOTOR 4", "J14": "ENC 1", "J15": "ENC 2", "J16": "ENC 3", "J17": "ENC 4", "J18": "GLOW\nRINGS",
        "J19": "IR\nBOARD", "J20": "FAN", "JP1": "FORCE-ON", "JP2": "FAN\nSUPPLY"}

fig, ax = plt.subplots(figsize=(15, 12), dpi=120)
ax.add_patch(FancyBboxPatch((0, 0), PL.W, PL.H, boxstyle="round,pad=0,rounding_size=3", fc="#1f5132", ec="k", lw=2))
for f in d.values():
    if f["crt"]:
        ax.add_patch(Polygon(f["crt"], closed=True, fc="#2e6b45", ec="#7fb08f", lw=0.4))
for title, refs, col in BLOCKS:
    l, t, r, b = bb(refs)
    ax.add_patch(Rectangle((l - 0.5, t - 0.5), r - l + 1, b - t + 1, fc=col, ec="white", lw=1.2, alpha=0.85))
    ax.text((l + r) / 2, (t + b) / 2, title, ha="center", va="center", fontsize=8.5, weight="bold", color="black")
for ref, name in CONN.items():
    l, t, r, b = bb([ref])
    ax.add_patch(Rectangle((l, t), r - l, b - t, fc="#f0f0f0", ec="black", lw=1.0))
    ax.text((l + r) / 2, (t + b) / 2, name, ha="center", va="center", fontsize=7, weight="bold")
for ref in ("H1", "H2", "H3", "H4"):
    x, y = d[ref]["x"], d[ref]["y"]
    ax.add_patch(Circle((x, y), 1.6, fc="white", ec="black", lw=1))
    ax.annotate(f"M3 hole\n({x:g}, {y:g})", (x, y), xytext=(x + (8 if x < 60 else -8), y + (7 if y < 45 else -7)),
                ha="center", fontsize=7, arrowprops=dict(arrowstyle="-", lw=0.6))
# dimensions
ax.annotate("", (0, -4), (PL.W, -4), arrowprops=dict(arrowstyle="<->", lw=1.2))
ax.text(PL.W / 2, -5.2, f"{PL.W:g} mm", ha="center", fontsize=11, weight="bold")
ax.annotate("", (-4, 0), (-4, PL.H), arrowprops=dict(arrowstyle="<->", lw=1.2))
ax.text(-5.5, PL.H / 2, f"{PL.H:g} mm", va="center", rotation=90, fontsize=11, weight="bold")
ax.text(PL.W / 2, -9, "FRONT OF ROBOT", ha="center", fontsize=12, weight="bold", color="#c00000")
ax.text(PL.W / 2, PL.H + 5, "REAR  (battery, Pico micro-USB, USB-C)", ha="center", fontsize=10, color="#c00000")
ax.text(-11, PL.H / 2, "LEFT (driver side)", va="center", rotation=90, fontsize=10, color="#c00000")
ax.text(PL.W + 5, PL.H / 2, "RIGHT", va="center", rotation=270, fontsize=10, color="#c00000")
ax.text(PL.W / 2, PL.H + 10, "LEVER TERMINALS: looking at the wire holes from outside the board, PIN 1 is on the LEFT  "
        "(pin 1 = +  /  motor red M+  /  button C)", ha="center", fontsize=9, weight="bold")
ax.text(PL.W / 2, PL.H + 14, "FAN SUPPLY jumper JP2: front pair = battery, rear pair = 5 V.   ENCODER plugs: pin 1 'G' = black GND", ha="center", fontsize=9)
ax.set_xlim(-14, PL.W + 9); ax.set_ylim(PL.H + 16, -12); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("MSE4 control board r1 - top view (all parts on top except small resistors/capacitors underneath)", fontsize=12)
plt.tight_layout(); plt.savefig(sys.argv[1] if len(sys.argv) > 1 else "labelled.png")
print("saved")
