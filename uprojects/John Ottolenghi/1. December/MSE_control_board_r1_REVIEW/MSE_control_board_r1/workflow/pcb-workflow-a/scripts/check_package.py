"""Check the PCBWay package against the board:   <KiCad python> check_package.py "<package folder>"

 - gerber zip holds all 4 copper layers, masks, paste, silk, outline and both drill files
 - outline in the gerber = placement.W x placement.H
 - number of drilled holes in the zip = plated holes (pads + vias) and non-plated holes on the board
 - every fitted BOM reference is in the pick-and-place file and nowhere twice; not-fitted parts are absent
 - package files are newer than the board file (nothing stale)
"""
import csv, io, os, re, sys, zipfile
import pcbnew
from placement import W as BOARD_W, H as BOARD_H

pkg = sys.argv[1]
P = "MSE_control_r1"
ok = True


def check(cond, msg):
    global ok
    print(("  ok   " if cond else "  FAIL ") + msg)
    ok = ok and cond


b = pcbnew.LoadBoard("mse_control.kicad_pcb")
z = zipfile.ZipFile(os.path.join(pkg, f"{P}_gerbers.zip"))
names = z.namelist()
for lay in ("F_Cu", "In1_Cu", "In2_Cu", "B_Cu", "F_Mask", "B_Mask", "F_Paste", "B_Paste", "F_Silkscreen", "B_Silkscreen", "Edge_Cuts"):
    check(any(n.endswith(f"-{lay}.gbr") for n in names), f"gerber layer {lay}")
check(any(n.endswith("-PTH.drl") for n in names) and any(n.endswith("-NPTH.drl") for n in names), "drill files PTH + NPTH")

# outline extents from the Edge_Cuts gerber (format: mm, FSLAX46Y46 -> 1e-6 mm units)
g = z.read([n for n in names if n.endswith("-Edge_Cuts.gbr")][0]).decode()
m = re.search(r"%FSLAX(\d)(\d)Y", g)
dec = int(m.group(2))
xs = [int(v) / 10 ** dec for v in re.findall(r"X(-?\d+)", g)]
ys = [int(v) / 10 ** dec for v in re.findall(r"Y(-?\d+)", g)]
w, h = max(xs) - min(xs), max(ys) - min(ys)
check(abs(w - BOARD_W) < 0.2 and abs(h - BOARD_H) < 0.2, f"outline in gerber {w:.2f} x {h:.2f} mm")


def hits(name):
    t = z.read([n for n in names if n.endswith(name)][0]).decode()
    body = t.split("%", 1)[1] if "%" in t else t
    return len(re.findall(r"^X-?[\d.]+Y-?[\d.]+", body, re.M))


pth = npth = 0
for fp in b.GetFootprints():
    for pad in fp.Pads():
        if pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
            pth += 1
        elif pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
            npth += 1
vias = sum(1 for t in b.GetTracks() if t.GetClass() == "PCB_VIA")
check(hits("-PTH.drl") == pth + vias, f"plated holes: drill file {hits('-PTH.drl')} = board {pth} pads + {vias} vias")
check(hits("-NPTH.drl") == npth, f"non-plated holes: drill file {hits('-NPTH.drl')} = board {npth}")

# BOM vs pick-and-place
bom_refs, dnp_refs, section = [], [], "fit"
for row in csv.reader(open(os.path.join(pkg, f"{P}_BOM.csv"), encoding="utf-8")):
    if not row:
        continue
    if row[0].startswith("NOT FITTED"):
        section = "dnp"; continue
    if row[0] == "Item #":
        continue
    refs = [r.strip() for r in row[1].split(",")]
    (bom_refs if section == "fit" else dnp_refs).extend(refs)
pos = [r[0] for r in list(csv.reader(open(os.path.join(pkg, f"{P}_centroid_both_sides.csv"), encoding="utf-8")))[1:]]
check(len(pos) == len(set(pos)), "no reference twice in the pick-and-place file")
check(set(pos) == set(bom_refs), f"pick-and-place refs ({len(pos)}) = fitted BOM refs ({len(bom_refs)})"
      + ("" if set(pos) == set(bom_refs) else f"  only BOM: {sorted(set(bom_refs) - set(pos))[:8]} only pos: {sorted(set(pos) - set(bom_refs))[:8]}"))
check(not (set(dnp_refs) & set(pos)), f"not-fitted parts {dnp_refs} are not in the pick-and-place file")
top = [r[0] for r in list(csv.reader(open(os.path.join(pkg, f"{P}_centroid_top.csv"), encoding="utf-8")))[1:]]
bot = [r[0] for r in list(csv.reader(open(os.path.join(pkg, f"{P}_centroid_bottom.csv"), encoding="utf-8")))[1:]]
check(sorted(top + bot) == sorted(pos), f"top ({len(top)}) + bottom ({len(bot)}) = both sides ({len(pos)})")

# board side of each part in the centroid file matches the board
side = {fp.GetReference(): ("bottom" if fp.IsFlipped() else "top") for fp in b.GetFootprints()}
check(all(side[r] == "top" for r in top) and all(side[r] == "bottom" for r in bot), "part sides match the board")

tb = os.path.getmtime("mse_control.kicad_pcb")
stale = [n for n in os.listdir(pkg) if n.startswith(P) and not n.endswith((".md", ".txt", "labelled_board.png"))
         and os.path.getmtime(os.path.join(pkg, n)) < tb - 1]
check(not stale, "no package file older than the board" + (f": {stale}" if stale else ""))
print("PACKAGE", "OK" if ok else "HAS PROBLEMS")
sys.stdout.flush()
os._exit(0 if ok else 1)
