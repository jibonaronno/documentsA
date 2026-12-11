"""Board outline and part positions for the MSE4 control board r1.

KiCad board mm: x right, y down.  Board 120 x 90 mm, corner radius 3, 4 x M3 holes 4.5 mm in from each corner.
Orientation convention (to confirm with the case CAD): y = 0 edge = robot FRONT, x = 0 edge = LEFT (driver side).
  left edge : M1 (front-left) motor, dock input, M2 (rear-left) motor; encoder plugs just inboard of the motor terminals
  right edge: M4 (front-right) motor, fan, power button, M3 (rear-right) motor
  front edge: Jetson power, USB hub power, LiDAR power, SEN66, glow rings, IR board (+ their fuses between them)
  rear edge : battery XT60 (20 A fuse beside it), Pico micro-USB (fallback), USB-C to the Jetson
PLACE[ref] = dict(rot=deg, side="F"/"B", at=(x, y))            origin of the footprint
           | dict(rot=deg, box=dict(l=, r=, t=, b=, cx=, cy=))   edges / centre of the rotated COURTYARD
Rotation is counter-clockwise seen from the top.  WAGO 2601-11xx: the wire entry is the footprint's +y face (5.35 mm from
the pin row; the lever overhangs that face - WAGO datasheet side elevation, 14.5 body / 16.58 with lever, pins 4.15 mm from the
BACK face), so rot 180 faces the front edge, 270 the left edge, 0 the rear edge, 90 the right edge.
"""
import math

W, H = 120.0, 90.0
R_CORNER = 3.0
ZONE_BOX = [(0.3, 0.3), (W - 0.3, 0.3), (W - 0.3, H - 0.3), (0.3, H - 0.3)]


def _arc(cx, cy, r, a0, a1):
    am = (a0 + a1) / 2
    p = lambda a: (round(cx + r * math.cos(math.radians(a)), 4), round(cy + r * math.sin(math.radians(a)), 4))
    return ("arc", p(a0), p(am), p(a1))


r = R_CORNER
OUTLINE = [("line", (r, 0), (W - r, 0)), _arc(W - r, r, r, 270, 360), ("line", (W, r), (W, H - r)), _arc(W - r, H - r, r, 0, 90),
           ("line", (W - r, H), (r, H)), _arc(r, H - r, r, 90, 180), ("line", (0, H - r), (0, r)), _arc(r, r, r, 180, 270)]

PLACE = {}


def at(ref, x, y, rot=0, side="F"):
    PLACE[ref] = dict(rot=rot, side=side, at=(round(x, 3), round(y, 3)))


def box(ref, rot=0, side="F", **kw):
    PLACE[ref] = dict(rot=rot, side=side, box=kw)


def row(refs, x0, y0, dx, dy=0.0, rot=0, side="F"):
    for i, ref in enumerate(refs):
        at(ref, x0 + i * dx, y0 + i * dy, rot, side)


# ------------------------------------------------------------------ mechanical
for ref, x, y in (("H1", 4.5, 4.5), ("H2", W - 4.5, 4.5), ("H3", 4.5, H - 4.5), ("H4", W - 4.5, H - 4.5)):
    at(ref, x, y)

E = -0.2          # courtyard 0.2 mm past the edge = terminal body 0.3 mm inside the board edge
# ------------------------------------------------------------------ front band (y 0 .. 15): terminals with their fuses between them
x = 9.2
for ref, rot, w in (("J4", 0, 9.6), ("F5", 90, 5.6), ("J5", 0, 9.6), ("F3", 90, 5.6), ("J8", 0, 9.6), ("F4", 90, 5.8),
                    ("J6", 180, 12.0), ("F7", 90, 5.8), ("J18", 0, 9.6), ("F8", 90, 5.8), ("J19", 0, 9.6)):
    if ref.startswith("J") and ref != "J6":
        box(ref, 180, t=E, l=x)
    elif ref == "J6":
        box(ref, rot, t=0.3, l=x)       # JST GH side entry: opening = footprint +y face -> rot 180 faces the front edge
    else:
        box(ref, rot, t=0.6, l=x)
    x += w + 0.6
