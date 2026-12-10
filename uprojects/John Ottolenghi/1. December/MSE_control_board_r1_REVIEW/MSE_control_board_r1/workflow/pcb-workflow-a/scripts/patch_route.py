"""Route ONE leftover connection on the routed board with a small grid maze router.

    python patch_route.py NET REF.PAD REF.PAD x0 y0 x1 y1        (needs tracks.json from `zoom_plot.py dump`)

Layers: F.Cu and B.Cu (preferred) and, as a last resort, a short run on In2.Cu (the VSYS plane; KiCad refills the plane
around the track, leaving a thin slit).  In1.Cu (GND plane) is never used, so the ground plane stays solid.
Works on a window of the board at 0.05 mm resolution.  Every piece of copper of another net (tracks, vias, pads) is an
obstacle, grown by half the new track width + the clearance (+ 0.03 mm margin); on the inner layer every via and
through-hole pad of ANY net is an obstacle.  Outer-layer pours are ignored (KiCad refills them around the new copper).
The result goes to patch_tracks.json; apply_patch.py puts it on the board and the normal DRC checks it.
"""
import heapq, json, math, sys
import numpy as np
from scipy import ndimage

NET, A, B = sys.argv[1], sys.argv[2], sys.argv[3]
X0, Y0, X1, Y1 = map(float, sys.argv[4:8])
RIP = set()                              # nets whose autorouted (unlocked) copper is lifted first: --rip NET1,NET2
if "--rip" in sys.argv:
    RIP = {"/" + n for n in sys.argv[sys.argv.index("--rip") + 1].split(",")}
RES = 0.05
W, CLR, MARGIN = 0.2, 0.15, 0.03
PAD_MARGIN = float(sys.argv[sys.argv.index("--padmargin") + 1]) if "--padmargin" in sys.argv else 0.3
PLANE_CLR = 0.25                     # to via / pad barrels on the inner layer (zone clearance is 0.2)
VIA_D, VIA_DRILL = 0.6, 0.3
LAYERS = ["F.Cu", "B.Cu", "In2.Cu"]
LAYER_COST = [1.0, 1.0, 4.0]
nx, ny = int(round((X1 - X0) / RES)) + 1, int(round((Y1 - Y0) / RES)) + 1
d = json.load(open("tracks.json"))
net_full = "/" + NET
occ = [np.zeros((nx, ny), bool) for _ in LAYERS]       # copper of OTHER nets per layer (inner: every barrel)
inner_all = np.zeros((nx, ny), bool)                   # every via / THT barrel of any net
any_pad = np.zeros((nx, ny), bool)


def box(l, t, r, b):
    i0, i1 = max(0, int(math.ceil((l - X0) / RES))), min(nx - 1, int(math.floor((r - X0) / RES)))
    j0, j1 = max(0, int(math.ceil((t - Y0) / RES))), min(ny - 1, int(math.floor((b - Y0) / RES)))
    return (slice(i0, i1 + 1), slice(j0, j1 + 1)) if i0 <= i1 and j0 <= j1 else None


def paint_seg(arr, x1, y1, x2, y2, half):
    s = box(min(x1, x2) - half, min(y1, y2) - half, max(x1, x2) + half, max(y1, y2) + half)
    if s is None:
        return
    gx = (X0 + np.arange(s[0].start, s[0].stop) * RES)[:, None]
    gy = (Y0 + np.arange(s[1].start, s[1].stop) * RES)[None, :]
    dx, dy = x2 - x1, y2 - y1
    L2 = dx * dx + dy * dy
    if L2 == 0:
        m = (gx - x1) ** 2 + (gy - y1) ** 2 <= half * half
    else:
        t = np.clip(((gx - x1) * dx + (gy - y1) * dy) / L2, 0, 1)
        m = (gx - (x1 + t * dx)) ** 2 + (gy - (y1 + t * dy)) ** 2 <= half * half
    arr[s] |= m


pads = {}
for ref, num, l, t, r, b, lay, net in d["P"]:
    pads.setdefault(f"{ref}.{num}", []).append((l, t, r, b, lay, net))
    if num == "" and net == "" and lay == "B":          # paste-only apertures of a top-side module (no copper)
        continue
    s = box(l, t, r, b)
    if s is None:
        continue
    any_pad[s] = True
    if lay == "T":
        inner_all[s] = True
    if net != net_full:
        for li in ((0, 1) if lay == "T" else (0,) if lay == "F" else (1,)):
            occ[li][s] = True
for it in d["T"]:
    if it[1 if False else 0] in ("via", "trk") and it[4 if it[0] == "via" else 7] in RIP and not it[-1]:
        continue                                        # lifted
    if it[0] == "via":
        _, x, y, dia, net = it[:5]
        paint_seg(inner_all, x, y, x, y, dia / 2)
        if net != net_full:
            paint_seg(occ[0], x, y, x, y, dia / 2); paint_seg(occ[1], x, y, x, y, dia / 2)
    else:
        _, x1, y1, x2, y2, w, layer, net = it[:8]
        if net != net_full and layer in LAYERS:
            paint_seg(occ[LAYERS.index(layer)], x1, y1, x2, y2, w / 2)
