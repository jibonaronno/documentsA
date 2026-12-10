"""Compare every part's schematic pin numbers with its footprint's pad numbers. Run with KiCad's python."""
import os, sys
import pcbnew
from design import PARTS

FP_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(sys.executable))), "10.0", "share", "kicad", "footprints")
if not os.path.isdir(FP_DIR):
    FP_DIR = os.path.join(os.path.dirname(os.path.dirname(sys.executable)), "share", "kicad", "footprints")

HERE = os.path.dirname(os.path.abspath(__file__))


def lib_dir(lib):
    """Project libraries (mse.pretty next to this script) win over KiCad's own."""
    local = os.path.join(HERE, lib + ".pretty")
    return local if os.path.isdir(local) else os.path.join(FP_DIR, lib + ".pretty")


seen = {}
bad = 0
for p in PARTS:
    lib, name = p["fp"].split(":")
    key = p["fp"]
    if key not in seen:
        fp = pcbnew.FootprintLoad(lib_dir(lib), name)
        if fp is None:
            print("MISSING FOOTPRINT", key)
            bad += 1
            seen[key] = None
            continue
        pads = {}
        for pad in fp.Pads():
            n = pad.GetNumber()
            sz = pad.GetSize()
            pos = pad.GetPosition()
            pads.setdefault(n, []).append((round(pos.x / 1e6, 2), round(pos.y / 1e6, 2), round(sz.x / 1e6, 2), round(sz.y / 1e6, 2)))
        bb = fp.GetBoundingBox(False, False)
        seen[key] = (pads, round(bb.GetWidth() / 1e6, 1), round(bb.GetHeight() / 1e6, 1))
    if seen[key] is None:
        continue
    pads = seen[key][0]
    want = set(p["pins"].keys())
    have = set(k for k in pads if k != "")
    if want - have:
        print(f"{p['ref']:5s} {name}: schematic pins with NO pad: {sorted(want - have)}   pads: {sorted(have)}")
        bad += 1
    if have - want:
        print(f"{p['ref']:5s} {name}: pads with no schematic pin: {sorted(have - want)}")
        bad += 1
print("problems:", bad)
if "-v" in sys.argv:
    for key, v in seen.items():
        if v:
            print(key, v[1], "x", v[2], "mm")
            for n, lst in sorted(v[0].items()):
                print("    ", n, lst)
