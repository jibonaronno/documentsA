"""Write mse.pretty: footprints KiCad does not ship.  All numbers come from the makers' drawings:

  Pololu_D36V50Fx   Pololu reg24d drill file (DXF, inches) + "D36V50Fx dimensions" PDF top view + labelled photo 0J10742
  Pololu_S13V25Fx   Pololu reg29b drill file (DXF, inches) + "S13V25Fx dimensions" PDF top view + labelled photo 0J12096
  TI_SON-8_5x6mm_CSD18510Q5B   TI SLPS632 section 7.2 (recommended PCB pattern) and 7.3 (stencil)

Module footprints are seen from the TOP of this board with the module's components facing up (module bottom on
its header pins).  Module drawing coordinates (origin = module bottom-left, y up) are converted to KiCad
(origin = module centre, y down).
    python gen_fp.py
"""
import pathlib

HERE = pathlib.Path(__file__).parent
OUT = HERE / "mse.pretty"


def f(v):
    return f"{v:.4f}".rstrip("0").rstrip(".")


class FP:
    def __init__(self, name, descr, smd=False):
        self.name, self.descr, self.smd = name, descr, smd
        self.items = []

    def line(self, layer, x1, y1, x2, y2, w=0.12):
        self.items.append(f'\t(fp_line (start {f(x1)} {f(y1)}) (end {f(x2)} {f(y2)}) (stroke (width {w}) (type solid)) (layer "{layer}"))')

    def rect(self, layer, x1, y1, x2, y2, w=0.12):
        self.items.append(f'\t(fp_rect (start {f(x1)} {f(y1)}) (end {f(x2)} {f(y2)}) (stroke (width {w}) (type solid)) (fill no) (layer "{layer}"))')

    def circle(self, layer, x, y, r, w=0.12):
        self.items.append(f'\t(fp_circle (center {f(x)} {f(y)}) (end {f(x + r)} {f(y)}) (stroke (width {w}) (type solid)) (fill no) (layer "{layer}"))')

    def text(self, kind, txt, x, y, layer, size=1.0, hide=False):
        h = " (hide yes)" if hide else ""
        if kind in ("Reference", "Value"):
            self.items.append(f'\t(property "{kind}" "{txt}" (at {f(x)} {f(y)} 0) (layer "{layer}"){h} '
                              f'(effects (font (size {size} {size}) (thickness {f(size * 0.15)}))))')
        else:
            self.items.append(f'\t(fp_text user "{txt}" (at {f(x)} {f(y)} 0) (layer "{layer}") '
                              f'(effects (font (size {size} {size}) (thickness {f(size * 0.15)}))))')

    def tht(self, num, x, y, drill, size, shape="circle"):
        self.items.append(f'\t(pad "{num}" thru_hole {shape} (at {f(x)} {f(y)}) (size {f(size)} {f(size)}) (drill {f(drill)}) '
                          f'(layers "*.Cu" "*.Mask"))')

    def npth(self, x, y, drill):
        self.items.append(f'\t(pad "" np_thru_hole circle (at {f(x)} {f(y)}) (size {f(drill)} {f(drill)}) (drill {f(drill)}) '
                          f'(layers "*.Cu" "*.Mask"))')

    def smdpad(self, num, x, y, w, h, paste=False):
        lay = '"F.Cu" "F.Mask" "F.Paste"' if paste else '"F.Cu" "F.Mask"'
        self.items.append(f'\t(pad "{num}" smd rect (at {f(x)} {f(y)}) (size {f(w)} {f(h)}) (layers {lay}))')

    def pastewin(self, x, y, w, h):
        self.items.append(f'\t(pad "" smd rect (at {f(x)} {f(y)}) (size {f(w)} {f(h)}) (layers "F.Paste"))')

    def write(self):
        attr = "smd" if self.smd else "through_hole"
        head = [f'(footprint "{self.name}"', '\t(version 20241229)', '\t(generator "mse_gen_fp")', '\t(layer "F.Cu")',
                f'\t(descr "{self.descr}")', f'\t(attr {attr})']
        OUT.mkdir(exist_ok=True)
        (OUT / f"{self.name}.kicad_mod").write_text("\n".join(head + self.items + [")"]) + "\n", encoding="utf-8")
        print("wrote", self.name)


