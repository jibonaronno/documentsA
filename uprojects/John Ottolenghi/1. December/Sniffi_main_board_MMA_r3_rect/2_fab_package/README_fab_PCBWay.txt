SNIFFI MAIN BOARD - MMA MODEL, REV 3  (sniffi_main_mma_r3)
Fabrication + assembly package for a PCBWay quote.  Generated 2026-12-04 (KiCad 10.0.8).
r3 = rev 1 (frozen, unchanged) + five PCB SCREW TERMINALS for the battery, battery mid-point, heater, pump and fan wires.
Everything else - outline, layers, holes, all other parts and all other copper - is identical to rev 1.

BOARD
  Outline        114.0 x 40.0 mm rectangle (corner radius 2 mm) + USB-lead tongue on the y = 0 edge,
                 x 88..102, sticking out to y = -12.7 (14 x 12.7 mm, outer corners r 1, inside corners filleted r 1).
                 Overall 114 x 52.7 mm. Origin = top-left corner of the main rectangle (Gerber/drill: absolute).
  Layers         4 copper, 1.6 mm FR-4, 1 oz on ALL FOUR layers (inner layers 1 oz too: In2 carries the battery current).
                 F.Cu = signals + parts, In1.Cu = GND plane (solid), In2.Cu = VBAT battery plane (solid),
                 B.Cu = signals + some parts. GND pour on F.Cu and B.Cu.
  Rules          min track 0.15 mm, min clearance 0.15 mm, min via 0.6/0.3 mm, copper-edge 0.3 mm.
  Vias           TENTED BOTH SIDES (or plugged) - required: open vias inside the sensor chamber leak air.
  Finish         ENIG preferred (fine-pitch QFN/DFN/LGA). Green mask, white silk.
  Holes          4 x 2.7 mm NPTH (M2.5, case standoffs), 2 x 2.2 mm NPTH (M2, sensor-chamber lid).
                 Plated: 10 x 1.1 mm holes (2.2 mm pads) for the screw terminals; r1's XT30 / XH / Micro-Fit holes
                 (and the Micro-Fit 3.0 mm peg hole) are gone.

PART COUNTS
  159 footprints in the design:
    137 placed by the assembler (132 SMD + 5 through-hole: the screw terminals J1, J2, J5, J6, J11)
      on the TOP: 113;  on the BOTTOM: 24 (all <= 3 mm): C1, C23, C38-C46, D10, Q4, Q10, R36, R50-R57, U9
    10 not fitted (DNP), 6 bare test pads (TP1, TP4-TP8), 6 mounting holes (H1-H6)
  BOM: sniffi_main_mma_r3_BOM.csv / .xlsx (DNP, holes and test pads excluded). 137 = BOM quantity = pick-and-place rows.

SCREW TERMINALS (new in r3) - one part number for all five
  DEGSON DG350-3.5-02P-14-00A(H), LCSC C2760668: PCB screw terminal, 2-pole, 3.5 mm pitch, green, M2 screws.
  IEC 130 V / 10 A, UL 300 V / 7 A, wire 0.5-1.0 mm2 (24-18 AWG), strip 5 mm. 8.4 mm tall, 6.5 mm deep, 7.0 (+0.5 tab) wide.
  ORIENTATION: the wire openings face the BOARD EDGE (outward); the screws point up. The assembly drawing shows each
  body outline with its wire-opening marks at the edge side. Through-hole: wave / selective / hand solder.
  J5 uses a footprint with mirrored pad numbers (pin 1 on the right) - it is the same physical part.

DNP - DO NOT FIT
  U10  TGS2620 (Figaro, TO-5)   fitted by Sniffi by hand after assembly
  J12  PROG header 1x6 1.27 mm  programming is over USB; pads only
  J3   8 solder holes            USB lead to the tail USB-C board (no part)
  R58, R59                       mid-point divider, not used (real mid-point wired to J2)
  J7, Q6, D7, R40, R41          valve driver + valve plug: dropped from the MMA model, kept for a later version
  (J1 and J2 ARE FITTED in r3 - they were not fitted in r1.)

