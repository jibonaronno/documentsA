# Sniffi main board (MMA model), rev 3, plus the small tail USB board: notes for the reviewer (5 Dec 2026)

**This replaces the rev 2 zip.** If you have already started on rev 2, almost all of your work still counts: rev 3 changes
only the five wire connectors and the copper right around them. The section **"What changed since rev 2"** below lists every
difference, so you can go straight to it. The tail USB board (`4_tail_USB_board/`) is unchanged from rev 2.

Thank you for reviewing this board. It has **not been ordered yet**. We'd like your review before we send it to
PCBWay for 5 bare boards of each design, 2 of each fully assembled.

## What changed since rev 2 (4 Dec 2026)
The owner wants screw terminals for the wires, so the five wire connectors became **3.5 mm PCB screw terminals**:
**DEGSON DG350-3.5-02P-14-00A(H)** (LCSC C2760668), 2-pole, horizontal wire entry at the board edge, M2 screws turned
from above. Rated IEC 10 A / 130 V (UL 7 A / 300 V), wire 0.5-1.0 mm², 8.4 mm tall, 6.5 mm deep.

| Ref | Wire | Rev 2 part | Rev 3 | Pin 1 / pin 2 (nets unchanged) |
|---|---|---|---|---|
| J1 | battery 2S | XT30 holes, not fitted (leads soldered in) | DG350, **fitted** | 1 = pack − (GND) / 2 = pack + (VBAT_RAW, to fuse F1) |
| J2 | battery mid-point | JST XH 3-pin, not fitted | DG350, **fitted**; pin 1 unused (no 1-pole part in the series) | 1 = nc / 2 = CELL_MID |
| J5 | heater coil | Molex Micro-Fit 2-pin | DG350 (footprint with mirrored pad numbers, pin 1 right, to keep r2's left/right order) | 1 = COL+ / 2 = COL− (to the shunt) |
| J6 | pump 6 V | JST PH 2-pin side entry | DG350 | 1 = +6V / 2 = PUMP− |
| J11 | fan 5 V | JST PH 2-pin side entry | DG350 | 1 = +5V / 2 = FAN− |

- **Pin numbers and nets are the same as rev 2** (checked pin by pin). Each connector also keeps rev 2's left/right order.
- The two JST PH parts had metal mounting tabs soldered to GND; those tabs are gone (mechanical only, not wires).
- **Two bottom-side parts moved** because J6's through-hole pins land where they were: Q10 (41.0, 4.0) -> (51.2, 4.0) and
  D10 (45.5, 4.0) -> (46.9, 4.0). Nothing else moved. (Q10 and D10 are in the heater dead-man circuit; please glance at it.)
- **Copper:** only what the change touched was redone. 79 track/via items were removed (old connector pads, copper crossing the
  new pins, and the stubs left over). The heavy paths were drawn by hand: battery J1 pin 2 -> F1 at 2.0 mm, heater J5 <-> Q2 / RS2
  at 1.5 mm, D5 -> J5 pin 1 at 0.8 mm. Freerouting 2.6.0 then routed only the 23 broken connections (+6V, PUMP−, +5V, FAN−,
  CELL_MID, HEAT_ARM, DM_X, HEAT_RTN, ADS_RDY, GND) with every other track and via held fixed. All other rev 2 copper, including
  the 3 Dec battery vias and regulator-loop changes, is untouched.
- **Height:** the terminals are 8.4 mm tall. We set a 7.5 mm planning limit for the top side earlier, so our own mechanical
  check flags them, but the real printed case leaves 15-17 mm above the board at all five terminals and 11-15 mm from each
  terminal to the side wall for the wires (measured on the case model). The pins stick out about 1.9 mm below the board.
- Silkscreen: terminal labels (BAT − +, nc MID, HEATER, PUMP − +, FAN + −) and "SNIFFI MMA r3".

**Please look at:** the hand-drawn battery and heater copper to the new terminals, the re-routed nets listed above, Q10/D10 in
their new spots, and RISKS items 24-27 (new in rev 3: what screw terminals change for battery polarity and connection order).

## What the board does
It is the only board in a handheld, battery-powered gas detector. A small pump pulls air through a heated
column (a nickel-wire coil on a tube) and past three gas sensors that sit under a sealed printed lid on the board.

**Power**
- 2-cell Li-ion pack (6.0–8.4 V) on screw terminal J1 (mid-point wire on J2). 5 A fuse F1 in a clip holder,
  SS34 reverse-battery clamp D1.
- USB-C charging: **BQ25887** 2-cell boost charger with cell balancing (U1), USBLC6 ESD protection (U2).
  The USB-C socket itself is on the **tail board** (with its own USBLC6 right at the socket). An 8-wire lead, about
  100–150 mm of 26 AWG, is soldered into J3 on the main board and J2 on the tail board, hole n to hole n:
  1 CC1, 2 VBUS, 3 D+, 4 GND, 5 D−, 6 GND, 7 CC2, 8 VBUS (VBUS and GND doubled for the 3 A input). The CC pull-downs
  (R3/R4, 5.1 kΩ) and the CC sense dividers stay on the main board, at the far end of the lead.
- Rails: **AP63205** 5 V buck (U3), **AP63200** set to 6.0 V for the pump (U8), **AP2112K-3.3** LDO (U4).
- On/off: button SW1, USB power or the ESP32 (PWR_HOLD) raise PWR_EN, which enables the 5 V buck through a divider
  that also works as the low-battery cut-off (on above about 6.55 V, off below about 5.84 V).

**Controller**
- **ESP32-S3-MINI-1-N8** module (U5), native USB for flashing, PCB antenna at the board edge.
- WS2812B-2020 status LED, reset and boot buttons.

**Heater (the highest current on the board, up to about 4 A)**
- High-side P-FET **DMP3013SFV** (Q2) from the battery plane to the coil terminal J5.
- The coil returns through a 20 mΩ 4-terminal shunt (RS2) read by an **INA226** (U7). The INA226 also reads the coil
  voltage, so the nickel coil is its own thermometer.
- Dead-man: the gate driver (Q4) only has a ground while the ESP32 keeps toggling ALIVE at 50–200 Hz
  (charge pump R50, C38, D10, C39, R51 into Q10). A frozen or resetting ESP32 drops the heater in about 0.5 s.

**Loads and sensors**
- Pump (6 V, J6) and cooling fan (5 V, J11) on low-side AO3400A switches. A valve channel is on the board but not fitted.
- Gas sensors on I²C bus 1: **SGP41** (U12), **BME680** (U11), and a Figaro **TGS2620** (U10, TO-5 can, fitted by hand
  later) read by an **ADS1115** (U9).
- Qwiic expansion plug (J9) and a 3-pin plug for a Hall sensor (J10, unchanged).

## Board spec
| | |
|---|---|
| Size | 114 × 48 mm rectangle (2026-12-07: the tab was removed; the strip y −8..0 is bare board except around J3). That strip carries only J3, the 8 solder holes for the USB lead |
| Layers | 4: F.Cu signals + parts, In1 = solid GND, In2 = solid VBAT (battery) plane, B.Cu signals + small parts |
| Stack-up | 1.6 mm FR-4, PCBWay's standard 4-layer stack-up (none is defined in the board file) |
| Copper | 1 oz on all four layers |
| Finish | ENIG, green mask, vias tented both sides |
| Rules | 0.15 mm track / 0.15 mm gap. Vias 0.6/0.3 mm and 0.8/0.4 mm, through-hole only |
| Parts | 159 footprints: 137 placed by the assembler (132 SMD + 5 through-hole screw terminals): 113 on the top, 24 on the bottom (all ≤ 3 mm); 10 not fitted; 6 test pads; 6 holes |
| Holes | 4 × M2.5 mounting, 2 × M2 for the sensor lid; 10 × 1.1 mm plated holes for the terminals |

## How it was made (please keep this in mind)
The design was made with an AI assistant (Claude) as design-as-code in **KiCad 10.0**:
- One Python file holds the whole circuit (`3_design_notes/circuit_source_design.py`). Scripts generate the schematic
  and the placed board from it. The schematic is correct but machine-drawn, so it is not pretty.
- The heavy copper (battery input, charger, USB power, heater path) and the two planes are drawn by the script.
  Everything else was autorouted with **Freerouting 2.6.0** on the two outer layers only.
- Late changes, each placed by script and checked against all other copper: the USB tongue made 3.2 mm longer (2 Dec);
  10 more battery-net vias and tighter buck input loops (3 Dec); the USB-C socket moved to the tail board (3 Dec, evening);
  the five screw terminals (4 Dec, described above).
- Every chip pin was checked against its datasheet (`3_design_notes/AUDIT_2026-12-01.md`). The audit predates the
  later changes; its connector notes describe the old plugs.

**No human engineer has reviewed it.** That is why we're asking you.

## KiCad check results (KiCad 10.0.8, 5 Dec 2026, re-run on the files in this zip)
- **ERC: 0 errors.** 7 warnings, the same as rev 2:
  - 6 × "symbol doesn't match copy in library" (AO3400A and 2N7002). Our generator flattens KiCad's derived
    symbols onto their base symbol. The pins are identical (G = 1, S = 2, D = 3).
  - 1 × pin type: the BME680 address pin (SDO) is tied straight to +3V3. This is intended.
- **DRC (zones refilled, with schematic parity): 0 errors, 0 unconnected, 0 parity differences.** 9 warnings, all
  silkscreen: 5 clipped at the board edge, 2 over copper, 2 overlapping (rev 2 had 16).
- The project's library tables list every stock library used, so KiCad compares each footprint with its library copy
  and finds no differences. Two DRC checks are switched off in the project: "missing courtyard" and "footprint type mismatch".
- Full reports: `3_design_notes/KiCad_check_ERC.rpt` and `KiCad_check_DRC.rpt`.
- **Tail board (unchanged): ERC 0, DRC 0 errors / 0 warnings, 0 unconnected, 0 parity differences** (reports in `4_tail_USB_board/`).

## Folders
| Folder | What |
|---|---|
| `1_KiCad_project/` | Open `sniffi_main.kicad_pro` in **KiCad 10**. Our own symbols (`sniffi.kicad_sym`) and footprints (`sniffi.pretty`, now including the two DG350 footprints) are included. Everything else is the stock KiCad 10 libraries. |
| `2_fab_package/` | Exactly what goes to PCBWay: gerbers + drill, BOM with part numbers, pick-and-place (top / bottom / both), schematic PDF, assembly drawing, and the README for the assembler (its connector map gives every terminal's pins and position). |
| `3_design_notes/` | The pre-order audit, our risk list (`RISKS.txt`), the KiCad reports, a labelled picture of the new terminals, renders, the circuit source file, and the list of datasheets used. |
| `4_tail_USB_board/` | The tail board, unchanged from rev 2: KiCad project, fab package, reports, picture, circuit source file. |

Two things that may confuse you:
- The audit's table still calls the cell mid-point a BLOCKER. It was fixed afterwards; see item 1 below and the
  "Fixes applied" section at the end of the audit.
- The comment block at the top of `circuit_source_design.py` still says the mid-point is made by R58/R59. That is
  out of date. R58/R59 are not fitted.

## Where a second pair of eyes helps most
1. **The charger (BQ25887) and the cell mid-point fix.** R58/R59 (the old 1 MΩ / 1 MΩ divider) are not fitted, and the
   pack's real mid-point wire goes into screw terminal J2 pin 2 (net CELL_MID, then R13 300 Ω to MID and R14 ∥ R15 = 50 Ω
   to CBSET). Is that fix complete and safe, including the order in which the three battery wires get connected
   (now easier to do in any order, see RISKS 25)? Please also look at the charger layout, the capacitor values after
   DC-bias derating (audit items 9–11), and the fixed 10 k that stands in for the pack thermistor (item 13).
2. **Heater power path and dead-man.** Q2, D5 (a 0.5 A Schottky as the freewheel diode on a coil that carries up
   to 4 A), the shunt's Kelvin connection, the new 1.5 mm copper to J5, Q10/D10 in their new places, and the half-on
   time of Q2 when the dead-man releases (audit item 14). Can the heater ever turn on by itself at power-up, in reset,
   or with blank firmware?
3. **Current capacity and vias.** 8 vias next to fuse F1 for up to about 5 A, 6 next to heater switch Q2 for up to about
   4 A, 2 at the charger's battery pins, 3 at the 5 V regulator input. The battery copper from J1 to F1 is now 2.0 mm wide.
   Is that enough? The fuse margin is small (item 6). The terminals are rated 10 A (IEC).
4. **Gas-sensor chamber rules.** On the top side, the area x 4–38, y 11–29 mm sits under a sealed lid with a
   gasket on a 1.6 mm band just inside that edge. Only U10, U11 and U12 are on top inside it. No board wash and no
   coating there. 21 tented vias sit inside the chamber (none in the gasket band). Is tenting enough?
5. **Our own footprints** in `sniffi.pretty`: the two DG350 screw terminals (from DEGSON's drawing; the drawing is unclear
   whether the wire face is 3.40 or 3.10 mm from the pins, so the courtyard covers both), the SGP41 DFN-6 (audit item 22),
   the ESP32-S3-MINI-1 (stock pads, narrower antenna keep-out) and the M2 lid hole. The three inductors are Coilcraft
   XGL4020 on KiCad's XAL4020 footprint; we did not compare the land patterns.
6. **ESP32 antenna keep-out.** It is 34 mm wide (x 53.3–87.7) where Espressif and KiCad use 45 mm.
7. **Connector pin-outs and polarity.** Battery J1 (pin 1 = −, pin 2 = +), mid-point J2 pin 2, heater J5, pump J6,
   fan J11, Qwiic J9, Hall J10, USB lead J3 (and J2 on the tail board). Table in `2_fab_package/README_fab_PCBWay.txt`.
8. **Assembly.** 24 small parts on the bottom; the SGP41 must go through one reflow only (top side last). The five
   screw terminals are through-hole (wave, selective or hand solder). Anything PCBWay is likely to query in the BOM or the
   pick-and-place files? The resistors have values and sizes but no maker part numbers.
9. **Autorouted layout quality.** Grounding and return paths, the switching loops of the two bucks and the charger, the
   analog lines from the TGS2620 to the ADS1115, the USB data pair (autorouted, not a matched pair, then 100–150 mm of plain
   lead wire; USB 2.0 full speed only), and the +5 V hop at U3 (two 0.6/0.3 mm vias, feedback sense plus ~0.6 A).
10. **The tail board and the lead** (`4_tail_USB_board/`, unchanged): USB4105 footprint and shell tabs, ESD placement,
    the 0.6 mm VBUS/GND tracks, and whether 2 × 26 AWG wires each for VBUS and GND over 150 mm suit the 3 A input.

`3_design_notes/RISKS.txt` lists everything we already know about. Please add anything you would change before
ordering, and mark each finding as **must fix before order**, **should fix**, or **fine for this first build**.
