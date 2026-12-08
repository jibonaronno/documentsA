SNIFFI MAIN BOARD - MMA MODEL, REV 3, JLC REWORK  (sniffi_main_mma_r3)
Fabrication + assembly package for a JLCPCB quote.  Generated 2026-12-07 (KiCad 10) by 1_KiCad_project/progress/make_fab.py.

STATUS 2026-12-07 15:34 board: DRC 0 errors, 0 unconnected, 0 schematic parity (progress/drc_p14_viafix.rpt).
Regenerate after any board change:  python progress/make_fab.py  (from 1_KiCad_project).

FILES
  sniffi_main_mma_r3_gerbers_JLC.zip   upload this: 11 Gerber layers + PTH.drl + NPTH.drl + drill maps
  gerbers/                             the same files unzipped (+ .gbrjob)
  sniffi_main_mma_r3_BOM_JLC.csv/.xlsx BOM: Comment, Designator, Footprint, LCSC Part #  (+ Quantity, Manufacturer,
                                       MPN, DIGIKEY, Description, Type, Notes: JLC ignores the extra columns)
                                       xlsx sheet 2 = DNP list (not in the BOM, not in the CPL)
  sniffi_main_mma_r3_CPL_JLC.csv       Designator, Mid X, Mid Y, Layer, Rotation (mm, both sides in one file)

ORDER SETTINGS (PCB)
  Layers 4 | 114 x 48.0 mm rectangle | FR-4 TG155 | thickness 1.6 mm
  Impedance control: not needed (USB full speed only) | Stack-up: JLC04161H-7628 with 1 oz inner copper
  Outer copper 1 oz | INNER COPPER 1 oz (select it on the order page - JLC's default is 0.5 oz)
  Min track/space 0.15/0.15 mm | Min via 0.6/0.3 mm | Min hole 0.3 mm | 6 NPTH (2.7 mm x4, 2.2 mm x2)
  Via covering: TENTED (required - open vias in the sensor chamber leak air; Gerbers have no mask opening on any via)
  Surface finish: ENIG (fine-pitch LGA/QFN/DFN) | Mask green | Silk white | Remove order number: as you like

STACK-UP  "JLC04161H-7628, 1 oz inner"  (written into the KiCad board 2026-12-07; also in gerbers/*-job.gbrjob)
  JLC04161H-7628 dielectrics (JLC's standard 4-layer 1.6 mm) with 1 oz copper on ALL FOUR layers.
  F.Mask    solder mask, green 0.01 mm
  L1 F.Cu   copper 1 oz        0.035 mm   signals + parts, GND pour
     prepreg 7628 x1           0.2104 mm  (Dk 4.4)
  L2 In1.Cu copper 1 oz        0.035 mm   GND plane (solid)
     core FR-4                 1.065 mm   (Dk 4.6)
  L3 In2.Cu copper 1 oz        0.035 mm   VBAT battery plane (solid; carries the battery current -> 1 oz)
     prepreg 7628 x1           0.2104 mm  (Dk 4.4)
  L4 B.Cu   copper 1 oz        0.035 mm   signals + parts, GND pour
  B.Mask    solder mask, green 0.01 mm
  Sum 1.626 mm (pressed to 1.6 mm nominal). Finish ENIG.
  Note: JLC publishes JLC04161H-7628 with 0.5 oz inner copper. With 1 oz inner selected, JLC may adjust the
  dielectrics or the stack-up name - check the order page. No impedance control is needed, so this does not matter
  electrically; the KiCad stack-up is documentation (the Gerbers do not depend on it).

ASSEMBLY (PCBA)
  Standard PCBA, BOTH SIDES. 137 placed parts: 113 top (108 SMD + 5 through-hole screw terminals), 24 bottom (SMD, all
  <= 3 mm). 61 BOM lines. 10 DNP: U10, J12, J3, R58, R59, J7, Q6, D7, R40, R41.
  Rotation: CPL is KiCad's own export (footprint origin, KiCad rotation). JLC's preview may show some parts turned:
  check every polarised part in the DFM preview (diodes, LED1, ICs, ESP32, connectors) before confirming.
  Reflow: bottom first, top last (U12 SGP41 and U11 BME680 see one reflow only). SGP41: reflow only, no hand rework,
  top opening uncovered. No wash, no conformal coating, no ultrasonic cleaning near the sensors / chamber
  (x 4-38, y 11-29, both sides). Screw terminals J1/J2/J5/J6/J11: wire openings face the board edge.
  ESP32-S3 module U5: leave unprogrammed. F1: 0154005.DR clip with the 5 A Nano2 fuse fitted.

PARTS JLC CANNOT PLACE FROM LCSC STOCK (2026-12-07) - need global sourcing / consigned parts, or fit at PCBWay
  L2, L3   Coilcraft XGL4020-472MEC 4.7 uH   (Digi-Key 2457-XGL4020-472MEC-ND)
  RS2      Vishay WSK2512R0200FEA 20 mOhm 4-terminal (Digi-Key 541-WSK2512R0200FEACT-ND)
  R10 5.23k, R46 63.4k, R49 24.3k  1% 0603 E96 - no MPN chosen (generic)
  Stock warnings at lookup time: LED1 WS2812B-2020 C965555 and U8 AP63200WU-7 C2071868 out of stock;
  22 uF GRM31CR61E226KE15L (C1,C2,C5,C6,C9,C10,C11,C15,C16,C35,C36) obsolete (C77091). BME680 (U11) "not for new designs" - unchanged by request.

COORDINATES
  Gerber, drill and CPL all use KiCad's absolute origin (top-left corner of the main rectangle), mm. In the CPL, Y is
  negative downward (KiCad convention); the Gerbers use the same origin, so JLC's auto-alignment matches them.

CHANGE 2026-12-07 (after the designer hand-off): THE BOARD IS NOW A PLAIN RECTANGLE, 114 x 48.0 mm (no tab).
  The edge on the USB-lead side moved out 8.0 mm along the whole length (y 0 -> y -8.0, corner r 2).
  J3 (the 8 USB-lead holes) moved 2.7 mm toward the board: holes at y -3.7 / -6.7. Its tracks only got shorter.
  The new strip is bare board (no copper) except where the tab was (x 88.3..101.7), so the copper around the ESP32
  antenna is unchanged. All other tracks, vias and parts are unchanged. Zones refilled.
  DRC 0 errors / 0 unconnected / 0 schematic parity (progress/drc_p17_rectangle.json).
  Board before the change: 1_KiCad_project/board_p16_before_shorttab.kicad_pcb (the designer's file).
