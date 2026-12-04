SNIFFI MAIN BOARD - MMA MODEL, REV 1  (sniffi_main_mma)
Fabrication + assembly package for a PCBWay quote.  Generated 2026-12-01 from design.py (KiCad 10.0.8).

BOARD
  Outline        114.0 x 40.0 mm rectangle (corner radius 2 mm) + USB side tongue on the y = 0 edge,
                 x 88..102, sticking out to y = -12.7 (14 x 12.7 mm, outer corners r 1, inside corners filleted r 1).
                 Overall 114 x 52.7 mm. Origin = top-left corner of the main rectangle (Gerber/drill: absolute).
  Layers         4 copper, 1.6 mm FR-4, 1 oz on ALL FOUR layers (inner layers 1 oz too: In2 carries the battery current).
                 F.Cu = signals + parts, In1.Cu = GND plane (solid), In2.Cu = VBAT battery plane (solid),
                 B.Cu = signals + some parts. GND pour on F.Cu and B.Cu.
  Rules          min track 0.15 mm, min clearance 0.15 mm, min via 0.6/0.3 mm, copper-edge 0.3 mm.
  Vias           TENTED BOTH SIDES (or plugged) - required: open vias inside the sensor chamber leak air.
  Finish         ENIG preferred (fine-pitch QFN/DFN/LGA). Green mask, white silk.
  Holes          4 x 2.7 mm NPTH (M2.5, case standoffs), 2 x 2.2 mm NPTH (M2, sensor-chamber lid).

PART COUNTS
  159 footprints in the design:
    135 placed by the assembler (134 SMD + 1 through-hole: J5 Micro-Fit)
      on the TOP: 111;  on the BOTTOM: 24 (all <= 3 mm): C1, C23, C38-C46, D10, Q4, Q10, R36, R50-R57, U9
    11 not fitted (DNP), 6 bare test pads (TP1, TP4-TP8), 6 mounting holes (H1-H6)
  BOM: sniffi_main_mma_BOM.csv / .xlsx (DNP, holes and test pads excluded).

DNP - DO NOT FIT
  U10  TGS2620 (Figaro, TO-5)   fitted by Sniffi by hand after assembly
  J12  PROG header 1x6 1.27 mm  programming is over USB; pads only
  J1   XT30 footprint            battery leads are soldered into its two holes by Sniffi
  J2   balance-tap footprint     the pack's cell mid-point wire is soldered into pin 2 by Sniffi
  R58, R59                       mid-point divider, not used (real mid-point wired to J2)
  J7, Q6, D7, R40, R41          valve driver + valve plug: dropped from the MMA model, kept for a later version

CONNECTOR MAP  (board mm, x right / y down; centre = footprint origin)
  J3  8 solder holes  USB lead to the tail USB-C board (NOT FITTED: no part) tongue, holes at x 90.5/93.5/96.5/99.5, y -6.4 and -9.4
  J1  XT30PW-M        battery 2S: pin 1 GND, pin 2 + (VBAT_RAW, 5 A fuse F1)   top, pins (3.8 / 8.8, 31.6), face toward the y = 40 edge
  J5  Molex 43650-0200 column heater coil: pin 1 COL+ (high-side), pin 2 COL- (to shunt)   top, pins (41.4 / 38.4, 31.08), body x 35..44.7, opening -> y 40
  J6  JST S2B-PH-SM4  pump 6 V: pin 1 +6V, pin 2 PUMP- (low-side)          top, (41.5, 4.9), x 37..46, opening -> y 0 edge
  J11 JST S2B-PH-SM4  COOLING FAN 5 V: pin 1 +5V, pin 2 FAN- (low-side, PWM on ESP32 IO16)   top, (103, 35.1), x 98.4..107.6, opening -> y 40 edge
  J2  JST S3B-XH-A    2S balance tap, only the middle pin (cell mid-point)  top, pins y 31.0, x 90 / 92.5 / 95, opening -> y 40 edge
  J9  JST SM04B-SRSS  Qwiic / STEMMA QT: GND, 3V3, SDA1, SCL1              top, (13, 3.2), x 9..17, opening -> y 0 edge
  J10 JST SM03B-SRSS  wand Hall sensor: pin 1 3V3, pin 2 GND, pin 3 signal  top, (3.1, 4.8), opening -> x 0 edge
  J7  JST S2B-PH-SM4  valve 6 V (NOT FITTED)                                top, (78, 35.1), opening -> y 40 edge
  J12 1x6 1.27 mm     PROG (NOT FITTED): GND, 3V3, TX, RX, EN, BOOT        top, pins x 80..86.35, y 14.4

