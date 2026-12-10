"""Compare the netlist KiCad extracts from the schematic with design.py.  usage: check_netlist.py <netlist.net>"""
import sys
from kisexp import loads, child, children
import design

net = loads(open(sys.argv[1], encoding="utf-8").read())
kic = {}
for n in children(child(net, "nets"), "net"):
    name = child(n, "name")[1].lstrip("/")
    for node in children(n, "node"):
        kic[(child(node, "ref")[1], child(node, "pin")[1])] = name
mine = {}
for name, pins in design.nets().items():
    for ref, pin in pins:
        mine[(ref, pin)] = name
bad = 0
for k in sorted(set(kic) | set(mine)):
    a, b = kic.get(k), mine.get(k)
    if k[0].startswith("#"):
        continue
    if b is None and a is not None and a.startswith("unconnected-"):
        continue
    if a != b:
        bad += 1
        print("MISMATCH", k, "kicad:", a, "design:", b)
comps = children(child(net, "components"), "comp")
print(f"kicad: {len(comps)} components, {len(set(kic.values()))} nets incl. unconnected stubs; design: {len(design.PARTS)} parts, {len(design.nets())} nets; mismatches: {bad}")