CONNECTOR MAP  (board mm, x right / y down; centre = footprint origin = midway between the two pins)
  J1  screw terminal  BATTERY 2S: pin 1 = pack - (black) GND, pin 2 = pack + (red) VBAT_RAW (5 A fuse F1)
                      pins (4.55 / 8.05, 36.3), wire entry -> y = 40 edge.  Silk: BAT - +
  J2  screw terminal  BATTERY MID-POINT: pin 2 = cell mid (yellow / pack B-M), pin 1 = not connected
                      pins (90.75 / 94.25, 36.3), wire entry -> y = 40 edge.  Silk: nc MID
  J5  screw terminal  COLUMN HEATER coil: pin 1 = COL+ (high side, right), pin 2 = COL- (to the shunt, left)
                      pins (41.65 / 38.15, 36.3), wire entry -> y = 40 edge.  Silk: HEATER
  J6  screw terminal  PUMP 6 V: pin 1 = +6V (right), pin 2 = PUMP- (low-side switch, left)
                      pins (43.25 / 39.75, 3.7), wire entry -> y = 0 edge.  Silk: PUMP  - +
  J11 screw terminal  COOLING FAN 5 V: pin 1 = +5V (left), pin 2 = FAN- (low-side, PWM on ESP32 IO16, right)
                      pins (101.25 / 104.75, 36.3), wire entry -> y = 40 edge.  Silk: FAN  + -
  J3  8 solder holes  USB lead to the tail USB-C board (NOT FITTED: no part) tongue, holes at x 90.5/93.5/96.5/99.5, y -6.4 and -9.4
  J9  JST SM04B-SRSS  Qwiic / STEMMA QT: GND, 3V3, SDA1, SCL1              top, (13, 3.2), opening -> y 0 edge
  J10 JST SM03B-SRSS  wand Hall sensor: pin 1 3V3, pin 2 GND, pin 3 signal  top, (3.1, 4.8), opening -> x 0 edge (UNCHANGED)
  J7  JST S2B-PH-SM4  valve 6 V (NOT FITTED)                                top, (78, 35.1), opening -> y 40 edge
  J12 1x6 1.27 mm     PROG (NOT FITTED): GND, 3V3, TX, RX, EN, BOOT        top, pins x 80..86.35, y 14.4
  All terminals: pin row 3.7 mm inside the edge, wire face 0.3 mm inside the edge.

FIXED POSITIONS (set by the case - unchanged from r1)
  H1-H4  M2.5 holes (32, 3.5) (32, 36.5) (111, 3.5) (111, 36.5); H5/H6 M2 lid-screw holes (21, 7.5) (21, 32.5)
  Sensor chamber, top side, x 4..38, y 11..29 (lid + gasket band 1.6 mm inside that edge, no parts or vias on it).
  SW1 (50, 6) top-push; LED1 (50, 34); U5 ESP32-S3-MINI-1 (70.5, 9.75), antenna keep-out x 53.3..87.7, y 0..4.5.

