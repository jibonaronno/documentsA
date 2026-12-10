MSE4 ROBOT CONTROL BOARD  -  revision r1  -  PCBWay order package
===================================================================

FILES
  MSE_control_r1_gerbers.zip              Gerbers (RS-274X) + Excellon drill files (plated / non-plated separate) + drill map
  MSE_control_r1_BOM.csv / .xlsx          Bill of materials with manufacturer part numbers (not-fitted parts listed at the end)
  MSE_control_r1_centroid_both_sides.csv  Pick-and-place, both sides, mm, not-fitted parts excluded
  MSE_control_r1_centroid_top.csv / _bottom.csv   same, one file per side
  MSE_control_r1_schematic.pdf            Schematic
  MSE_control_r1_assembly_drawing.pdf     Assembly drawing: page 1 top, page 2 bottom (seen from below); not-fitted parts crossed out

BOARD
  Size                 120.0 x 90.0 mm, corner radius 3 mm, 4 x 3.2 mm mounting holes (M3) 4.5 mm in from each corner
  Layers               4  (L1 top signal/power, L2 GND plane, L3 VSYS power plane, L4 bottom signal/power)
  Thickness            1.6 mm, FR-4 TG150 or better
  Copper               1 oz (35 um) outer, 1 oz (35 um) inner
  Surface finish       ENIG
  Solder mask          green, both sides;  silkscreen white, both sides
  Min track / space    0.15 mm / 0.15 mm      Min drill 0.30 mm (vias 0.6 / 0.3 and 0.8 / 0.4)
  Vias                 tented (covered by solder mask) both sides; vias under the DRV8874 thermal pads are tented on the bottom
  Electrical test      100 %, please

ASSEMBLY  (quantity: assemble 2 boards)
  Bare boards          We only need the 2 assembled boards. If the bare-board minimum is 5, please tell us whether the
                       other 3 bare boards can be kept on file at PCBWay for a later assembly order; if not, ship them
                       with the order.
  Sides                SMD on BOTH sides (bottom side: 0603 resistors / capacitors and a few SOT-23 / VSSOP / MSOP parts only).
                       Through-hole parts on the top: lever terminals, XT60, fuse holder, PicoBlade headers, pin headers.
  Parts sourcing       Authorized distributors or LCSC only. NO substitutes without written approval.
  Raspberry Pi Pico    U9 = Raspberry Pi Pico SC0915, reflow-soldered FLAT as a castellated SMT module (no header pins).
                       Leave it unprogrammed.
  LTC4368              U1 must be LTC4368IMS-1#PBF (the "-1" version), not -2.
  Thermal pads         U12-U15 (DRV8874) and Q1-Q8 have exposed pads that must be soldered.
  Fuse holder F1       Keystone 3568 holder only. Do NOT fit a fuse in it.
  Jumpers JP1, JP2     Fit the pin headers. Do NOT fit jumper shunts.
  Do not clean         No board wash required beyond your standard no-clean process.

PARTS TO LEAVE UNFITTED (footprint only - the customer fits these)
  U6   Pololu D36V50F5 5 V regulator module   (customer hand-solders it on its header pins)
  U7   Pololu S13V25F12 12 V regulator module (customer hand-solders it on its header pins)
  R25  0 ohm link (developer option)
  Test pads TP1-TP17 are bare copper pads (nothing to fit).

NOTES FOR THE CUSTOMER
  - Board orientation on the robot: front edge = robot front (Jetson / USB hub / LiDAR / SEN66 / glow / IR terminals).
    Left edge = driver side (motors M1, M2, dock).  Rear edge = battery XT60, Pico micro-USB, USB-C.
  - LEVER TERMINALS: looking at the wire holes from outside the board, PIN 1 IS ON THE LEFT.
    Pin 1 = + on every power terminal, red (M+) on the motor terminals, C (green) on the 5-way button terminal
    (then NO blue, NC yellow, LED+ red, LED- black).
  - JP2 fan supply: shunt on the FRONT pair (pins 1-2) = battery voltage, on the REAR pair (pins 2-3) = 5 V.
    5 V fans up to ~1 A (5 V copper is thin); bigger fans on battery voltage.
  - ENCODER sockets: pin 1 (printed "G") = black / GND, then yellow A, green B, blue VCC.
  - First power-up: follow MSE_control_r1_power-up_test_plan (bench supply with a current limit first, battery last).
  - Loose parts to buy separately: 20 A mini blade fuse (e.g. Littelfuse 0297020.WXNV), 2 jumper shunts (2.54 mm),
    spare Nano2 fuses 0452005.MRL (5 A slow) x2 and 0451008.MRL (8 A fast) x1.
