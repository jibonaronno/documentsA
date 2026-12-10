"""Build mse_control.kicad_pcb (placement + power copper, no autorouted tracks) from design.py + placement.py.

    <KiCad>/bin/python.exe gen_pcb.py            writes the board, prints courtyard overlaps

MSE4 control board r1: 120 x 90 mm, 4 layers (F.Cu / B.Cu signals + power pours, In1.Cu GND plane, In2.Cu VSYS plane).
"""
import json, os, pathlib, sys, uuid
import pcbnew
import design
import placement as PL

HERE = pathlib.Path(__file__).parent
NAME = "mse_control"
KICAD = pathlib.Path(sys.executable).parent.parent
FP_DIR = KICAD / "share" / "kicad" / "footprints"
NS = uuid.UUID("6d2e2b11-0000-4000-8000-000000000001")
MM = pcbnew.FromMM

NETCLASSES = {
    # power nets that also touch fine-pitch pins: routed at 0.45 mm (fits between 0.65 mm-pitch pins); the heavy
    # current paths are hand-drawn in placement.py and the router's tracks are widened afterwards where there is room
    "Pwr": dict(track=0.45, clearance=0.15, via=(0.8, 0.4),
                nets=["VBAT_RAW", "VBAT_F", "SW_SRC", "SW_SNS", "BATT_N", "VSYS", "+5V", "+12V", "DOCK_F", "ENC_5V",
                      "M1_OUT1", "M1_OUT2", "M2_OUT1", "M2_OUT2", "M3_OUT1", "M3_OUT2", "M4_OUT1", "M4_OUT2",
                      "+3V3", "+3V3_AO", "+3V3_SEN", "SEN_5V", "VSYS_PICO", "PICO_3V3", "AO_VIN", "AO_R", "USBC_VBUS", "PICO_VBUS"]),
    # nets whose pads are all large: routed wide
    "Big": dict(track=1.5, clearance=0.25, via=(0.8, 0.4),
                nets=["JETSON_P", "USBHUB_P", "DOCK_RAW", "LIDAR_P", "GLOW_P", "GLOW_N", "IR_P", "IR_N",
                      "FAN_P", "FAN_N", "FAN_SEL", "RING_P", "RING_N"]),
}


def V(x, y):
    return pcbnew.VECTOR2I(MM(x), MM(y))


LAYER = {"F.Cu": pcbnew.F_Cu, "B.Cu": pcbnew.B_Cu, "In1.Cu": pcbnew.In1_Cu, "In2.Cu": pcbnew.In2_Cu,
         "F.SilkS": pcbnew.F_SilkS, "B.SilkS": pcbnew.B_SilkS, "F.Fab": pcbnew.F_Fab, "B.Fab": pcbnew.B_Fab,
         "Dwgs.User": pcbnew.Dwgs_User, "Cmts.User": pcbnew.Cmts_User, "F.CrtYd": pcbnew.F_CrtYd}


def lib_dir(lib):
    local = HERE / f"{lib}.pretty"                 # project library (mse.pretty) wins
    return local if local.is_dir() else FP_DIR / f"{lib}.pretty"


def write_project():
    classes = [dict(name="Default", clearance=0.15, track_width=0.2, via_diameter=0.6, via_drill=0.3,
                    microvia_diameter=0.3, microvia_drill=0.1, diff_pair_width=0.2, diff_pair_gap=0.25,
                    diff_pair_via_gap=0.25, bus_width=12, wire_width=6, line_style=0, priority=2147483647,
                    pcb_color="rgba(0, 0, 0, 0.000)", schematic_color="rgba(0, 0, 0, 0.000)")]
    patterns = []
    for i, (name, c) in enumerate(NETCLASSES.items()):
        classes.append(dict(name=name, clearance=c["clearance"], track_width=c["track"], via_diameter=c["via"][0],
                            via_drill=c["via"][1], microvia_diameter=0.3, microvia_drill=0.1, diff_pair_width=0.2,
                            diff_pair_gap=0.25, diff_pair_via_gap=0.25, bus_width=12, wire_width=6, line_style=0,
                            priority=i, pcb_color="rgba(0, 0, 0, 0.000)", schematic_color="rgba(0, 0, 0, 0.000)"))
        for n in c["nets"]:
            patterns.append(dict(netclass=name, pattern="/" + n))
    rules = dict(allow_blind_buried_vias=False, allow_microvias=False, max_error=0.005, min_clearance=0.15,
                 min_connection=0.0, min_copper_edge_clearance=0.3, min_hole_clearance=0.15, min_hole_to_hole=0.25,
                 min_microvia_diameter=0.2, min_microvia_drill=0.1, min_resolved_spokes=1, min_silk_clearance=0.0,
                 min_text_height=0.7, min_text_thickness=0.1, min_through_hole_diameter=0.3, min_track_width=0.15,
                 min_via_annular_width=0.13, min_via_diameter=0.5, solder_mask_to_copper_clearance=0.0,
                 use_height_for_length_calcs=True)
    pro = {"meta": {"filename": f"{NAME}.kicad_pro", "version": 3},
           "board": {"design_settings": {"rules": rules, "track_widths": [0.0, 0.2, 0.3, 0.5, 1.2],
                                         "via_dimensions": [{"diameter": 0.0, "drill": 0.0}, {"diameter": 0.6, "drill": 0.3},
                                                            {"diameter": 0.8, "drill": 0.4}]}},
           "net_settings": {"classes": classes, "meta": {"version": 4}, "net_colors": None,
                            "netclass_assignments": None, "netclass_patterns": patterns}}
    (HERE / f"{NAME}.kicad_pro").write_text(json.dumps(pro, indent=2), encoding="utf-8")