J6X = 9.2 + 3 * 9.6 + 2 * 5.6 + 5.8 + 6 * 0.6          # left edge of J6
at("U8", J6X + 6.0, 11.6, 0)                    # SEN66 LDO behind J6
at("C31", J6X + 2.2, 11.6, 90)
at("C32", J6X + 9.8, 11.6, 90)
at("R31", J6X + 2.2, 14.6, 0) if False else at("R31", J6X + 12.0, 11.6, 90)
at("TP17", J6X + 6.0, 14.6, 0, "B")

# ------------------------------------------------------------------ left edge
box("J10", 270, l=E, cy=23.0)                  # M1 front-left
box("J14", 90, l=15.5, cy=23.0)               # encoder 1
box("J2", 270, l=E, cy=46.0)                   # dock
box("J11", 270, l=E, cy=68.0)                  # M2 rear-left
box("J15", 90, l=15.5, cy=60.0)               # encoder 2
# ------------------------------------------------------------------ right edge
box("J13", 90, r=W - E, cy=23.0)             # M4 front-right
box("J17", 270, r=W - 15.5, cy=23.0)          # encoder 4
box("J20", 90, r=W - E, cy=36.0)             # fan
box("J3", 90, r=W - E, cy=52.5)              # power button, 5-way
box("J12", 90, r=W - E, cy=70.0)             # M3 rear-right
box("J16", 270, r=W - 15.5, cy=70.0)          # encoder 3
# ------------------------------------------------------------------ rear edge
box("J1", 180, b=H + 0.6, cx=25.0)            # XT60, mating face toward the rear edge (pin 2 + on the left)
box("F1", 270, l=8.6, b=89.6)                 # 20 A mini-blade holder in the rear-left corner (input clip at the top, next to J1 +)
box("U9", 180, b=H + 0.4, cx=76.0)            # Pico, micro-USB toward the rear edge
box("J7", 0, b=H + 0.3, cx=96.0)              # USB-C to the Jetson

# ------------------------------------------------------------------ power modules (hand-soldered on headers, pins toward the front)
box("U6", 180, l=37.5, t=15.6)                # D36V50F5 5 V
box("U7", 180, l=38.8, t=42.6)                # S13V25F12 12 V
at("C21", 65.4, 17.4, 90)                     # 5 V ceramics near the D36 output pins
at("C22", 65.4, 21.0, 90)
at("R19", 65.4, 24.4, 90)                     # PG pull-up
at("C24", 36.2, 50.6, 90)                     # 12 V ceramic near the S13 output pins
at("TP8", 65.4, 28.2)                         # +5V
at("TP9", 36.6, 54.6)                         # +12V

# ------------------------------------------------------------------ battery input + main switch (rear-left)
box("R1", 0, cx=23.0, cy=69.0)                # 1 mOhm low-side shunt: battery end (pad 4) faces the XT60 minus pin, sense pad 3 on the far side
at("U11", 23.0, 64.4, 0, "B")                 # INA226 on the bottom, under the shunt
row(["R28", "R29", "C29"], 21.0, 61.0, 1.6, 0, 90, "B")
row(["C30", "R30"], 26.6, 61.0, 1.6, 0, 90, "B")
box("Q1", 0, l=43.0, cy=72.8)                 # input MOSFET (drain = VBAT_F, on its left)
box("Q2", 180, l=51.4, cy=72.8)               # output MOSFET (drain = SW_SNS, on its right)
box("R2", 90, l=59.8, cy=72.8)                # 2 mOhm Kelvin sense -> VSYS
at("U1", 49.0, 78.8, 0)                       # LTC4368
row(["R3", "R4", "R5", "C3"], 46.2, 82.6, 1.6, 0, 90)
row(["R6", "C4", "R7"], 54.6, 77.6, 0, 1.5, 0)
box("D1", 90, cx=39.9, cy=80.2)               # SMBJ20CA on VBAT_F (beside the battery copper)
at("C1", 43.8, 79.6, 90)
at("C2", 43.8, 84.0, 90)
at("C7", 58.2, 79.6, 90)
at("C8", 61.8, 79.6, 90)
box("D2", 0, cx=60.0, cy=84.6)                # SMBJ18A on VSYS
at("C9", 55.0, 84.4, 90)
at("TP1", 35.6, 79.0)                         # VBAT_F (on the battery copper)
at("TP2", 17.2, 66.2, 0, "B")                 # GND (bottom)
at("TP3", 50.4, 88.2)                         # VSYS
at("TP4", 53.4, 88.2)                         # LTC /SHDN
at("JP1", 83.88, 34.72, 90)                    # FORCE-ON header (top-left of the Pico)
at("TP5", 47.4, 88.2)                         # +3V3_AO