FIXED POSITIONS (set by the case - do not move)
  H1-H4  M2.5 holes (32, 3.5) (32, 36.5) (111, 3.5) (111, 36.5)
  H5/H6  M2 lid-screw holes (21, 7.5) (21, 32.5)
  Sensor chamber, top side, x 4..38, y 11..29: printed lid + gasket on a 1.6 mm band inside that edge
         (band kept free of parts and vias). Inside: U10 TGS2620 (can centred on (14, 20)),
         U12 SGP41 (25, 16.5), U11 BME680 (25, 23.5). Nothing else on top inside the chamber.
  SW1 power button (50, 6) top, top-push (printed plunger from above)
  LED1 WS2812B-2020 status LED (50, 34) top (light pipe from above)
  Tongue x 88..102, y -12.7..0 (outline unchanged); it now carries J3's 8 USB-lead solder holes (USB-C is on the tail board)
  U5 ESP32-S3-MINI-1 (70.5, 9.75): module x 62.8..78.2, antenna flush with the y = 0 edge. Antenna keep-out
         (no copper on any layer, no parts) x 53.3..87.7, y 0..4.5 - narrowed from KiCad's 45 mm to 34 mm so it
         fits between SW1 and the USB tongue.
  Heights: top <= 7.5 mm, <= 4 mm for x > 100; bottom <= 3 mm.

CHANGES 2026-12-01
  1. COOLING FAN CHANNEL ADDED (Brett): 5 V fan in the tail behind the battery (40 mm fan, up to ~200 mA).
     The Rev B "blower" channel restored unchanged: Q7 AO3400A low-side switch, D8 MBR0540 flyback,
     R42 100 R gate resistor, R43 10k pull-down, J11 JST PH 2-pin, fed from +5V, PWM on ESP32 IO16 (pin 20,
     not a strapping pin). Net BLOWER_N is in the Pwr net class (0.5 mm).
  2. NEW OUTLINE (change request 2): 114 x 40 + side USB tongue on the y = 0 edge (was 125 x 40 + rear tongue),
     USB-C moved to the top side, holes moved to x 32 / 111, ESP32 moved to x 62.8..78.2.
     J5 moved right to x 35..45 because H2 (32, 36.5) now sits where it used to be.

ASSEMBLY NOTES
  - Assemble TWO of the five boards (one working unit + one spare). The other 3 stay bare (keep or scrap them - customer to
    confirm in the order notes).
  - Parts on BOTH sides (bottom: 24 parts, all <= 3 mm, listed above).
  - NO board wash and NO conformal coating anywhere near the gas sensors (U11 BME680, U12 SGP41, and the
    sensor chamber x 4..38, y 11..29 on both sides). Use no-clean paste. No ultrasonic cleaning.
  - Reflow order: BOTTOM side first, TOP side last, so U12 SGP41 and U11 BME680 see only one reflow (Sensirion: fit the
    SGP41 in the last solder cycle).
  - U12 SGP41 is REFLOW ONLY - no hand soldering or rework iron on it. Keep its top opening uncovered (no tape, no Kapton).
  - NOT fitted: U10, J12, J1, J2, J3 (solder holes only), R58, R59, J7, Q6, D7, R40, R41. Through-hole to solder: J5 only.
  - U5 ESP32-S3 module: leave unprogrammed (flashed over USB by the customer).
  - Fuse F1: 0154005.DR clip holder with the 5 A Nano2 fuse fitted.

CHECK RESULTS (re-run 2026-12-03 after the extra battery-path vias)
  ERC: 0 errors.  Netlist vs design.py: 0 mismatches.  Schematic pins vs footprint pads: 0 problems.
  Freerouting 2.6.0: 0 unrouted (signals on F.Cu/B.Cu only; In1/In2 left as solid planes).
  KiCad DRC (refilled zones, schematic parity): 0 errors, 0 unconnected items, 0 parity issues.
    Remaining warnings only (16): silkscreen near the board edge on the edge connectors, a few silk-over-pad /
    silk-overlap items (silk is clipped by the mask).

OPEN ITEMS FOR SNIFFI (not for the assembler)
  - XT30: with its face at the y = 40 edge its pins would land in the chamber gasket band, so the housing overhangs
    the edge by ~4.7 mm and the mated plug sits ~17 mm beyond the board edge: the case side needs room or an opening there.
  - J5 is at x 35..45 (not 22..32): between the lid ear (x 18..24) and the H2 screw head (x 29.5..34.5) there is only
    5.5 mm. It now clears the lid ear completely.
  - Heights not confirmed from a drawing: F1 fuse holder, J5 Micro-Fit, J6/J7/J11 JST PH side-entry.
    J11 reaches x > 100 (4 mm zone): confirm the PH side-entry housing is <= 4 mm or allow it there.
    TGS2620 is 7.8 mm (inside the 13.6 mm lid, fitted by hand). (J3 is now solder holes; the USB-C socket is on the tail board.)
  - The ESP32 antenna keep-out is 9.5 mm each side of the module instead of KiCad's 15 mm (no room for more).

