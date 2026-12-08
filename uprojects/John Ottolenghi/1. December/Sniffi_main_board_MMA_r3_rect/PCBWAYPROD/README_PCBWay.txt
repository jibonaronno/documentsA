SNIFFI MAIN BOARD - MMA MODEL, REV 3, JLC REWORK  (sniffi_main_mma_r3)
Fabrication + turnkey assembly package for a PCBWay quote.  Generated 2026-12-07 (KiCad 10) by
1_KiCad_project/progress/make_fab.py. Same board and same Gerbers as the JLCPROD package.

STATUS 2026-12-07 15:34 board: DRC 0 errors, 0 unconnected, 0 schematic parity (progress/drc_p14_viafix.rpt).
Regenerate after any board change:  python progress/make_fab.py  (from 1_KiCad_project).

FILES
  sniffi_main_mma_r3_gerbers_PCBWay.zip     11 Gerber layers + PTH.drl + NPTH.drl + drill maps (gerbers/ = unzipped)
  sniffi_main_mma_r3_BOM_PCBWay.xlsx / .csv PCBWay BOM template columns + Digi-Key Part # + LCSC Part #.
                                            Sheet 2 = DNP list (do not fit). 61 lines, 137 parts.
  sniffi_main_mma_r3_centroid_PCBWay.xlsx / .csv   Designator, Footprint, Mid X, Mid Y (mm), Layer T/B, Rotation, Comment
  sniffi_main_mma_r3_schematic.pdf
  sniffi_main_mma_r3_assembly_top.pdf / _bottom.pdf (bottom view mirrored; DNP parts crossed out)

BOARD
  Outline   114.0 x 48.0 mm rectangle (corner r 2), y -8.0 .. 40.0. The 8 USB-lead holes (J3) are inside it at x 90.5..99.5, y -3.7 / -6.7.
            Origin = top-left corner of the main rectangle (Gerber/drill/centroid: absolute, mm; centroid Y negative down).
  Layers    4 copper, 1.6 mm FR-4, 1 oz on ALL FOUR layers (In2 is the VBAT battery plane and carries the battery current).
  Stack-up  "JLC04161H-7628, 1 oz inner" (in the KiCad board and gerbers/*-job.gbrjob): F.Cu 0.035 | prepreg 7628
            0.2104 | In1.Cu 0.035 | core FR-4 1.065 | In2.Cu 0.035 | prepreg 7628 0.2104 | B.Cu 0.035 mm (sum 1.626).
            PCBWay's own standard 4-layer 1.6 mm build with 1 oz on all layers is fine (no impedance control).
            F.Cu signals + parts, In1.Cu GND plane, In2.Cu VBAT plane, B.Cu signals + parts. GND pour on F.Cu and B.Cu.
  Rules     min track/space 0.15/0.15 mm, min via 0.6/0.3 mm, copper-edge 0.3 mm, hole-to-hole 0.5 mm.
            No via in or within 0.2 mm of any SMD pad (no via-in-pad processing needed).
  Vias      TENTED BOTH SIDES - required: open vias inside the sensor chamber leak air. (No mask opening on any via.)
  Finish    ENIG. Green mask, white silk. Impedance control not needed (USB full speed only).
  Holes     4 x 2.7 mm NPTH (M2.5), 2 x 2.2 mm NPTH (M2 lid screws); 10 x 1.1 mm PTH for the screw terminals.

ASSEMBLY
  137 placed parts: TOP 113 (108 SMD + 5 through-hole screw terminals J1, J2, J5, J6, J11), BOTTOM 24 (SMD, all <= 3 mm):
    C1, C23, C38-C46, D10, Q4, Q10, R36, R50-R57, U9
  DNP - DO NOT FIT (10): U10 TGS2620 (fitted by Sniffi by hand), J12 PROG pads, J3 USB-lead solder holes,
    R58, R59, J7, Q6, D7, R40, R41.
  - NO board wash and NO conformal coating near the gas sensors (U11 BME680, U12 SGP41) or the sensor chamber
    (x 4..38, y 11..29, both sides). No-clean paste. No ultrasonic cleaning.
  - Reflow: BOTTOM first, TOP last (U12 SGP41 and U11 BME680 see one reflow only). U12 is reflow only - no hand
    soldering or rework; keep its top opening uncovered (no tape, no Kapton).
  - Screw terminals (DEGSON DG350-3.5-02P, LCSC C2760668): wire openings face the BOARD EDGE. Soldered after reflow.
    Pins stick out ~1.9 mm below the board, never more than 3 mm. J5 footprint has mirrored pin numbers (same part).
  - U5 ESP32-S3 module: leave unprogrammed. F1: 0154005.DR clip holder with the 5 A Nano2 fuse fitted.

SOURCING NOTES (please quote / source these)
  L2, L3   Coilcraft XGL4020-472MEC 4.7 uH shielded (Digi-Key 2457-XGL4020-472MEC-ND). A 4.7 uH 4x4 mm shielded part with
           Isat >= 3 A is an acceptable substitute - please tell us which one.
  RS2      Vishay WSK2512R0200FEA 20 mOhm 1% 2512 4-terminal Kelvin shunt (Digi-Key 541-WSK2512R0200FEACT-ND).
           The footprint is 4-terminal: a 2-terminal part does not fit.
  R10 5.23k, R46 63.4k, R49 24.3k: 1% 0603 thick film, E96 values, any brand.
  Stock / life-cycle (2026-12-07): LED1 WS2812B-2020 and U8 AP63200WU-7 low/out of stock at LCSC;
  22 uF Murata GRM31CR61E226KE15L (11 pcs) obsolete - a 22 uF 25 V X5R/X7R 1206 equivalent is fine; U11 BME680 is
  "not for new designs" - fit it as listed.

CHANGES SINCE THE r3 PCBWay PACKAGE (2026-12-04)
  JLC rework: no vias in SMD pads (182 removed, board re-routed), JLC design rules, LCSC / MPN / Digi-Key
  fields on every part, silkscreen fixed, lid gasket keep-out on all four sides (5 vias moved off it), extra GND
  stitching vias at the regulators / ESP32, extra VBAT vias at F1 and U3. Outline, holes, connector and part
  positions unchanged.

CHANGE 2026-12-07 (after the designer hand-off): THE BOARD IS NOW A PLAIN RECTANGLE, 114 x 48.0 mm (no tab).
  The edge on the USB-lead side moved out 8.0 mm along the whole length (y 0 -> y -8.0, corner r 2).
  J3 (the 8 USB-lead holes) moved 2.7 mm toward the board: holes at y -3.7 / -6.7. Its tracks only got shorter.
  The new strip is bare board (no copper) except where the tab was (x 88.3..101.7), so the copper around the ESP32
  antenna is unchanged. All other tracks, vias and parts are unchanged. Zones refilled.
  DRC 0 errors / 0 unconnected / 0 schematic parity (progress/drc_p17_rectangle.json).
  Board before the change: 1_KiCad_project/board_p16_before_shorttab.kicad_pcb (the designer's file).