# ------------------------------------------------------------------ always-on supply + latch: BOTTOM side, under the Pico
row(["R11", "R12", "C14", "R14", "C15", "R15", "R16", "R13"], 67.0, 52.0, 1.6, 0, 90, "B")
row(["C12", "C13", "R9", "R10", "R8"], 67.0, 56.4, 1.8, 0, 90, "B")
at("C10", 76.4, 56.4, 90, "B")
at("C11", 78.6, 56.4, 90, "B")
at("U4", 69.0, 61.0, 0, "B")
at("U3", 75.0, 61.0, 0, "B")
at("D3", 82.0, 61.0, 0, "B")
at("U2", 82.0, 56.0, 0, "B")
at("D4", 82.0, 52.0, 0, "B")
at("Q3", 86.0, 52.0, 0, "B")

# ------------------------------------------------------------------ dock input (left, behind J2)
box("F2", 90, l=15.5, cy=46.0)                # 8 A fuse
box("D5", 0, l=21.6, t=37.2)                  # SMBJ20CA
at("C16", 29.8, 38.4, 90)
at("U5", 25.0, 44.0, 0)
at("C17", 25.0, 47.2, 0)
box("Q4", 270, l=29.0, cy=45.0)               # ideal-diode MOSFET: sources face the fuse, drain toward VBAT_F
at("C18", 34.8, 45.0, 90)
row(["R17", "R18", "C19"], 31.6, 40.2, 1.6, 0, 90, "B")
at("TP7", 22.4, 50.2, 0, "B")                 # DOCK_F (bottom)


# ------------------------------------------------------------------ motor drivers
def driver(u, x, y, n0, rpro, mir=False):
    """DRV8874 at (x, y); charge-pump + VM caps on the right (left if mirrored), IPROPI resistor opposite, 100 uF below."""
    s = -1 if mir else 1
    at(u, x, y, 0 if not mir else 180)
    at(f"C{n0}", x + s * 6.9, y - 0.65, 90)        # CFLY 22 nF (CPH pad lower, CPL pad upper)
    at(f"C{n0 + 1}", x + s * 5.3, y - 0.65, 90)    # VCP 100 nF (VCP pad lower, next to pin 12)
    at(f"C{n0 + 2}", x + s * 5.3, y + 2.5, 90)     # VM 100 nF
    at(f"C{n0 + 3}", x + s * 6.6, y + 5.6, 0)         # VM 10 uF 1210
    at(f"R{rpro}", x - s * 5.3, y + 0.65, 90)      # IPROPI 3.65 k
    box(f"C{n0 + 4}", 0, cx=x - s * 1.0, t=y + 3.6)   # VM 100 uF electrolytic


driver("U12", 26.5, 20.0, 36, 38)              # M1 (left, front)
driver("U13", 26.5, 52.5, 42, 44)              # M2 (left, rear)
driver("U15", 91.0, 20.0, 54, 56)              # M4 (right, front)
driver("U14", 95.5, 55.0, 48, 50)              # M3 (right, rear)
at("R33", 35.5, 31.0, 90)
at("C35", 35.5, 34.0, 90)

# ------------------------------------------------------------------ low-side outputs (above the Pico)
box("Q5", 0, cx=70.5, cy=19.5)                 # glow
box("Q6", 0, cx=76.0, cy=19.5)                 # IR
box("Q7", 0, cx=81.5, cy=30.6)                 # fan
box("Q8", 0, cx=81.5, cy=25.5)                 # ring LED
at("U18", 73.0, 28.0, 0)
row(["R80", "R81", "R82", "R83", "R84", "R85"], 68.0, 23.6, 1.6, 0, 90)
row(["R86", "R87", "R88", "R89", "R90", "R91"], 68.0, 33.0, 1.6, 0, 90)
at("C71", 68.0, 28.0, 90)
box("JP2", 0, cx=90.0, cy=36.4)               # fan supply select
box("D7", 90, cx=94.6, cy=36.4)                # fan flyback
box("F9", 90, cx=100.6, cy=36.8)               # fan PTC (behind J20)
box("F10", 90, cx=101.4, cy=46.4)              # ring LED PTC (behind J3)