CHANGES 2026-12-01 (after the independent audit, fab/AUDIT_2026-12-01.md)
  - L1 -> Coilcraft XGL4020-102MEC, L2/L3 -> XGL4020-472MEC (XAL4020 is discontinued; same 4 x 4 land pattern).
  - SW1-SW3 -> C&K KMR221NGLFS (the version without the 5th ground tab, matching the footprint).
  - Battery: leads solder into J1's holes. A mated XT30 plug would not fit in the case.
  - Charger mid-point: the BQ25887 needs the real cell mid-point. Sniffi solders a thin wire from the pack's protection
    board (B-M pad) into J2 pin 2. R58/R59 (1M/1M) are not fitted. Last-resort fallback: fit 10k/10k there.

CHANGE 2026-12-02 (USB tongue lengthened): the tongue tip moved from y -9.5 to -12.7 and J3 moved 4.2 mm outward, so the
receptacle mouth (y -13.7) overhangs the tip by 1.0 mm and reaches the case skin (the old port sat ~5 mm inside the skin and
the plug's overmold could not get close enough to seat). The tongue copper was stretched (no re-route of the rest of the board);
front shell-tab pads are 0.7 mm from the new edge (rule 0.3). DRC after refill: 0 errors, 0 unconnected, parity clean
(same warnings as before). Old board + fab files: _before_tongue\.

CHANGE 2026-12-03 (this text only; gerbers, BOM and pick-and-place are unchanged): assemble 2 boards (was 1); top-side count
corrected to 112 (112 top + 24 bottom = 136 = pick-and-place rows = BOM quantity); added the reflow order, the J3 shell tabs
and "1 oz on all four layers" (audit items 21, 23, 27).

CHANGE 2026-12-03 (extra vias on the battery path; audit items 7 and 8). 10 vias and short wide top-layer tracks added, all on
net VBAT, no parts moved, nothing else re-routed:
  - battery in, next to fuse F1: 3 -> 8 vias (0.8/0.4) into the In2 battery plane
  - heater switch Q2: 3 -> 6 vias (0.8/0.4); the copper from the vias to Q2's source pins widened from 0.6 to 1.0 mm
  - charger U1 battery pins: 1 -> 2 vias (0.8/0.4)
  - 5 V regulator U3 input: its pin and its input capacitor C13 now joined on the top layer (0.6 mm), 2 -> 3 vias (0.6/0.3)
Via count 257 -> 267. All gerbers, drill files and renders regenerated; BOM and pick-and-place are unchanged.
DRC after refill: 0 errors, 0 unconnected, parity clean, the same 16 silkscreen warnings. Old board + fab files: _before_vias_2026-12-03\.

CHANGE 2026-12-03 (input loops of the two buck regulators). No parts moved.
  - 6 V regulator U8: input pin joined to capacitor C33 on the top layer (0.6 mm); ground pin joined to C33 (0.8 mm).
  - 5 V regulator U3: ground pin joined to capacitor C13 on the top layer (0.8 mm). To make room, the +5V track that ran
    between them now hops to the bottom layer for 2.7 mm through two new 0.6/0.3 vias at (74.0, 26.85) and (76.67, 27.17).
Via count 267 -> 269. Copper gerbers and the plated drill file regenerated; BOM and pick-and-place are unchanged.
DRC after refill: 0 errors, 0 unconnected, parity clean, the same 16 silkscreen warnings. Old files: _before_gndreturn_2026-12-03.

CHANGE 2026-12-03 (USB-C MOVED TO A TAIL BOARD - Brett: the charging port goes in the centre of the device's back).
  J3 is no longer a USB-C socket. The tongue now carries 8 plated solder holes (1.0 mm, 3.0 mm grid) for a ready-made JST PH
  8-pin lead whose plug end goes to the new tail board (sniffi_tail_usb: USB-C socket + ESD + PH socket). Pin n = wire n:
    1 CC1   2 VBUS   3 D+   4 GND   5 D-   6 GND   7 CC2   8 VBUS     (2 holes each for VBUS / GND: charging draws up to ~3 A)
  J3 has no part (not fitted, not in the BOM or pick-and-place). U2 (ESD), R3/R4 (CC 5.1k), R5-R8 stay here unchanged.
  Copper: the old socket's tracks beyond y -4.9 on the tongue were removed; 6 short tracks join the holes to the existing lines
  (VBUS 0.6 mm from the existing VBUS vias; GND holes into the planes). Outline unchanged.
  DRC after refill: 0 errors, 0 unconnected, parity clean, same 16 silkscreen warnings. Old files: _before_rear_usb_2026-12-03\.
