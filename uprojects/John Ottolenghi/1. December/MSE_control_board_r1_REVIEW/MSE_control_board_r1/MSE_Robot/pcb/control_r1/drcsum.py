import json, collections, sys
d = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "drc.json"))
skip = ("lib_footprint_issues", "lib_footprint_mismatch", "silk_over_copper", "silk_overlap", "silk_edge_clearance")
c = collections.Counter(v["type"] for v in d.get("violations", []))
print("violations:", dict(c))
print("unconnected:", len(d.get("unconnected_items", [])))
n = 0
for v in d.get("violations", []):
    if v["type"] in skip:
        continue
    n += 1
    if n <= int(sys.argv[2]) if len(sys.argv) > 2 else n <= 40:
        print(v["type"], "|", v["description"][:60], "|", " ; ".join(i["description"][:55] + "@(%.1f,%.1f)" % (i["pos"]["x"], i["pos"]["y"]) for i in v["items"])[:230])
