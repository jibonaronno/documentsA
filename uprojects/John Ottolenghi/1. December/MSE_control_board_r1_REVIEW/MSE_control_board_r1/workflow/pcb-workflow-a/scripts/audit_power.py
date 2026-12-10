"""Power-copper audit of the routed board (needs tracks.json from `zoom_plot.py dump`).

For every high-current pad: how much copper feeds it, compared with the current it must carry.
  capacity = tracks leaving the pad (IPC-2221 outer layer, 1 oz, 20 C rise) + vias in / next to the pad
             (0.4 mm drill 2.5 A, 0.3 mm drill 1.8 A each).  Through-hole pads sit directly in the inner planes.
GND pads also get the top / bottom ground pour, which is NOT counted here (so GND numbers are pessimistic).
    python audit_power.py
"""
import json, math

d = json.load(open("tracks.json"))
TR = [t for t in d["T"] if t[0] == "trk"]
VI = [t for t in d["T"] if t[0] == "via"]
PADS = d["P"]


def amps(width_mm, dT=20.0):
    area = (width_mm / 0.0254) * 1.378          # mil^2, 1 oz
    return 0.048 * dT ** 0.44 * area ** 0.725


def pad(ref, num):
    return [p for p in PADS if p[0] == ref and p[1] == num]


def feed(ref, num):
    """(track amps, via amps, is THT, n tracks, n vias) summed over all pads with this number.
    MOSFET drains: pins 5-8 and the tab (9) are one piece of copper, so they are counted together."""
    ps = pad(ref, num)
    if ref.startswith("Q") and num == "9":
        ps = [p for n in ("5", "6", "7", "8", "9") for p in pad(ref, n)]
    net = ps[0][7]
    tht = any(p[6] == "T" for p in ps)
    seen_t, seen_v = set(), set()
    ta = va = 0.0
    for p in ps:
        l, t, r, b, lay = p[2], p[3], p[4], p[5], p[6]
        layname = {"F": "F.Cu", "B": "B.Cu"}.get(lay)
        for i, tr in enumerate(TR):
            _, x1, y1, x2, y2, w, tl, tn = tr[:8]
            if tn != net or (layname and tl != layname):
                continue
            ins1 = l - 0.05 <= x1 <= r + 0.05 and t - 0.05 <= y1 <= b + 0.05
            ins2 = l - 0.05 <= x2 <= r + 0.05 and t - 0.05 <= y2 <= b + 0.05
            if ins1 != ins2 and i not in seen_t:          # a track that leaves the pad
                seen_t.add(i); ta += amps(w)
        for i, v in enumerate(VI):
            _, x, y, dia, vn = v[:5]
            if vn == net and l - 1.6 <= x <= r + 1.6 and t - 1.6 <= y <= b + 1.6 and i not in seen_v:
                seen_v.add(i); va += 2.5 if dia >= 0.75 else 1.8
    return ta, va, tht, len(seen_t), len(seen_v)


CHECKS = [  # (what, ref, pad, amps needed)
    ("battery + at XT60", "J1", "2", 20), ("20 A fuse in", "F1", "1", 20), ("20 A fuse out", "F1", "2", 20),
    ("switch in (Q1 drain)", "Q1", "9", 20), ("switch out (Q2 drain)", "Q2", "9", 20),
    ("sense resistor in", "R2", "1", 20), ("sense resistor out -> VSYS plane", "R2", "4", 20),
    ("battery - at XT60", "J1", "1", 20), ("shunt battery end", "R1", "4", 20), ("shunt ground end", "R1", "1", 20),
    ("Jetson fuse in", "F5", "1", 5), ("Jetson fuse out", "F5", "2", 5), ("Jetson terminal +", "J4", "1", 5), ("Jetson terminal -", "J4", "2", 5),
    ("5 V module out", "U6", "1", 3), ("USB hub fuse in", "F3", "1", 5), ("USB hub fuse out", "F3", "2", 5), ("USB hub terminal +", "J5", "1", 5),
    ("12 V module out", "U7", "5", 2), ("LiDAR PTC in", "F4", "1", 2), ("LiDAR terminal +", "J8", "1", 2),
    ("dock terminal +", "J2", "1", 5), ("dock fuse in", "F2", "1", 5), ("dock fuse out", "F2", "2", 5), ("dock MOSFET drain", "Q4", "9", 5),
    ("glow PTC in", "F7", "1", 3), ("glow PTC out", "F7", "2", 3), ("glow terminal -", "J18", "2", 3), ("glow MOSFET drain", "Q5", "9", 3),
    ("IR PTC in", "F8", "1", 3), ("IR terminal -", "J19", "2", 3), ("IR MOSFET drain", "Q6", "9", 3),
    ("fan PTC in", "F9", "1", 3), ("fan terminal -", "J20", "2", 3), ("fan MOSFET drain", "Q7", "9", 3),
]
for u, m, j in (("U12", 1, "J10"), ("U13", 2, "J11"), ("U14", 3, "J12"), ("U15", 4, "J13")):
    CHECKS += [(f"motor {m} driver supply (VM)", u, "11", 2), (f"motor {m} driver OUT1", u, "8", 2), (f"motor {m} driver OUT2", u, "10", 2),
               (f"motor {m} terminal M+", j, "1", 2), (f"motor {m} terminal M-", j, "2", 2)]

bad = 0
print(f"{'pad':38s} {'need':>5s} {'tracks':>8s} {'vias':>7s}  result")
for what, ref, num, need in CHECKS:
    ta, va, tht, nt, nv = feed(ref, num)
    net = pad(ref, num)[0][7].strip("/")
    plane = tht and net in ("VSYS", "GND")
    cap = ta + va
    ok = plane or cap >= need
    if not ok:
        bad += 1
    print(f"{what:38s} {need:4d}A {ta:6.1f}A/{nt} {va:5.1f}A/{nv}  {'plane-direct' if plane else ''} {'ok' if ok else '<<< LOW (' + net + ')'}")
print("pads below their current:", bad)