occ[2] = inner_all
dist = [ndimage.distance_transform_edt(~o) * RES for o in occ]
ok_track = [dist[0] >= W / 2 + CLR + MARGIN, dist[1] >= W / 2 + CLR + MARGIN, dist[2] >= W / 2 + PLANE_CLR + MARGIN]
ok_via = ((dist[0] >= VIA_D / 2 + CLR + MARGIN) & (dist[1] >= VIA_D / 2 + CLR + MARGIN)
          & (dist[2] >= VIA_D / 2 + PLANE_CLR + MARGIN)
          & (ndimage.distance_transform_edt(~any_pad) * RES >= VIA_D / 2 + PAD_MARGIN))     # via to any pad edge


def pad_cells(key):
    out = []
    for l, t, r, b, lay, net in pads[key]:
        assert net == net_full, (key, net)
        i, j = int(round(((l + r) / 2 - X0) / RES)), int(round(((t + b) / 2 - Y0) / RES))
        out.append((i, j, 0 if lay in ("F", "T") else 1))
        s = box(l, t, r, b)                         # the pad itself is own copper: free it (still clear of neighbours)
        for li in ((0, 1) if lay == "T" else (0,) if lay == "F" else (1,)):
            ok_track[li][s] |= dist[li][s] >= W / 2 + CLR
    return out


start, goal = pad_cells(A), pad_cells(B)
goal_set = set(goal)
MOVES = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0), (1, 1, 1.4142), (1, -1, 1.4142), (-1, 1, 1.4142), (-1, -1, 1.4142)]
VIA_COST, TURN_COST = 60.0, 0.6
best, prev, heap, end = {}, {}, [], None
for i, j, k in start:
    heapq.heappush(heap, (0.0, i, j, k, -1)); best[(i, j, k, -1)] = 0.0
while heap:
    c, i, j, k, m = heapq.heappop(heap)
    if best.get((i, j, k, m), 1e18) < c:
        continue
    if (i, j, k) in goal_set:
        end = (i, j, k, m); break
    okk, lc = ok_track[k], LAYER_COST[k]
    for mi, (di, dj, w) in enumerate(MOVES):
        a, b2 = i + di, j + dj
        if 0 <= a < nx and 0 <= b2 < ny and okk[a, b2]:
            nc = c + w * lc + (TURN_COST if (m != mi and m != -1) else 0.0)
            key = (a, b2, k, mi)
            if nc < best.get(key, 1e18):
                best[key] = nc; prev[key] = (i, j, k, m); heapq.heappush(heap, (nc, a, b2, k, mi))
    if ok_via[i, j]:
        for k2 in range(len(LAYERS)):
            if k2 != k and ok_track[k2][i, j]:
                key = (i, j, k2, -1)
                nc = c + VIA_COST
                if nc < best.get(key, 1e18):
                    best[key] = nc; prev[key] = (i, j, k, m); heapq.heappush(heap, (nc, i, j, k2, -1))
if end is None:
    for k in range(len(LAYERS)):
        cells = {(i, j) for (i, j, kk, m) in best if kk == k}
        if cells:
            ii = [c[0] for c in cells]; jj = [c[1] for c in cells]
            nv = sum(1 for (i, j) in cells if ok_via[i, j])
            print(f"  from {A}: reached {len(cells)} cells on {LAYERS[k]}, x {X0 + min(ii) * RES:.1f}..{X0 + max(ii) * RES:.1f}, "
                  f"y {Y0 + min(jj) * RES:.1f}..{Y0 + max(jj) * RES:.1f}, via sites {nv}")
    raise SystemExit(f"NO PATH for {NET} {A} -> {B} in this window")
path = [end]
while path[-1] in prev:
    path.append(prev[path[-1]])
path.reverse()
pts = [(round(X0 + i * RES, 3), round(Y0 + j * RES, 3), k) for i, j, k, m in path]
tracks, vias = [], []
seg_start = pts[0]
for n in range(1, len(pts)):
    a, b2 = pts[n - 1], pts[n]
    c = pts[n + 1] if n + 1 < len(pts) else None
    if a[2] != b2[2]:                                   # layer change (same x, y): close the segment, drop a via
        if (seg_start[0], seg_start[1]) != (a[0], a[1]):
            tracks.append((LAYERS[a[2]], seg_start[0], seg_start[1], a[0], a[1]))
        vias.append((a[0], a[1]))
        seg_start = b2
        continue
    d1 = (round(b2[0] - a[0], 3), round(b2[1] - a[1], 3))
    if c is None or c[2] != b2[2] or (round(c[0] - b2[0], 3), round(c[1] - b2[1], 3)) != d1:
        if c is not None and c[2] != b2[2]:
            continue                                    # the layer-change branch closes this segment
        tracks.append((LAYERS[b2[2]], seg_start[0], seg_start[1], b2[0], b2[1]))
        seg_start = b2
try:
    allp = json.load(open("patch_tracks.json"))
except FileNotFoundError:
    allp = []
allp = [p for p in allp if p["net"] != NET]
allp.append(dict(net=NET, width=W, via=[VIA_D, VIA_DRILL], tracks=tracks, vias=vias, frm=A, to=B, rip=sorted(n.lstrip("/") for n in RIP)))
json.dump(allp, open("patch_tracks.json", "w"), indent=1)
by_layer = {}
for L, x1, y1, x2, y2 in tracks:
    by_layer[L] = by_layer.get(L, 0.0) + math.hypot(x2 - x1, y2 - y1)
print(f"{NET}: {A} -> {B}: {len(tracks)} segments, {len(vias)} vias; length per layer (mm): " + ", ".join(f"{k} {v:.1f}" for k, v in by_layer.items()))
print("    vias", vias)