def pad_xy(board, spec):
    """'REF.PAD' or 'REF.PAD#i' -> pad centre in mm; (x, y) tuples pass through."""
    if not isinstance(spec, str):
        return spec
    ref, pad = spec.split(".", 1)
    at_y = None
    if "@" in pad:                       # "REF.PAD@y": the pad's x at board y (straight drop from a pad)
        pad, at_y = pad.split("@")
        at_y = float(at_y)
    idx = 0
    if "#" in pad:
        pad, i = pad.split("#")
        idx = int(i)
    fp = board.FindFootprintByReference(ref)
    pads = [p for p in fp.Pads() if p.GetNumber() == pad]
    pos = pads[idx].GetPosition()
    if at_y is not None:
        return (pcbnew.ToMM(pos.x), at_y)
    return (pcbnew.ToMM(pos.x), pcbnew.ToMM(pos.y))


def build():
    write_project()
    path = str(HERE / f"{NAME}.kicad_pcb")
    if os.path.exists(path):
        os.remove(path)
    board = pcbnew.NewBoard(path)
    board.SetCopperLayerCount(4)
    board.SetLayerType(pcbnew.In1_Cu, pcbnew.LT_POWER)       # planes: the autorouter keeps signals off them
    board.SetLayerType(pcbnew.In2_Cu, pcbnew.LT_POWER)
    ds = board.GetDesignSettings()
    ds.SetBoardThickness(MM(1.6))
    ds.m_MinClearance = MM(0.15)
    ds.m_TrackMinWidth = MM(0.15)
    ds.m_ViasMinSize = MM(0.5)
    ds.m_MinThroughDrill = MM(0.3)
    ds.m_HoleClearance = MM(0.15)
    ds.m_HoleToHoleMin = MM(0.25)
    ds.m_CopperEdgeClearance = MM(0.3)
    ds.m_TentViasFront = True
    ds.m_TentViasBack = True

    # ---- outline
    for kind, *pts in PL.OUTLINE:
        s = pcbnew.PCB_SHAPE(board)
        if kind == "line":
            s.SetShape(pcbnew.SHAPE_T_SEGMENT)
            s.SetStart(V(*pts[0])); s.SetEnd(V(*pts[1]))
        else:
            s.SetShape(pcbnew.SHAPE_T_ARC)
            s.SetArcGeometry(V(*pts[0]), V(*pts[1]), V(*pts[2]))
        s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.1))
        board.Add(s)

    nets = {}
    for name in sorted(design.nets()):
        n = pcbnew.NETINFO_ITEM(board, "/" + name)      # schematic local labels are named "/NET"
        board.Add(n)
        nets[name] = n

    # pins left open in the schematic: KiCad names their nets "unconnected-(...)"; copy those names so the
    # schematic-parity check is clean
    from kisexp import loads, child, children
    nc_names = {}
    netfile = HERE / f"{NAME}.net"
    if netfile.exists():
        nl = loads(netfile.read_text(encoding="utf-8"))
        for nn in children(child(nl, "nets"), "net"):
            nm = child(nn, "name")[1]
            if nm.startswith("unconnected-"):
                for node in children(nn, "node"):
                    nc_names[(child(node, "ref")[1], child(node, "pin")[1])] = nm
    park_x, park_y = PL.W + 40.0, 4.0
    unplaced = []
    for p in design.PARTS:
        lib, fpname = p["fp"].split(":")
        fp = pcbnew.FootprintLoad(str(lib_dir(lib)), fpname)
        if fp is None:
            raise SystemExit(f"footprint not found: {p['fp']}")
        fp.SetFPID(pcbnew.LIB_ID(lib, fpname))
        fp.SetReference(p["ref"])
        for fname, fval in (("MPN", p["mpn"]), ("Manufacturer", p["mfr"])):
            fp.SetField(fname, fval)
            fld = fp.GetField(fname)
            fld.SetVisible(False)
            fld.SetLayer(pcbnew.F_Fab)
        fp.GetField("Description").SetText(p["desc"])
        fp.SetValue(p["value"])
        fp.SetPath(pcbnew.KIID_PATH("/" + str(uuid.uuid5(NS, "sym/" + p["ref"]))))
        fp.Value().SetVisible(False)
        fp.Reference().SetTextSize(pcbnew.VECTOR2I(MM(0.7), MM(0.7)))
        fp.Reference().SetTextThickness(MM(0.1))
        fp.Reference().SetVisible(False)          # references live on the Fab layer / assembly drawing
        if p["dnp"]:
            fp.SetDNP(True)
            fp.SetExcludedFromPosFiles(True)
        if p["ref"].startswith("H"):
            fp.SetExcludedFromBOM(True); fp.SetExcludedFromPosFiles(True)
        spec = PL.PLACE.get(p["ref"])
        if spec is None:
            spec = dict(rot=0, side="F", at=(park_x, park_y))
            park_y += 6.0
            if park_y > PL.H:
                park_x += 10.0; park_y = 4.0
            unplaced.append(p["ref"])
        board.Add(fp)
        x, y = spec.get("at", (0.0, 0.0))
        fp.SetPosition(V(x, y))
        if spec.get("side", "F") == "B":
            fp.Flip(V(x, y), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        fp.SetOrientationDegrees(spec.get("rot", 0))
        if "box" in spec:
            cy_layer = pcbnew.F_CrtYd if spec.get("side", "F") == "F" else pcbnew.B_CrtYd
            poly = fp.GetCourtyard(cy_layer)
            bb = poly.BBox() if poly.OutlineCount() else fp.GetBoundingBox(False, False)
            l, t = pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop())
            rr, bo = pcbnew.ToMM(bb.GetRight()), pcbnew.ToMM(bb.GetBottom())
            k = spec["box"]
            dx = (k["l"] - l) if "l" in k else (k["r"] - rr) if "r" in k else (k["cx"] - (l + rr) / 2) if "cx" in k else 0.0
            dy = (k["t"] - t) if "t" in k else (k["b"] - bo) if "b" in k else (k["cy"] - (t + bo) / 2) if "cy" in k else 0.0
            fp.Move(V(dx, dy))
        named = {}
        for pad in fp.Pads():
            num = pad.GetNumber()
            net = p["pins"].get(num)
            if num and net:
                pad.SetNet(nets[net])
                named.setdefault(num, []).append(pad)
            elif num and (p["ref"], num) in nc_names:
                nm = nc_names[(p["ref"], num)]
                if nm not in nets:
                    ni = pcbnew.NETINFO_ITEM(board, nm)
                    board.Add(ni)
                    nets[nm] = ni
                pad.SetNet(nets[nm])
        # un-numbered copper pads that sit on a numbered pad (thermal sub-pads) take that pad's net
        for pad in fp.Pads():
            if pad.GetNumber() == "" and pad.IsOnCopperLayer():
                for lst in named.values():
                    for q in lst:
                        if q.GetBoundingBox().Intersects(pad.GetBoundingBox()):
                            pad.SetNet(q.GetNet())

    # ---- hand-drawn heavy copper and plane vias (end points may be "REF.PAD")
    layer_id = {"F.Cu": pcbnew.F_Cu, "B.Cu": pcbnew.B_Cu}
    for net, layer, w, pts in PL.TRACKS:
        pts = [pad_xy(board, q) for q in pts]
        for a, b2 in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(V(*a)); t.SetEnd(V(*b2)); t.SetWidth(MM(w)); t.SetLayer(layer_id[layer]); t.SetNet(nets[net])
            t.SetLocked(True)                    # exported as 'protect': the autorouter keeps it
            board.Add(t)
    for via in PL.VIAS:
        if isinstance(via[1], str):
            via = (via[0],) + pad_xy(board, via[1]) + tuple(via[2:])
        net, x, y = via[:3]
        dia, drill = via[3:5] if len(via) > 3 else (0.8, 0.4)
        v = pcbnew.PCB_VIA(board)
        v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetPosition(V(x, y))
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        try:
            v.SetWidth(pcbnew.F_Cu, MM(dia))
        except TypeError:
            v.SetWidth(MM(dia))
        v.SetDrill(MM(drill))
        v.SetNet(nets[net])
        v.SetLocked(True)
        board.Add(v)

    def zone(net, layer, pts, prio=0, name=""):
        z = pcbnew.ZONE(board)
        z.SetLayer(layer)
        z.SetNet(nets[net])
        o = z.Outline()
        o.NewOutline()
        for x, y in pts:
            o.Append(MM(x), MM(y))
        z.SetAssignedPriority(prio)
        z.SetMinThickness(MM(0.2))
        z.SetLocalClearance(MM(0.2))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
        z.SetZoneName(name)
        board.Add(z)
        return z

    # ---- rule areas (keep-outs): lid gasket band, lid screw ears
    for ra in PL.RULE_AREAS:
        z = pcbnew.ZONE(board)
        z.SetIsRuleArea(True)
        ls = pcbnew.LSET()
        for ln in ra["layers"]:
            ls.AddLayer(LAYER[ln])
        z.SetLayerSet(ls)
        z.SetDoNotAllowFootprints(ra.get("no_fp", True))
        z.SetDoNotAllowVias(ra.get("no_vias", False))
        z.SetDoNotAllowTracks(ra.get("no_tracks", False))
        z.SetDoNotAllowPads(ra.get("no_pads", True))
        z.SetDoNotAllowZoneFills(ra.get("no_pour", False))
        o = z.Outline()
        for poly in ra["polys"]:
            o.NewOutline()
            for x, y in poly:
                o.Append(MM(x), MM(y))
        z.SetZoneName(ra["name"])
        board.Add(z)

    for text, x, y, rot, size, *lay in PL.LABELS:
        t = pcbnew.PCB_TEXT(board)
        t.SetText(text)
        t.SetLayer(LAYER[lay[0]] if lay else pcbnew.F_SilkS)
        t.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size)))
        t.SetTextThickness(MM(0.15 if size >= 0.8 else 0.12))
        t.SetTextAngleDegrees(rot)
        if lay and lay[0].startswith("B."):
            t.SetMirrored(True)
        t.SetPosition(V(x, y))
        board.Add(t)
    for layer, w, pts in PL.DRAWINGS:
        for a, b2 in zip(pts, pts[1:]):
            s = pcbnew.PCB_SHAPE(board)
            s.SetShape(pcbnew.SHAPE_T_SEGMENT)
            s.SetStart(V(*a)); s.SetEnd(V(*b2)); s.SetLayer(LAYER[layer]); s.SetWidth(MM(w))
            board.Add(s)
    full = PL.ZONE_BOX
    zone("GND", pcbnew.In1_Cu, full, name="GND plane")
    zone("VSYS", pcbnew.In2_Cu, full, name="VSYS plane")
    for net, layer, pts, prio in PL.POWER_ZONES:
        zone(net, LAYER[layer], pts, prio, name=f"{net} pour")
    if "--pour" in sys.argv:
        zone("GND", pcbnew.F_Cu, full, name="GND top")
        zone("GND", pcbnew.B_Cu, full, name="GND bottom")
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(path, board)
    print(f"wrote {NAME}.kicad_pcb  {PL.W} x {PL.H} mm, {len(design.PARTS)} footprints, unplaced: {unplaced}")
    return board