def module(name, size, holes, mounts, descr, labels):
    """holes: (pad, x_in, y_in, module_hole_dia_mm) in module drawing inches (origin bottom-left, y up)."""
    s = size / 2
    fp = FP(name, descr)
    for num, xi, yi, mdia in holes:
        x, y = xi * 25.4 - s, -(yi * 25.4 - s)
        if mdia > 1.3:      # large 1.52 mm module holes (S13V25Fx terminal-block row)
            fp.tht(num, x, y, 1.3, 2.3)
        else:               # 0.1" header pin (0.64 mm square, 0.9 mm diagonal) -> 1.0 mm hole, 1.7 mm pad
            fp.tht(num, x, y, 1.0, 1.7, "rect" if num == "1" else "circle")
    for xi, yi in mounts:   # module mounting holes (M2 / #2) - optional nylon standoff
        fp.npth(xi * 25.4 - s, -(yi * 25.4 - s), 2.2)
    fp.rect("F.Fab", -s, -s, s, s, 0.1)
    fp.rect("F.SilkS", -s - 0.15, -s - 0.15, s + 0.15, s + 0.15, 0.12)
    fp.rect("F.CrtYd", -s - 0.5, -s - 0.5, s + 0.5, s + 0.5, 0.05)
    for txt, xi, yi in labels:
        fp.text("user", txt, xi * 25.4 - s, -(yi * 25.4 - s), "F.SilkS", 0.8)
    fp.text("Reference", "REF**", 0, -s + 3, "F.SilkS", 1.0)
    fp.text("Value", name, 0, 0, "F.Fab", 1.0)
    fp.write()


# ---- Pololu D36V50Fx: 25.4 x 25.4 mm.  12 holes on a 0.1" grid, columns x = 0.25 ... 0.75 in, rows y = 0.05 (outer)
# and 0.15 in (inner).  Column order from the labelled photo (rotated to the drawing's top view):
# x=0.25 VOUT, 0.35 GND, 0.45 GND, 0.55 VIN, 0.65 VRP, 0.75 EN (outer) / PG (inner).
D36 = []
for k, name in enumerate(["VOUT", "GND", "GND", "VIN", "VRP", "EN/PG"]):
    xi = 0.25 + 0.1 * k
    D36.append((str(2 * k + 1), xi, 0.05, 1.02))       # outer row: odd pad numbers
    D36.append((str(2 * k + 2), xi, 0.15, 1.02))       # inner row: even pad numbers
module("Pololu_D36V50Fx", 25.4, D36,
       mounts=[(0.085, 0.085), (0.915, 0.085), (0.915, 0.915)],        # drawing top view: bottom-left, bottom-right, top-right
       descr="Pololu D36V50Fx (#4090-4095) step-down regulator on 0.1in header pins, top view. reg24d drill file; pads: "
             "1/2 VOUT, 3-6 GND, 7/8 VIN, 9/10 VRP, 11 EN, 12 PG",
       labels=[("VO", 0.25, 0.25), ("G", 0.35, 0.25), ("G", 0.45, 0.25), ("VI", 0.55, 0.25), ("RP", 0.65, 0.25),
               ("PG", 0.75, 0.25)])

# ---- Pololu S13V25Fx: 22.86 x 22.86 mm.  5 small holes (0.040 in) at y = 0.05 in, x = 0.25 ... 0.65 in:
# EN, VIN, GND, GND, VOUT.  4 large holes (0.060 in) at y = 0.165 in, x = 0.2433, 0.3811, 0.5189, 0.6567 in: VIN, GND, GND, VOUT.
S13 = [("1", 0.25, 0.05, 1.02), ("2", 0.35, 0.05, 1.02), ("3", 0.45, 0.05, 1.02), ("4", 0.55, 0.05, 1.02), ("5", 0.65, 0.05, 1.02),
       ("6", 0.2433, 0.165, 1.52), ("7", 0.3811, 0.165, 1.52), ("8", 0.5189, 0.165, 1.52), ("9", 0.6567, 0.165, 1.52)]