# ------------------------------------------------------------------ expander
at("U10", 90.5, 45.5, 90)
at("C28", 94.6, 45.5, 90)
at("R21", 96.92, 47.0, 0)
at("R22", 96.92, 48.6, 0)

# ------------------------------------------------------------------ Pico neighbourhood: supply parts on the BOTTOM under the Pico
at("D6", 78.0, 80.5, 0, "B")                   # 5 V -> VSYS_PICO
at("C25", 67.6, 84.4, 90, "B")                 # at Pico VSYS (pin 39)
at("R20", 80.6, 75.0, 90, "B")                 # Pico 3V3 -> +3V3 link (pin 36)
at("C26", 82.4, 75.0, 90, "B")
at("C27", 84.2, 75.0, 90, "B")
at("TP10", 80.0, 70.0, 0, "B")                # GND (bottom, under the Pico)
at("C25", 62.0, 88.6, 0)                       # (top) at Pico VSYS
row(["TP11", "TP12", "TP13", "TP14"], 90.4, 78.6, 2.8, 0)
at("TP15", 101.6, 76.0)
at("TP16", 114.0, 78.3)

# ------------------------------------------------------------------ USB-C (rear-right)
at("U19", 103.5, 86.0, 90)
at("R23", 89.2, 83.0, 90)
at("R24", 89.2, 86.2, 90)
row(["R25", "R26", "R27"], 107.4, 85.6, 1.6, 0, 90)

# ------------------------------------------------------------------ encoders: 5 V PTC, pull-ups, filters, Schmitt inverters
box("F6", 0, cx=26.5, cy=34.0)
at("C60", 32.4, 34.0, 90)
at("U16", 94.0, 71.5, 0)
at("U17", 107.0, 79.0, 90)
at("C69", 94.0, 76.0, 0)
at("C70", 110.8, 79.0, 90)
# encoder RC networks on the BOTTOM side under the Pico (0603 only)
enc_r = [f"R{60 + k}" for k in range(16)]
enc_c = [f"C{61 + k}" for k in range(8)]
row(enc_r[0:8], 66.5, 64.8, 1.6, 0, 90, "B")      # under the Pico
row(enc_c[0:4], 66.5, 68.2, 1.6, 0, 90, "B")
row(enc_r[8:16], 66.5, 71.6, 1.6, 0, 90, "B")
row(enc_c[4:8], 66.5, 75.0, 1.6, 0, 90, "B")

# ------------------------------------------------------------------ owner's KiCad GUI moves (10-11 Dec 2026), copied back into source
# Positions/rotations/sides read from 1_KiCad_project/mse_control.kicad_pcb (DRC 0 errors on 11 Dec 2026).
# These override the rows above. The GUI hand tracks to these parts are NOT in TRACKS yet; the saved
# autorouter result (mse_control_pass2.ses) was made for the old spots, so a rebuild needs a re-route/patch.
for ref, x, y, rot, side in (
    ("D3",  82.042, 61.341,   0, "B"),
    ("C12", 78.613, 58.928, 180, "B"),
    ("C13", 65.913, 61.341,  90, "B"),
    ("R9",  57.35,  56.4,   -90, "B"),
    ("C17", 23.241, 47.117,   0, "F"),
    ("C25", 61.722, 88.011,   0, "F"),
    ("C61", 82.169, 64.77,  -90, "B"),
    ("C64", 71.882, 68.2,    90, "B"),
    ("R50", 90.043, 55.65,   90, "B"),     # moved from the top side to the bottom side in the GUI
    ("R65", 75.565, 64.8,    90, "B"),
    ("R66", 77.216, 64.8,    90, "B"),
    ("R67", 79.502, 64.8,    90, "B"),
    ("R70", 70.358, 71.628,  90, "B"),
    ("R71", 71.1,   79.7,   180, "B"),
    ("R72", 72.009, 71.6,    90, "B"),
):
    at(ref, x, y, rot, side)

