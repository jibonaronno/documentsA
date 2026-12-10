"""Find free spots for silkscreen labels next to each connector and write labels.json (read by gen_pcb via placement.py).

    python autolabel.py        (needs layout.json from dump_layout.py)

A label is placed only where its box clears every courtyard / pad on the top side by 0.3 mm and stays 1 mm inside the
board edge.  Candidates are tried around the connector, nearest first.
"""
import json
import placement as PL

SIZE = 1.0          # text height mm
CW = 0.78 * SIZE    # approx character width
LABELS = {  # ref: (text, priority positions)
    "J1": "BATTERY",
    "J2": "DOCK",
    "J3": "BUTTON",
    "J4": "JETSON",
    "J5": "USB 5V",
    "J6": "SEN66",
    "J8": "LIDAR",
    "J10": "M1",
    "J11": "M2",
    "J12": "M3",
    "J13": "M4",
    "J14": "ENC1",
    "J15": "ENC2",
    "J16": "ENC3",
    "J17": "ENC4",
    "J18": "GLOW",
    "J19": "IR",
    "J20": "FAN",
    "JP1": "FORCE ON",
    "JP2": "BAT 5V",
    "U6": "5V D36V50F5",
    "U7": "12V S13V25F12",
    "F1": "20A",
}

d = json.load(open("layout.json"))
obst = []
for f in d:
    if f["crt"]:
        xs = [p[0] for p in f["crt"]]; ys = [p[1] for p in f["crt"]]
        if f["ref"] not in ("U6", "U7"):
            obst.append((min(xs), min(ys), max(xs), max(ys)))
        else:                                   # modules: only their pads block (labels under the module are hidden
            pass                                # but harmless) - keep them out of the module area anyway
            obst.append((min(xs), min(ys), max(xs), max(ys)))
import os
_side = {}
if os.path.exists("tracks.json"):               # pad sides (F / B / T) from zoom_plot.py dump
    for r_, n_, l_, t_, rr_, b_, lay_, net_ in json.load(open("tracks.json"))["P"]:
        _side[(r_, n_, round(l_, 2), round(t_, 2))] = lay_
for f in d:
    for n, l, t, r, b, net in f["pads"]:
        if _side.get((f["ref"], n, round(l, 2), round(t, 2)), "T") != "B":      # bottom SMD pads do not block top silk
            obst.append((l, t, r, b))
placed = []


def free(box, m=0.3):
    l, t, r, b = box
    if l < 1.0 or t < 1.0 or r > PL.W - 1.0 or b > PL.H - 1.0:
        return False
    for (L, T, R, B) in obst + placed:
        if l < R + m and r > L - m and t < B + m and b > T - m:
            return False
    return True


out = []
ORDER = ["J8", "J3", "J5", "J4", "J18", "J19", "J6", "J1", "J2", "J10", "J11", "J12", "J13", "J20"]
d_sorted = sorted(d, key=lambda f: ORDER.index(f["ref"]) if f["ref"] in ORDER else 99)
for f in d_sorted:
    ref = f["ref"]
    if ref not in LABELS or not f["crt"]:
        continue
    text = LABELS[ref]
    xs = [p[0] for p in f["crt"]]; ys = [p[1] for p in f["crt"]]
    l, t, r, b = min(xs), min(ys), max(xs), max(ys)
    cx, cy = (l + r) / 2, (t + b) / 2
    best = None
    for rot in (0, 90):
        w, h = (len(text) * CW, SIZE * 1.2) if rot == 0 else (SIZE * 1.2, len(text) * CW)
        cands = []
        step = 0.5
        for k in range(0, 7):          # at most 3 mm away: a label far from its part misleads
            dd = k * step
            for (x, y) in ((cx, b + 0.4 + h / 2 + dd), (cx, t - 0.4 - h / 2 - dd), (r + 0.4 + w / 2 + dd, cy), (l - 0.4 - w / 2 - dd, cy),
                           (r + 0.4 + w / 2 + dd, b - h / 2), (l - 0.4 - w / 2 - dd, b - h / 2),
                           (r + 0.4 + w / 2 + dd, t + h / 2), (l - 0.4 - w / 2 - dd, t + h / 2)):
                for sx in (0, -1.5, 1.5, -3, 3):
                    X, Y = (x + sx, y) if rot == 0 else (x, y + sx)
                    cands.append((dd + abs(sx) * 0.5 + (0 if rot == 0 else 1.0), X, Y))
        for score, X, Y in sorted(cands):
            box = (X - w / 2, Y - h / 2, X + w / 2, Y + h / 2)
            if free(box):
                if best is None or score < best[0]:
                    best = (score, X, Y, rot, box)
                break
    if best:
        placed.append(best[4])
        out.append((text, round(best[1], 2), round(best[2], 2), best[3], SIZE))
    else:
        print("no room for label", ref, text)