def courtyard_overlaps(board):
    """Report footprints whose courtyards overlap (same side), using the real courtyard polygons."""
    items = []
    for fp in board.GetFootprints():
        for layer, side in ((pcbnew.F_CrtYd, "F"), (pcbnew.B_CrtYd, "B")):
            poly = fp.GetCourtyard(layer)
            if poly.OutlineCount():
                items.append((fp.GetReference(), side, poly))
    out = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a, b = items[i], items[j]
            if a[1] != b[1] or a[0] == b[0]:
                continue
            inter = a[2].CloneDropTriangulation()
            inter.BooleanIntersection(b[2])
            if inter.OutlineCount() and inter.Area() > MM(0.02) * MM(0.02) * 4:
                bb = inter.BBox()
                out.append((a[0], b[0], a[1], round(pcbnew.ToMM(bb.GetWidth()), 2), round(pcbnew.ToMM(bb.GetHeight()), 2)))
    return out


if __name__ == "__main__":
    b = build()
    sys.stdout.flush()
    b.BuildConnectivity()
    try:
        b.GetDesignSettings()
        ov = courtyard_overlaps(b)
    except Exception as e:                       # courtyard API differs between versions: fall back silently
        ov = [("courtyard check failed", str(e))]
    print("courtyard overlaps:", len(ov))
    for o in ov:
        print("   ", o)
    sys.stdout.flush()
    os._exit(0)
