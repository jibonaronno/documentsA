"""Build the JLC and PCBWay fab packages from the current board.

Run with the system python (needs openpyxl) from 1_KiCad_project:
    python progress/make_fab.py
Writes ../JLCPROD and ../PCBWAYPROD (old contents of the generated subfolders are replaced).
Part data comes from the board footprints (fields are kept in sync with the schematic: DRC parity).
"""
import csv, json, os, re, shutil, subprocess, sys, zipfile
from collections import OrderedDict
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment

KBIN = r"C:\Program Files\KiCad\10.0\bin"
if not os.path.isdir(KBIN):      # per-user KiCad install
    KBIN = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "KiCad", "10.0", "bin")
CLI = os.path.join(KBIN, "kicad-cli.exe")
KPY = os.path.join(KBIN, "python.exe")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
ROOT = os.path.dirname(PROJ)
PCB = os.path.join(PROJ, "sniffi_main.kicad_pcb")
SCH = os.path.join(PROJ, "sniffi_main.kicad_sch")
NAME = "sniffi_main_mma_r3"
JLC = os.path.join(ROOT, "JLCPROD")
PCW = os.path.join(ROOT, "PCBWAYPROD")
TMP = os.path.join(HERE, "_fab_tmp")

LAYERS = "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts"


def run(*args):
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("FAILED: %s\n%s\n%s" % (" ".join(args), r.stdout, r.stderr))
    return r.stdout


def fresh(d):
    """Empty a package folder but keep the hand-written README*.txt."""
    os.makedirs(d, exist_ok=True)
    for fn in os.listdir(d):
        p = os.path.join(d, fn)
        if fn.startswith("README") and fn.endswith(".txt"):
            continue
        shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)


# ---------------------------------------------------------------- gerbers + drill (identical for both fabs)
if os.path.isdir(TMP):
    shutil.rmtree(TMP)
os.makedirs(TMP)
gdir = os.path.join(TMP, "gerbers")
os.makedirs(gdir)
# JLC KiCad guide settings: Protel extensions, no X2, subtract mask from silk, absolute origin, mm, 4.6
run(CLI, "pcb", "export", "gerbers", "-o", gdir, "-l", LAYERS, "--no-x2", "--subtract-soldermask",
    "--precision", "6", "--check-zones", PCB)
run(CLI, "pcb", "export", "drill", "-o", gdir + os.sep, "--format", "excellon", "--drill-origin", "absolute",
    "--excellon-zeros-format", "decimal", "--excellon-oval-format", "alternate", "-u", "mm",
    "--excellon-separate-th", "--generate-map", "--map-format", "gerberx2", PCB)
gfiles = sorted(os.listdir(gdir))

# ---------------------------------------------------------------- placement (KiCad origin, Y up = negated board Y)
posf = os.path.join(TMP, "pos.csv")
run(CLI, "pcb", "export", "pos", "-o", posf, "--format", "csv", "--units", "mm", "--side", "both",
    "--exclude-dnp", PCB)
pos = list(csv.DictReader(open(posf, encoding="utf-8")))

# ---------------------------------------------------------------- part data from the board
pj = os.path.join(TMP, "parts.json")
run(KPY, os.path.join(HERE, "fab_dump_parts.py"), PCB, pj)
parts = {p["ref"]: p for p in json.load(open(pj))}
fitted = [p for p in parts.values() if not p["dnp"] and not p["nobom"]]
dnp = sorted((p for p in parts.values() if p["dnp"]), key=lambda p: p["ref"])
posrefs = {r["Ref"] for r in pos}
assert posrefs == {p["ref"] for p in fitted}, ("BOM/CPL mismatch", posrefs ^ {p["ref"] for p in fitted})


def refkey(r):
    m = re.match(r"([A-Za-z]+)(\d+)", r)
    return (m.group(1), int(m.group(2))) if m else (r, 0)


def group(items):
    g = OrderedDict()
    for p in sorted(items, key=lambda p: refkey(p["ref"])):
        k = (p["value"], p["fp"], p["MPN"], p["LCSC"], p["DIGIKEY"], p["Manufacturer"])
        g.setdefault(k, []).append(p)
    rows = sorted(g.values(), key=lambda ps: refkey(ps[0]["ref"]))
    return rows


def desc(ps):
    # a description common to the group; per-part notes in brackets are dropped when they differ
    ds = {p["Description"] for p in ps}
    if len(ds) == 1:
        return ds.pop()
    return re.sub(r"\s*\(.*\)$", "", ps[0]["Description"])


NO_LCSC_NOTE = "No LCSC stock part: global sourcing / consigned, or fit at PCBWay"
GENERIC_NOTE = "Generic 1% 0603 thick-film (E96 value), any brand"


def note(ps):
    p = ps[0]
    n = []
    if not p["MPN"]:
        n.append(GENERIC_NOTE)
    if p["type"] == "THT":
        n.append("Through-hole: solder after reflow; wire openings face the board edge")
    if p["ref"].startswith("U12"):
        n.append("Reflow only, last reflow cycle; keep top opening uncovered")
    sides = {q["side"] for q in ps}
    if sides == {"bottom"}:
        n.append("Bottom side")
    elif len(sides) == 2:
        n.append("Both sides")
    return "; ".join(n)


rows = group(fitted)
refs = lambda ps: ",".join(p["ref"] for p in ps)