fd = {f["ref"]: f for f in d}
import math
for ref in ("J14", "J15", "J16", "J17"):       # encoder sockets: "G" right at pin 1 (GND, black wire)
    pads = fd[ref]["pads"]
    p1 = [p for p in pads if p[0] == "1"][0]; p4 = [p for p in pads if p[0] == "4"][0]
    px, py = (p1[1] + p1[3]) / 2, (p1[2] + p1[4]) / 2
    qy = (p4[2] + p4[4]) / 2
    xs = [q[0] for q in fd[ref]["crt"]]; ys = [q[1] for q in fd[ref]["crt"]]
    l, t, r, b = min(xs), min(ys), max(xs), max(ys)
    w, h = 0.9, 1.1
    end_y = (b + 0.75) if py > qy else (t - 0.75)          # just beyond the pin-1 end of the socket
    done = False
    for X, Y in ((px, end_y), (px - 1.0, end_y), (px + 1.0, end_y), (r + 0.7, py), (l - 0.7, py),
                 (px, end_y + (0.5 if py > qy else -0.5))):
        box = (X - w / 2, Y - h / 2, X + w / 2, Y + h / 2)
        if free(box, 0.12) and math.hypot(X - px, Y - py) <= 3.0:
            placed.append(box); out.append(("G", round(X, 2), round(Y, 2), 0, 0.9)); done = True
            break
    if not done:
        raise SystemExit(f"FAIL: no room for the G mark at {ref} pin 1")
for ref, pin, txt in ():
    pads = [p for p in fd[ref]["pads"] if p[0] == pin]
    px = (pads[0][1] + pads[0][3]) / 2; py = (pads[0][2] + pads[0][4]) / 2
    w, h = len(txt) * 0.62, 1.0
    done = False
    for dd in [k * 0.2 for k in range(0, 15)]:
        for X, Y in ((px + 1.3 + w / 2 + dd, py), (px - 1.3 - w / 2 - dd, py), (px, py - 1.4 - dd), (px, py + 1.4 + dd)):
            box = (X - w / 2, Y - h / 2, X + w / 2, Y + h / 2)
            if free(box):
                placed.append(box); out.append((txt, round(X, 2), round(Y, 2), 0, 0.8)); done = True
                break
        if done:
            break
    if not done:
        print("no room for", ref, txt)


def nearest(x, y):
    return min(((abs((p[1] + p[3]) / 2 - x) + abs((p[2] + p[4]) / 2 - y), f["ref"], p[0]) for f in d if f["ref"][0] == "J"
                for p in f["pads"] if p[0]), key=lambda t: t[0])
keep = []
for o in out:
    if o[0] in ("+", "G"):
        _, r_, pin = nearest(o[1], o[2])
        if pin != "1":
            print("dropped misleading mark near", r_, pin); continue
    keep.append(o)
out = keep
json.dump(out, open("labels.json", "w"), indent=1)
print("labels placed:", len(out))