# ====================================================================== hand-drawn power copper (locked; the autorouter keeps off it)
# (net, layer, width, [points])   points may be "REF.PAD"
TRACKS = []
VIAS = []          # (net, x, y[, dia, drill])
BOTH = ("F.Cu", "B.Cu")
for L in BOTH:
    # battery + : XT60 pin 2 -> fuse input clip
    TRACKS.append(("VBAT_RAW", L, 3.5, [(21.4, 73.7), (18.5, 76.34), (10.57, 76.34)]))
    # fused battery: fuse output clip -> under the XT60 -> up the leg -> main switch input MOSFET drain
    # (top layer runs into the MOSFET drain pad; the bottom layer ends at the last tie via)
    TRACKS.append(("VBAT_F", L, 4.0, [(10.57, 86.27), (13.96, 86.27), (17.0, 86.8), (35.6, 86.8), (35.6, 72.8),
                                      (45.0 if L == "F.Cu" else 41.8, 72.8)]))
# battery - : XT60 pin 1 -> shunt current pad (top) + parallel on the bottom through vias at the shunt
TRACKS.append(("BATT_N", "F.Cu", 2.0, [(28.6, 73.7), (26.2, 71.2), (25.48, 69.9)]))
TRACKS.append(("BATT_N", "B.Cu", 3.0, [(28.6, 73.7), (25.7, 71.6)]))
TRACKS.append(("BATT_N", "F.Cu", 1.6, [(25.48, 69.64), (25.7, 71.6)]))
for L in BOTH:                                  # via column between the two XT60 pads (pad 2 edge is at x = 23.45)
    TRACKS.append(("BATT_N", L, 1.2, [(25.0, 71.6), (25.0, 73.8)]))
VIAS += [("BATT_N", 25.0, 71.6), ("BATT_N", 26.4, 71.6), ("BATT_N", 25.0, 72.7), ("BATT_N", 25.0, 73.8)]
# shunt ground end -> ground plane
TRACKS.append(("GND", "F.Cu", 3.0, [(20.52, 67.6), (20.52, 66.3)]))
VIAS += [("GND", x, 66.0) for x in (19.4, 20.6, 21.8)]
TRACKS.append(("GND", "F.Cu", 2.0, [(20.52, 68.4), (18.2, 68.4)]))       # second via group left of the pad
VIAS += [("GND", 17.9, y) for y in (67.4, 68.4, 69.4)]
# VBAT_F layer ties along the path and at the MOSFET
VIAS += [("VBAT_F", 35.6, y) for y in (84.0, 81.0, 76.0)]
VIAS += [("VBAT_F", x, y) for x in (39.0, 40.4, 41.8) for y in (71.6, 74.0)]
VIAS += [("VBAT_F", 41.8, 72.8)]              # the bottom copper ends on this via
# dock branch of VBAT_F on the bottom: switch leg -> up the gap left of the S13 module -> dock MOSFET drain
TRACKS.append(("VBAT_F", "B.Cu", 3.0, [(35.6, 72.8), (36.8, 66.0), (36.8, 49.4), (34.6, 47.6), (32.0, 47.6)]))
TRACKS.append(("VBAT_F", "F.Cu", 1.6, [(31.92, 45.0), (32.6, 47.6)]))
TRACKS.append(("VBAT_F", "F.Cu", 0.8, [(33.02, 46.0), (34.6, 47.6)]))
VIAS += [("VBAT_F", x, 47.6) for x in (32.0, 33.3, 34.6)]
# dock + after the 8 A fuse: fuse -> over the LM74700 -> dock MOSFET sources (top) + bottom parallel
TRACKS.append(("DOCK_F", "F.Cu", 1.2, [(18.31, 42.81), (19.6, 41.9), (29.75, 41.9), (29.75, 44.9)]))
TRACKS.append(("DOCK_F", "F.Cu", 1.0, [(17.2, 40.3), (19.6, 40.3)]))
TRACKS.append(("DOCK_F", "B.Cu", 2.0, [(17.2, 40.0), (27.0, 40.0), (28.2, 41.4), (28.2, 44.3)]))
TRACKS.append(("DOCK_F", "F.Cu", 0.8, [(28.2, 43.1), (29.75, 43.1)]))
TRACKS.append(("DOCK_F", "F.Cu", 0.8, [(28.2, 44.3), (29.75, 44.3)]))
VIAS += [("DOCK_F", 17.2, 40.0), ("DOCK_F", 18.4, 40.0), ("DOCK_F", 19.6, 40.0), ("DOCK_F", 28.2, 43.1), ("DOCK_F", 28.2, 44.3)]
# main switch: common source band (gate pins kept clear), output drain -> sense resistor, sense resistor -> VSYS plane
TRACKS.append(("SW_SRC", "F.Cu", 2.0, [(49.0, 72.8), (53.5, 72.8)]))
TRACKS.append(("SW_SRC", "F.Cu", 0.6, [(49.56, 74.7), (49.56, 73.5)]))
TRACKS.append(("SW_SRC", "F.Cu", 0.6, [(52.92, 70.9), (52.92, 72.2)]))
TRACKS.append(("SW_SNS", "F.Cu", 2.0, [(57.5, 73.6), (61.11, 75.28)]))
# all switched battery current enters the VSYS plane here: 11 vias (0.8 / 0.4) under the rear corner of the 12 V module
TRACKS.append(("VSYS", "F.Cu", 2.0, [(62.38, 70.32), (62.3, 66.9)]))
for L in BOTH:
    TRACKS.append(("VSYS", L, 3.4, [(62.1, 66.9), (62.1, 64.4)]))
