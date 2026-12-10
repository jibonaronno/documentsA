"""Write mse_control.kicad_sch from design.py: one sheet, every pin joined by a net label.

    python gen_sch.py            (any Python 3; needs only the KiCad symbol libraries on disk)
"""
import copy, json, os, pathlib, uuid
from kisexp import Q, loads, dumps, child, children
import design

HERE = pathlib.Path(__file__).parent
NAME = "mse_control"
SYMDIR = (pathlib.Path(os.environ["KICAD_BIN"]).parent / "share" / "kicad" / "symbols" if os.environ.get("KICAD_BIN")
          else pathlib.Path(os.path.expandvars(r"%LOCALAPPDATA%\Programs\KiCad\10.0\share\kicad\symbols")))
NS = uuid.UUID("6d2e2b11-0000-4000-8000-000000000001")
ROOT = str(uuid.uuid5(NS, "root"))
G = 2.54


def uid(*key):
    return Q(str(uuid.uuid5(NS, "/".join(str(k) for k in key))))


_libs = {}


def lib(name):
    if name not in _libs:
        local = HERE / f"{name}.kicad_sym"          # project library (parts KiCad does not ship) wins
        _libs[name] = loads((local if local.exists() else SYMDIR / f"{name}.kicad_sym").read_text(encoding="utf-8"))
    return _libs[name]


def find(libname, sym):
    for e in lib(libname):
        if isinstance(e, list) and e and e[0] == "symbol" and e[1] == sym:
            return e
    raise KeyError(f"{libname}:{sym}")


def flat_symbol(lib_id):
    """Library symbol ready to embed in the schematic (derived symbols are flattened onto their base)."""
    libname, sym = lib_id.split(":")
    node = find(libname, sym)
    ext = child(node, "extends")
    if ext:
        base = copy.deepcopy(find(libname, ext[1]))
        base_name = ext[1]
        props = {p[1]: p for p in children(node, "property")}
        out = []
        for x in base:
            if isinstance(x, list) and x and x[0] == "property" and x[1] in props:
                out.append(copy.deepcopy(props[x[1]]))
            elif isinstance(x, list) and x and x[0] == "symbol":
                x[1] = Q(sym + x[1][len(base_name):])
                out.append(x)
            else:
                out.append(x)
        node = out
    else:
        node = copy.deepcopy(node)
    node[1] = Q(lib_id)
    return node


def sym_pins(node):
    """[(number, name, etype, x, y, angle, hidden)] for unit 1, normal body style."""
    out = []
    for sub in children(node, "symbol"):
        parts = sub[1].rsplit("_", 2)
        unit, style = int(parts[1]), int(parts[2])
        if unit not in (0, 1) or style not in (0, 1):
            continue
        for p in children(sub, "pin"):
            at = child(p, "at")
            hide = child(p, "hide")
            out.append((child(p, "number")[1], child(p, "name")[1], p[1], float(at[1]), float(at[2]),
                        int(float(at[3])) if len(at) > 3 else 0, bool(hide and hide[1] == "yes")))
    return out


def font(size=1.27, hide=False, justify=None):
    e = ["effects", ["font", ["size", size, size]]]
    if justify:
        e.append(["justify"] + justify)
    if hide:
        e.append(["hide", "yes"])
    return e


def prop(name, value, x, y, hide=False, justify=None):
    return ["property", Q(name), Q(value), ["at", round(x, 3), round(y, 3), 0], font(hide=hide, justify=justify)]


LABEL_DIR = {0: (180, ["right", "bottom"]), 180: (0, ["left", "bottom"]), 90: (270, ["right", "bottom"]),
             270: (90, ["left", "bottom"])}