# ---------------------------------------------------------------- xlsx helper
def write_xlsx(path, header, data, title, extra=None):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = title
    ws.append(header)
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="DDDDDD")
    for r in data:
        ws.append(r)
    for col in ws.columns:
        w = max(len(str(c.value or "")) for c in col)
        ws.column_dimensions[col[0].column_letter].width = min(max(10, w + 2), 60)
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A2"
    if extra:
        ws2 = wb.create_sheet(extra[0])
        ws2.append(extra[1])
        for c in ws2[1]:
            c.font = Font(bold=True)
        for r in extra[2]:
            ws2.append(r)
    wb.save(path)


def write_csv(path, header, data):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(data)


def put_gerbers(dst, zipname):
    gd = os.path.join(dst, "gerbers")
    os.makedirs(gd)
    for fn in gfiles:
        shutil.copy2(os.path.join(gdir, fn), gd)
    with zipfile.ZipFile(os.path.join(dst, zipname), "w", zipfile.ZIP_DEFLATED) as z:
        for fn in gfiles:
            if fn.endswith(".gbrjob"):
                continue
            z.write(os.path.join(gdir, fn), fn)


dnp_hdr = ["Designator", "Value", "Footprint", "Manufacturer", "MPN", "Note"]
dnp_rows = [[p["ref"], p["value"], p["fp"], p["Manufacturer"], p["MPN"], "DO NOT PLACE"] for p in dnp]

# ================================================================ JLCPCB
fresh(JLC)
put_gerbers(JLC, NAME + "_gerbers_JLC.zip")
jh = ["Comment", "Designator", "Footprint", "LCSC Part #", "Quantity", "Manufacturer", "MPN", "DIGIKEY",
      "Description", "Type", "Notes"]
jd = []
for ps in rows:
    p = ps[0]
    n = note(ps)
    if not p["LCSC"]:
        n = NO_LCSC_NOTE + ("; " + n if n else "")
    jd.append([p["value"], refs(ps), p["fp"], p["LCSC"], len(ps), p["Manufacturer"], p["MPN"], p["DIGIKEY"],
               desc(ps), p["type"], n])
write_csv(os.path.join(JLC, NAME + "_BOM_JLC.csv"), jh, jd)
write_xlsx(os.path.join(JLC, NAME + "_BOM_JLC.xlsx"), jh, jd, "BOM", ("DNP - not placed", dnp_hdr, dnp_rows))
ch = ["Designator", "Mid X", "Mid Y", "Layer", "Rotation"]
cd = [[r["Ref"], "%.4fmm" % float(r["PosX"]), "%.4fmm" % float(r["PosY"]),
       "Top" if r["Side"] == "top" else "Bottom", "%g" % float(r["Rot"])]
      for r in sorted(pos, key=lambda r: refkey(r["Ref"]))]
write_csv(os.path.join(JLC, NAME + "_CPL_JLC.csv"), ch, cd)

# ================================================================ PCBWay
fresh(PCW)
put_gerbers(PCW, NAME + "_gerbers_PCBWay.zip")
ph = ["Item #", "*Designator", "*Qty", "Manufacturer", "*Mfg Part #", "Description / Value", "*Package / Footprint",
      "Type", "Digi-Key Part #", "LCSC Part #", "Your Instructions / Notes"]
pd = []
for i, ps in enumerate(rows, 1):
    p = ps[0]
    pd.append([i, refs(ps), len(ps), p["Manufacturer"], p["MPN"], "%s (%s)" % (desc(ps), p["value"]), p["fp"],
               p["type"], p["DIGIKEY"], p["LCSC"], note(ps)])
write_csv(os.path.join(PCW, NAME + "_BOM_PCBWay.csv"), ph, pd)
write_xlsx(os.path.join(PCW, NAME + "_BOM_PCBWay.xlsx"), ph, pd, "BOM", ("DNP - do not fit", dnp_hdr, dnp_rows))
wh = ["Designator", "Footprint", "Mid X(mm)", "Mid Y(mm)", "Layer", "Rotation", "Comment"]
wd = [[r["Ref"], r["Package"], "%.4f" % float(r["PosX"]), "%.4f" % float(r["PosY"]),
       "T" if r["Side"] == "top" else "B", "%g" % float(r["Rot"]), r["Val"]]
      for r in sorted(pos, key=lambda r: refkey(r["Ref"]))]
write_csv(os.path.join(PCW, NAME + "_centroid_PCBWay.csv"), wh, wd)
write_xlsx(os.path.join(PCW, NAME + "_centroid_PCBWay.xlsx"), wh, wd, "Centroid")
# drawings PCBWay asks for with turnkey assembly
run(CLI, "sch", "export", "pdf", "-o", os.path.join(PCW, NAME + "_schematic.pdf"), SCH)
run(CLI, "pcb", "export", "pdf", "-o", os.path.join(PCW, NAME + "_assembly_top.pdf"), "-l", "F.Fab,Edge.Cuts",
    "--cdnp", "--mode-single", PCB)
run(CLI, "pcb", "export", "pdf", "-o", os.path.join(PCW, NAME + "_assembly_bottom.pdf"), "-l", "B.Fab,Edge.Cuts",
    "--cdnp", "--mirror", "--mode-single", PCB)

shutil.rmtree(TMP)
top = sum(1 for r in pos if r["Side"] == "top")
print("gerber files:", len(gfiles), gfiles)
print("BOM lines:", len(rows), " placed parts:", len(pos), " top:", top, " bottom:", len(pos) - top,
      " DNP:", len(dnp))
print("no LCSC:", [refs(ps) for ps in rows if not ps[0]["LCSC"]])
print("no MPN:", [refs(ps) for ps in rows if not ps[0]["MPN"]])