CHANGES r1 -> r3 (2026-12-04, Brett: screw terminals for the wires)
  1. J1 (XT30 footprint, not fitted), J2 (JST XH 3-pin, not fitted), J5 (Molex Micro-Fit), J6 and J11 (JST PH side-entry)
     -> DEGSON DG350 3.5 mm screw terminals at the board edge (J1 and J2 now fitted). J2 is a 2-pole part because the
     DG350 series has no 1-pole version; its pin 1 is unused. Pin numbers and nets unchanged (pin 1 = pin 1, pin 2 = pin 2).
     The JST PH parts' two GND mounting tabs (J6/J11 "MP") are gone with them (mechanical tabs, not wires).
  2. Q10 (AO3400A) and D10 (BAT54S) on the BOTTOM moved, because J6's through-hole pins now sit where they were:
     Q10 (41.0, 4.0) -> (51.2, 4.0); D10 (45.5, 4.0) -> (46.9, 4.0). No other part moved.
  3. Copper: only what the change touched was redone. Removed 79 track/via items (old connector pads, copper crossing
     the new pins, and the stubs that left); drawn by hand: battery J1.2 -> F1 2.0 mm, heater J5 <-> Q2 / RS2 1.5 mm,
     D5 -> J5.1 0.8 mm; Freerouting 2.6.0 then routed only the 23 broken connections (+6V, PUMP-, +5V, FAN-, CELL_MID,
     HEAT_ARM, DM_X, HEAT_RTN, ADS_RDY, GND) with every other track and via held fixed. All of rev 1's other copper,
     including the 2026-12-02/03 hand changes (tongue, USB lead holes, extra battery vias, regulator loops), is untouched.
  4. Silkscreen labels for the terminals; "SNIFFI MMA r3".

ASSEMBLY NOTES
  - Assemble TWO of the five boards (one working unit + one spare). The other 3 stay bare.
  - Parts on BOTH sides (bottom: 24 parts, all <= 3 mm, listed above).
  - NO board wash and NO conformal coating anywhere near the gas sensors (U11 BME680, U12 SGP41, and the
    sensor chamber x 4..38, y 11..29 on both sides). Use no-clean paste. No ultrasonic cleaning.
  - Reflow order: BOTTOM side first, TOP side last, so U12 SGP41 and U11 BME680 see only one reflow (Sensirion: fit the
    SGP41 in the last solder cycle). The five screw terminals are soldered after reflow (wave/selective/hand).
  - U12 SGP41 is REFLOW ONLY - no hand soldering or rework iron on it. Keep its top opening uncovered (no tape, no Kapton).
  - Screw terminals: wire openings toward the board edge. Their pins stick out ~1.9 mm below the board: fine as is,
    never more than 3 mm (bottom height limit; the battery sits under the board).
  - NOT fitted: U10, J12, J3 (solder holes only), R58, R59, J7, Q6, D7, R40, R41.
  - U5 ESP32-S3 module: leave unprogrammed (flashed over USB by the customer).
  - Fuse F1: 0154005.DR clip holder with the 5 A Nano2 fuse fitted.

CHECK RESULTS (2026-12-04, build_all.sh)
  ERC: 0 errors.  Netlist vs design.py: 0 mismatches.  Schematic pins vs footprint pads: 0 problems.
  Fit scan (check_fit_r3.py, real footprints at r3 positions): 0 problems - no courtyard overlap with any part on either
    side, the sensor chamber, the lid ears or the board outline.
  Freerouting 2.6.0: 0 unrouted (23 broken connections routed in ~2 s; signals on F.Cu/B.Cu only).
  KiCad DRC (refilled zones, schematic parity): 0 errors, 0 unconnected items, 0 parity issues.
    Remaining warnings only (9): silkscreen near the board edge (F1, U5), and the bottom label over D7 (not fitted).

OPEN ITEMS FOR SNIFFI (not for the assembler)
  - HEIGHT: the terminals are 8.4 mm tall. The case brief allows 7.5 mm on top (4 mm for x > 100), so check_mech.py
    flags all five (J11 also sits in the x > 100 zone). The current case form (form_k_outer, minus the 2.2 mm wall)
    leaves about 15-17 mm above the board at all five spots and nothing in the case layout sits above them - but that is
    an estimate from the outer form, not a check against the printed shell's inside features.
  - Thin wires: the 0.2 mm Ni200 heater wire and any wire below 0.5 mm2 needs a thicker lead or a ferrule before the screw.
  - Wire face is 0.3 mm inside the edge; ~10-17 mm of free run to the case wall (estimate, same model).