module("Pololu_S13V25Fx", 22.86, S13, mounts=[(0.085, 0.085), (0.815, 0.085)],
       descr="Pololu S13V25Fx (#4980-4985) step-up/step-down regulator on its 5-pin 0.1in header, top view. reg29b drill file; "
             "pads 1 EN, 2 VIN, 3 GND, 4 GND, 5 VOUT (header row); 6 VIN, 7 GND, 8 GND, 9 VOUT (3.5 mm row)",
       labels=[("EN", 0.25, -0.03), ("VI", 0.35, -0.03), ("G", 0.45, -0.03), ("G", 0.55, -0.03), ("VO", 0.65, -0.03)])

# ---- TI CSD18510Q5B, SON 5 x 6 mm (TI SLPS632 7.2 / 7.3).  Drawing rotated so pins 1-4 are on the right (1 at the
# bottom) and 5-8 + drain pad on the left (5 at the top), exactly as TI's recommended-pattern figure.
fp = FP("TI_SON-8_5x6mm_CSD18510Q5B",
        "TI CSD18510Q5B SON 5x6 mm, land pattern per SLPS632 section 7.2, paste per 7.3. 1-3 S, 4 G, 5-8 + pad 9 D", smd=True)
ys = [1.905, 0.635, -0.635, -1.905]                     # pins 1..4 bottom -> top (KiCad y down)
for i, y in enumerate(ys):
    fp.smdpad(str(i + 1), 2.770, y, 1.372, 0.710)        # x 2.084 .. 3.456
    fp.pastewin(2.740, y, 1.072, 0.562)
fp.smdpad("9", -0.941, 0, 3.850, 4.520)                  # main drain body x -2.866 .. 0.984
for i, y in enumerate(reversed(ys)):                    # pins 5..8 top -> bottom: drain tabs x -3.456 .. -2.866
    fp.smdpad(str(5 + i), -3.136, y, 0.640, 0.710)       # 0.05 mm overlap into the body for solid copper
    fp.pastewin(-2.900, y, 0.766, 0.508)
for x in (-1.610, 0.035):                                # 2 x 4 windows 1.294 x 0.746 on the drain body
    for y in (-1.570, -0.530, 0.510, 1.550):
        fp.pastewin(x, y, 1.294, 0.746)
fp.rect("F.Fab", -3.0, -2.5, 3.0, 2.5, 0.1)
fp.line("F.SilkS", -3.6, -2.7, 3.6, -2.7)
fp.line("F.SilkS", -3.6, 2.7, 3.0, 2.7)
fp.circle("F.SilkS", 3.95, 2.45, 0.15, 0.3)             # pin 1 dot
fp.rect("F.CrtYd", -3.75, -2.85, 4.25, 2.85, 0.05)
fp.text("Reference", "REF**", 0, -3.6, "F.SilkS", 1.0)
fp.text("Value", "CSD18510Q5B", 0, 3.6, "F.Fab", 1.0)
fp.write()

# ---- Diodes DMT6007LFG, PowerDI3333-8 (Diodes DS37335 p7 "Suggested Pad Layout"): C 0.65, X 0.42, Y 0.70, X1 0.42,
# X2 0.23, X3 2.37, Y1 1.85, Y2 2.25, Y3 3.70.  Pins 1-4 (S S S G) along the bottom, 1 at the left; drain pad with
# tabs 5-8 along the top (8 at the left).  Origin = centre of the Y3 span.
fp = FP("Diodes_PowerDI3333-8_DMT6007LFG",
        "Diodes PowerDI3333-8 per DMT6007LFG datasheet DS37335 suggested pad layout; 1-3 S, 4 G, 5-8 + pad 9 D", smd=True)
xs = [-0.975, -0.325, 0.325, 0.975]
for i, x in enumerate(xs):
    fp.smdpad(str(i + 1), x, 1.50, 0.42, 0.70, paste=True)          # y 1.15 .. 1.85
fp.smdpad("9", 0, -0.525, 2.37, 1.85)                                 # body y -1.45 .. 0.40
for i, x in enumerate(reversed(xs)):                                 # tabs 5..8 right -> left, y -1.85 .. -1.45
    fp.smdpad(str(5 + i), x, -1.625, 0.42, 0.45, paste=True)         # 0.05 mm overlap into the body
