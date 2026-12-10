"""Write the assembly BOM (csv + xlsx) from design.py.   python make_bom.py

Lines are grouped by manufacturer part number.  Not-fitted parts (Pololu modules, spare header, DNP link) and the
test pads / mounting holes are listed separately at the bottom so PCBWay sees them but does not buy them.
"""
import csv, pathlib, re
import design

HERE = pathlib.Path(__file__).parent
OUT = HERE / "fab"
OUT.mkdir(exist_ok=True)
NAME = "MSE_control_r1"
THT_FP = ("TerminalBlock", "PinHeader", "AMASS", "Fuseholder_Blade", "Pololu", "PicoBlade")


def refkey(r):
    m = re.match(r"([A-Za-z]+)(\d+)", r)
    return (m.group(1), int(m.group(2)))


groups, dnp = {}, []
for p in design.PARTS:
    if p["ref"].startswith(("H", "TP")):
        continue
    if p["dnp"]:
        dnp.append(p)
        continue
    groups.setdefault((p["mpn"], p["fp"]), []).append(p)

NOTES = {
    "SC0915": "reflow as a castellated SMT module (Raspberry Pi Pico, no headers). Leave unprogrammed.",
    "3568": "holder only - the 20 A mini blade fuse is NOT soldered (customer fits it)",
    "61300211121": "fit the 2-pin header; do NOT fit a jumper shunt",
    "61300311121": "fit the 3-pin header; do NOT fit a jumper shunt",
    "DRV8874PWPR": "exposed thermal pad must be soldered (thermal vias under it)",
    "CSD18510Q5B": "exposed drain pad must be soldered",
    "DMT6007LFG-7": "exposed drain pad must be soldered",
    "LTC4368IMS-1#PBF": "must be the -1 version (LTC4368IMS-1), not -2",
}

rows = []
for (mpn, fp), parts in groups.items():
    refs = sorted((p["ref"] for p in parts), key=refkey)
    p = parts[0]
    kind = "THT" if any(k in fp for k in THT_FP) else "SMD"
    rows.append([", ".join(refs), len(refs), p["mfr"], mpn, p["value"], p["desc"], fp.split(":")[1], kind, NOTES.get(mpn, "")])
rows.sort(key=lambda r: refkey(r[0].split(",")[0]))
header = ["Item #", "Ref Des", "Qty", "Manufacturer", "Mfg Part #", "Value", "Description", "Footprint", "Type", "Notes"]
table = [[i + 1] + r for i, r in enumerate(rows)]
nf = []
for p in sorted(dnp, key=lambda p: refkey(p["ref"])):
    nf.append(["DNP", p["ref"], 0, p["mfr"], p["mpn"], p["value"], p["desc"], p["fp"].split(":")[1], "-",
               "DO NOT FIT / DO NOT BUY (customer fits)" if "Pololu" in p["mfr"] else "DO NOT FIT / DO NOT BUY"])

with open(OUT / f"{NAME}_BOM.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(header)
    w.writerows(table)
    w.writerow([])
    w.writerow(["NOT FITTED (footprint only)"])
    w.writerows(nf)
try:
    import openpyxl
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "BOM"
    ws.append(header)
    for r in table + [[]] + [["NOT FITTED (footprint only)"]] + nf:
        ws.append(r)
    for col, width in zip("ABCDEFGHIJ", (7, 34, 5, 18, 22, 14, 60, 44, 6, 44)):
        ws.column_dimensions[col].width = width
    wb.save(OUT / f"{NAME}_BOM.xlsx")
    x = "csv + xlsx"
except ImportError:
    x = "csv only"
smd = sum(r[2] for r in table if r[8] == "SMD")
tht = sum(r[2] for r in table if r[8] == "THT")
missing = [r[1] for r in table if not r[4]]
print(f"BOM {x}: {len(table)} lines, {smd} SMD + {tht} THT fitted parts; not fitted: {', '.join(p['ref'] for p in dnp)}")
print("lines without a part number:", missing or "none")