VIAS += [("VSYS", x, y) for x in (61.0, 62.1, 63.2) for y in (64.4, 65.5, 66.6)]
VIAS += [("VSYS", 61.75, 67.75), ("VSYS", 62.85, 67.75)]
# glow / IR PTC fuse inputs: 3 vias each to the VSYS plane
for fx in (74.15, 90.75):
    TRACKS.append(("VSYS", "F.Cu", 1.2, [(fx - 1.25, 10.0), (fx + 1.25, 10.0)]))
    VIAS += [("VSYS", fx + dx, 10.5) for dx in (-1.25, 0.0, 1.25)]
# Jetson fuse input from the VSYS plane
TRACKS.append(("VSYS", "F.Cu", 3.0, [(22.21, 10.5), (22.21, 12.6)]))
TRACKS.append(("VSYS", "F.Cu", 1.0, [(20.8, 12.6), (23.6, 12.6)]))
VIAS += [("VSYS", x, 12.6) for x in (20.8, 22.2, 23.6)]
# 5 V trunk: D36 VOUT pins -> USB hub fuse
TRACKS.append(("+5V", "F.Cu", 2.5, [(57.09, 17.41), (57.09, 14.0), (38.61, 14.0), (38.61, 10.5)]))
TRACKS.append(("+5V", "F.Cu", 1.5, [(57.09, 17.41), (57.09, 19.95)]))
# 12 V trunk: S13 VOUT -> (bottom, under the D36 module) -> LiDAR PTC
TRACKS.append(("+12V", "B.Cu", 1.5, [(45.7, 44.41), (42.5, 43.2), (42.5, 13.5), (55.14, 13.5), (55.14, 11.0)]))
TRACKS.append(("+12V", "F.Cu", 1.5, [(55.14, 11.0), (55.14, 9.0)]))
TRACKS.append(("+12V", "F.Cu", 1.2, [(45.7, 44.41), (45.52, 47.34)]))
VIAS += [("+12V", 55.14, 11.0)]
# motor drivers: hand-drawn escapes so OUT2 and VM are not boxed in by the decoupling caps (all drivers rot 0)
for u, x, y, m in (("U12", 26.5, 20.0, 1), ("U13", 26.5, 52.5, 2), ("U15", 91.0, 20.0, 4), ("U14", 95.5, 55.0, 3)):
    TRACKS.append((f"M{m}_OUT2", "F.Cu", 0.45, [(x + 2.9, y + 1.625), (x + 3.8, y + 1.625), (x + 4.2, y + 1.9)]))
    VIAS.append((f"M{m}_OUT2", x + 4.2, y + 1.9, 0.6, 0.3))
    TRACKS.append(("VSYS", "F.Cu", 0.4, [(x + 2.9, y + 0.975), (x + 4.3, y + 0.95)]))
    VIAS.append(("VSYS", x + 4.3, y + 0.95, 0.6, 0.3))
    TRACKS.append(("+3V3", "F.Cu", 0.3, [(x - 2.9, y + 0.325), (x - 4.05, y + 0.325)]))      # VREF escape
    # charge pump, hand-drawn: VCP straight to its cap, CPH between the VCP cap's pads, CPL over the top
    TRACKS.append((f"M{m}_VCP", "F.Cu", 0.25, [(x + 2.9, y + 0.325), (x + 4.6, y + 0.325), (x + 5.3, y + 0.125)]))
    TRACKS.append((f"M{m}_CPH", "F.Cu", 0.25, [(x + 2.9, y - 0.325), (x + 3.9, y - 0.325), (x + 4.2, y - 0.65),
                                              (x + 6.1, y - 0.65), (x + 6.9, y + 0.125)]))
    TRACKS.append((f"M{m}_CPL", "F.Cu", 0.25, [(x + 2.9, y - 0.975), (x + 3.95, y - 0.975), (x + 4.3, y - 3.6),
                                              (x + 6.9, y - 3.6), (x + 6.9, y - 1.425)]))
    # the VCP capacitor's VSYS pad is fenced in by CPH (below) and CPL (above): give it its own via to the VSYS plane
    TRACKS.append(("VSYS", "F.Cu", 0.3, [(x + 5.3, y - 1.425), (x + 5.3, y - 2.75)]))
    VIAS.append(("VSYS", x + 5.3, y - 2.75, 0.6, 0.3))
    # PMODE (pin 16) drops straight to a via so the CPL track can pass
    TRACKS.append(("+3V3", "F.Cu", 0.3, [(x + 2.9, y - 2.275), (x + 2.6, y - 3.2)]))
    VIAS.append(("+3V3", x + 2.6, y - 3.2, 0.6, 0.3))
    VIAS.append(("+3V3", x - 4.05, y + 0.325, 0.6, 0.3))