for x in (-0.58, 0.58):
    fp.pastewin(x, -0.525, 0.95, 1.45)                               # ~63 % paste on the drain body
fp.rect("F.Fab", -1.65, -1.65, 1.65, 1.65, 0.1)
fp.line("F.SilkS", -1.8, -2.1, 1.8, -2.1)
fp.circle("F.SilkS", -1.75, 2.15, 0.15, 0.3)                          # pin 1 dot (bottom-left)
fp.rect("F.CrtYd", -1.95, -2.25, 1.95, 2.35, 0.05)
fp.text("Reference", "REF**", 0, -2.9, "F.SilkS", 1.0)
fp.text("Value", "DMT6007LFG", 0, 3.0, "F.Fab", 1.0)
fp.write()

# ---- Bourns MF-LSMF (2920) PPTC, datasheet page 5 "Recommended Pad Layout": pads 2.0 x 5.3 mm, 4.6 mm gap.
fp = FP("Bourns_MF-LSMF_2920", "Bourns MF-LSMF series 2920 PPTC, recommended pad layout 2.0 x 5.3 mm pads, 4.6 mm gap", smd=True)
fp.smdpad("1", -3.3, 0, 2.0, 5.3, paste=True)
fp.smdpad("2", 3.3, 0, 2.0, 5.3, paste=True)
fp.rect("F.Fab", -3.7, -2.55, 3.7, 2.55, 0.1)
fp.line("F.SilkS", -2.1, -2.85, 2.1, -2.85)
fp.line("F.SilkS", -2.1, 2.85, 2.1, 2.85)
fp.rect("F.CrtYd", -4.55, -2.9, 4.55, 2.9, 0.05)
fp.text("Reference", "REF**", 0, -3.7, "F.SilkS", 1.0)
fp.text("Value", "MF-LSMF", 0, 0, "F.Fab", 0.8)
fp.write()

# ---- TI PWP0016J PowerPAD HTSSOP-16 (DRV8874 SLVSF66 p40 example board layout): signal pads 1.5 x 0.45 on a 5.8 mm
# centre span, pitch 0.65; thermal metal 3.4 x 5.0 with a solder-mask-defined opening 2.46 x 3.55; 12 vias on a 1.2 mm
# grid (x -1.2/0/1.2, y -1.8/-0.6/0.6/1.8), tented on the bottom.  Pin 17 = thermal pad.
fp = FP("TI_PWP0016J_HTSSOP-16_ThermalVias", "TI PWP0016J PowerPAD TSSOP-16 per DRV8874 datasheet example board layout, 12 thermal vias", smd=True)
for i in range(8):
    y = -2.275 + 0.65 * i
    fp.smdpad(str(i + 1), -2.9, y, 1.5, 0.45, paste=True)
    fp.smdpad(str(16 - i), 2.9, y, 1.5, 0.45, paste=True)
fp.items.append('\t(pad "17" smd rect (at 0 0) (size 3.4 5) (layers "F.Cu"))')
fp.items.append('\t(pad "" smd rect (at 0 0) (size 2.46 3.55) (layers "F.Mask"))')
for x in (-1.2, 0, 1.2):
    for y in (-1.8, -0.6, 0.6, 1.8):
        fp.items.append(f'\t(pad "17" thru_hole circle (at {x} {y}) (size 0.6 0.6) (drill 0.3) (layers "*.Cu"))')
for x in (-0.6, 0.6):
    for y in (-1.2, 0, 1.2):
        fp.pastewin(x, y, 0.9, 0.9)
fp.rect("F.Fab", -2.2, -2.5, 2.2, 2.5, 0.1)
fp.line("F.SilkS", -2.3, -2.65, 2.3, -2.65)
fp.line("F.SilkS", -2.3, 2.65, 2.3, 2.65)
fp.circle("F.SilkS", -3.9, -2.9, 0.15, 0.3)
fp.rect("F.CrtYd", -3.9, -2.9, 3.9, 2.9, 0.05)
fp.text("Reference", "REF**", 0, -3.6, "F.SilkS", 1.0)
fp.text("Value", "DRV8874", 0, 0, "F.Fab", 0.8)
fp.write()