def build():
    lib_syms = {}
    placed = []
    # ---- measure every part
    items = []
    for p in design.PARTS:
        if p["sym"] not in lib_syms:
            lib_syms[p["sym"]] = flat_symbol(p["sym"])
        pins = sym_pins(lib_syms[p["sym"]])
        nums = {x[0] for x in pins}
        missing = set(p["pins"]) - nums
        extra = nums - set(p["pins"])
        assert not missing, (p["ref"], "pins not in symbol", missing)
        assert not extra, (p["ref"], "symbol pins left unassigned", extra)
        longest = max([len(n) for n in p["pins"].values() if n] + [2])
        lab = longest * 1.1 + 3
        xs = [x[3] for x in pins] or [0]
        ys = [x[4] for x in pins] or [0]
        left = min(xs) - (lab if any(x[5] == 0 for x in pins) else 4)
        right = max(xs) + (lab if any(x[5] == 180 for x in pins) else 4)
        top = max(ys) + (lab if any(x[5] == 270 for x in pins) else 3) + 6
        bot = min(ys) - (lab if any(x[5] == 90 for x in pins) else 3)
        items.append((p, pins, left, right, top, bot))

    # ---- shelf-pack by group
    groups = {}
    for it in items:
        groups.setdefault(it[0]["group"], []).append(it)
    PAGE_W = 800.0
    x0, y = 20.0, 25.0
    texts = []
    for gname in sorted(groups):
        texts.append((gname.upper(), x0, y))
        y += 6
        x, row_h = x0, 0.0
        for p, pins, left, right, top, bot in groups[gname]:
            w, h = right - left + 6, top - bot + 6
            if x + w > PAGE_W:
                x, y, row_h = x0, y + row_h, 0.0
            sx = round((x - left + 3) / G) * G
            sy = round((y + top + 3) / G) * G
            placed.append((p, pins, sx, sy, left, right, top, bot))
            x += w
            row_h = max(row_h, h)
        y += row_h + 10
    page_h = y + 20

    sch = ["kicad_sch", ["version", "20250114"], ["generator", Q("eeschema")], ["generator_version", Q("9.0")],
           ["uuid", Q(ROOT)], ["paper", Q("User"), 841, max(594, round(page_h))],
           ["title_block", ["title", Q("MSE4 robot control board")], ["rev", Q("r1")],
            ["comment", 1, Q("Generated from design.py - edit that file, not this sheet")]]]
    libnode = ["lib_symbols"]
    need_flag = {}
    net_types = {}
    body = []
    for gname, tx, ty in texts:
        body.append(["text", Q(gname), ["exclude_from_sim", "no"], ["at", tx, ty, 0],
                     ["effects", ["font", ["size", 3, 3], ["bold", "yes"]], ["justify", "left", "bottom"]],
                     ["uuid", uid("text", gname)]])
    for p, pins, sx, sy, left, right, top, bot in placed:
        ref = p["ref"]
        node = ["symbol", ["lib_id", Q(p["sym"])], ["at", round(sx, 3), round(sy, 3), 0], ["unit", 1],
                ["exclude_from_sim", "no"], ["in_bom", "no" if p["ref"].startswith(("TP", "H")) else "yes"], ["on_board", "yes"],
                ["dnp", "yes" if p["dnp"] else "no"], ["uuid", uid("sym", ref)],
                prop("Reference", ref, sx + left + 3, sy - top + 2.5, justify=["left"]),
                prop("Value", p["value"], sx + left + 3, sy - top + 5, justify=["left"]),
                prop("Footprint", p["fp"], sx, sy, hide=True),
                prop("Datasheet", "", sx, sy, hide=True),
                prop("Description", p["desc"], sx, sy, hide=True),
                prop("MPN", p["mpn"], sx, sy, hide=True),
                prop("Manufacturer", p["mfr"], sx, sy, hide=True)]
        seen = {}
        for num, name, etype, px, py, ang, hidden in pins:
            node.append(["pin", Q(num), ["uuid", uid("pin", ref, num)]])
            net = p["pins"][num]
            X, Y = round(sx + px, 3), round(sy - py, 3)
            if (X, Y) in seen:
                assert seen[(X, Y)] == net, (ref, num, "stacked pins on different nets", seen[(X, Y)], net)
                continue
            seen[(X, Y)] = net
            if net is None:
                body.append(["no_connect", ["at", X, Y], ["uuid", uid("nc", ref, num)]])
            else:
                la, just = LABEL_DIR[ang]
                body.append(["label", Q(net), ["at", X, Y, la], font(justify=just), ["uuid", uid("lab", ref, num)]])
            if net is not None:
                net_types.setdefault(net, set()).add(etype)
        node.append(["instances", ["project", Q(NAME), ["path", Q("/" + ROOT), ["reference", Q(ref)], ["unit", 1]]]])
        body.append(node)

    # ---- PWR_FLAG on every net that has a power input but no power output
    flags = sorted(n for n, t in net_types.items() if "power_in" in t and "power_out" not in t)
    lib_syms["power:PWR_FLAG"] = flat_symbol("power:PWR_FLAG")
    fx = 20.0
    fy = round((page_h - 12) / G) * G
    for i, net in enumerate(flags):
        sx = round((fx + i * 30) / G) * G
        ref = f"#FLG{i + 1:02d}"
        body.append(["symbol", ["lib_id", Q("power:PWR_FLAG")], ["at", sx, fy, 0], ["unit", 1], ["exclude_from_sim", "no"],
                     ["in_bom", "yes"], ["on_board", "yes"], ["dnp", "no"], ["uuid", uid("sym", ref)],
                     prop("Reference", ref, sx, fy - 5, hide=True), prop("Value", "PWR_FLAG", sx, fy - 4),
                     prop("Footprint", "", sx, fy, hide=True), prop("Datasheet", "", sx, fy, hide=True),
                     prop("Description", "", sx, fy, hide=True),
                     ["pin", Q("1"), ["uuid", uid("pin", ref, 1)]],
                     ["instances", ["project", Q(NAME), ["path", Q("/" + ROOT), ["reference", Q(ref)], ["unit", 1]]]]])
        body.append(["label", Q(net), ["at", sx, fy, 270], font(justify=["right", "bottom"]), ["uuid", uid("lab", ref)]])

    for k in sorted(lib_syms):
        libnode.append(lib_syms[k])
    sch.append(libnode)
    sch.extend(body)
    sch.append(["sheet_instances", ["path", Q("/"), ["page", Q("1")]]])
    sch.append(["embedded_fonts", "no"])
    (HERE / f"{NAME}.kicad_sch").write_text(dumps(sch) + "\n", encoding="utf-8")
    pro = HERE / f"{NAME}.kicad_pro"
    if not pro.exists():
        pro.write_text(json.dumps({"meta": {"filename": f"{NAME}.kicad_pro", "version": 1}}, indent=2), encoding="utf-8")
    print(f"wrote {NAME}.kicad_sch: {len(design.PARTS)} parts, {len(net_types)} nets, power flags on {flags}")


if __name__ == "__main__":
    build()