# INA226 (bottom) VBUS pin -> VSYS plane
TRACKS.append(("VSYS", "B.Cu", 0.3, [(25.1, 64.4), (26.5, 64.4)]))
VIAS.append(("VSYS", 26.5, 64.4, 0.6, 0.3))
# encoder 1 channel A: Pico pad 19 -> U16 pin 2, down the right side of the Pico on the bottom layer
TRACKS.append(("ENC1_A", "F.Cu", 0.2, [(87.0, 41.51), (88.6, 40.6)]))
TRACKS.append(("ENC1_A", "B.Cu", 0.2, [(88.6, 40.6), (88.6, 69.5), (89.3, 70.2)]))
TRACKS.append(("ENC1_A", "F.Cu", 0.2, [(89.3, 70.2), (90.6, 70.2)]))
VIAS += [("ENC1_A", 88.6, 40.6, 0.6, 0.3), ("ENC1_A", 89.3, 70.2, 0.6, 0.3)]
POWER_ZONES = []  # (net, layer, [polygon], priority)
RULE_AREAS = []
LABELS = []       # (text, x, y, rot, size[, layer])
import json as _json, os as _os
_lf = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "labels.json")
if _os.path.exists(_lf):                      # written by autolabel.py (free spots next to each connector)
    LABELS += [tuple(x) for x in _json.load(open(_lf))]
LABELS += [("MSE4 CONTROL BOARD r1  2026-12", 95.0, 43.0, 0, 1.0, "B.SilkS"),
           ("FRONT = ROBOT FRONT", 95.0, 45.0, 0, 1.0, "B.SilkS"),
           ("LEFT = M1/M2 SIDE", 95.0, 47.0, 0, 1.0, "B.SilkS"),
           ("TERMINALS: FACING THE WIRE HOLES,", 96.0, 75.4, 0, 0.8, "B.SilkS"),
           ("PIN 1 IS ON THE LEFT", 96.0, 76.8, 0, 0.8, "B.SilkS"),
           ("PIN 1 = +  /  RED M+  /  BUTTON C", 96.0, 78.2, 0, 0.8, "B.SilkS"),
           ("JP2 FAN: FRONT PAIR = BAT, REAR PAIR = 5V", 96.0, 79.6, 0, 0.8, "B.SilkS")]
DRAWINGS = []
