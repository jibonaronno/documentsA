# Sniffi main board (MMA model), rev 2, plus the small tail USB board: notes for the reviewer (3 Dec 2026)

**This replaces the rev 1 zip sent earlier.** The only circuit-board change: the USB-C socket moved off the main board onto a
small second board (the *tail board*, folder `4_tail_USB_board/`) at the back of the case. On the main board, J3 is now 8 solder
holes for the lead; everything else on the main board is as it was in rev 1.

Thank you for reviewing this board. It has **not been ordered yet**. We'd like your review before we send it to
PCBWay for 5 bare boards of each design, 2 of each fully assembled.

## What the board does
It is the only board in a handheld, battery-powered gas detector. A small pump pulls air through a heated
column (a nickel-wire coil on a tube) and past three gas sensors that sit under a sealed printed lid on the board.

**Power**
- 2-cell Li-ion pack (6.0–8.4 V). Its leads solder straight into the board (J1 holes). 5 A fuse F1 in a clip holder,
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
- High-side P-FET **DMP3013SFV** (Q2) from the battery plane to the coil plug J5.
- The coil returns through a 20 mΩ 4-terminal shunt (RS2) read by an **INA226** (U7). The INA226 also reads the coil
  voltage, so the nickel coil is its own thermometer.
- Dead-man: the gate driver (Q4) only has a ground while the ESP32 keeps toggling ALIVE at 50–200 Hz
  (charge pump R50, C38, D10, C39, R51 into Q10). A frozen or resetting ESP32 drops the heater in about 0.5 s.

**Loads and sensors**
- Pump (6 V, J6) and cooling fan (5 V, J11) on low-side AO3400A switches. A valve channel is on the board but not fitted.
- Gas sensors on I²C bus 1: **SGP41** (U12), **BME680** (U11), and a Figaro **TGS2620** (U10, TO-5 can, fitted by hand
  later) read by an **ADS1115** (U9).
- Qwiic expansion plug (J9) and a 3-pin plug for a Hall sensor (J10).

## Board spec
| | |
|---|---|
| Size | 114 × 40 mm, plus a 14 × 12.7 mm tongue on one long edge (114 × 52.7 mm overall). The tongue now only carries J3, the 8 solder holes for the USB lead |
| Layers | 4: F.Cu signals + parts, In1 = solid GND, In2 = solid VBAT (battery) plane, B.Cu signals + small parts |
| Stack-up | 1.6 mm FR-4, PCBWay's standard 4-layer stack-up (none is defined in the board file) |
| Copper | 1 oz on all four layers |
| Finish | ENIG, green mask, vias tented both sides |
| Rules | 0.15 mm track / 0.15 mm gap. Vias 0.6/0.3 mm (238) and 0.8/0.4 mm (29), through-hole only |
| Parts | 159 footprints: 111 placed on the top, 24 on the bottom (small capacitors and resistors, SOT-23, one TSSOP-10), 12 not fitted (J3 is now one of them), 6 test pads, 6 holes |
| Holes | 4 × M2.5 mounting, 2 × M2 for the sensor lid |

## How it was made (please keep this in mind)
The design was made with an AI assistant (Claude) as design-as-code in **KiCad 10.0**:
- One Python file holds the whole circuit (`3_design_notes/circuit_source_design.py`). Scripts generate the schematic
  and the placed board from it. The schematic is correct but machine-drawn, so it is not pretty.
- The heavy copper (battery input, charger, USB power, heater path) and the two planes are drawn by the script.
  Everything else was autorouted with **Freerouting 2.6.0** on the two outer layers only.
- One late change (2 Dec): the USB tongue was made 3.2 mm longer. A script stretched the copper on the tongue; the
  rest of the board was not re-routed.
- A second late change (3 Dec): 10 more vias and some short wide tracks were added on the battery net (item 3
  below), and the input loops of the two buck regulators were tightened (item 9). A script placed every new
  item and checked it against all other copper. No parts moved.
- A third late change (3 Dec, evening): the USB-C socket was removed from the tongue. A script removed the 31 tracks and
  vias that only served the socket, placed J3 (8 plated holes, 2 × 4 at 3.0 mm, nothing fitted) and drew 6 short tracks from
  the existing USB nets to the holes (VBUS 0.6 mm). Nothing else moved. The tail board (13 × 24 mm, 2 layers, 3 parts) was made
  the same way: placed by script, routed by Freerouting, GND poured on both sides.
- Every chip pin was then checked against its datasheet (`3_design_notes/AUDIT_2026-12-01.md`).

**No human engineer has reviewed it.** That is why we're asking you.

## KiCad check results (KiCad 10.0.8, 3 Dec 2026, re-run after the USB change)
- **ERC: 0 errors.** 7 warnings:
  - 6 × "symbol doesn't match copy in library" (AO3400A and 2N7002). Our generator flattens KiCad's derived
    symbols onto their base symbol. The pins are identical (G = 1, S = 2, D = 3).
  - 1 × pin type: the BME680 address pin (SDO) is tied straight to +3V3. This is intended.
- **DRC (zones refilled, with schematic parity): 0 errors, 0 unconnected, 0 parity differences.** 16 warnings, all
  silkscreen: 11 clipped at the board edge (edge connectors and the antenna outline), 3 over a pad, 2 overlapping.
- An earlier run showed 154 "lib_footprint_issues" warnings. They were not board problems: the project's library
  table listed only our own library, so KiCad could not see the stock libraries. The tables in this zip list every
  library used. The 154 warnings are gone, and KiCad now compares each footprint with its library copy and finds
  no differences.
- Two DRC checks are switched off in the project: "missing courtyard" and "footprint type mismatch".
- The full reports are in `3_design_notes/KiCad_check_ERC.rpt` and `KiCad_check_DRC.rpt`.
- **Tail board: ERC 0, DRC 0 errors / 0 warnings, 0 unconnected, 0 parity differences** (reports in `4_tail_USB_board/`).

## Folders
| Folder | What |
|---|---|
| `1_KiCad_project/` | Open `sniffi_main.kicad_pro` in **KiCad 10**. Our own symbols (`sniffi.kicad_sym`) and footprints (`sniffi.pretty`) are included. Everything else is the stock KiCad 10 libraries. |
| `2_fab_package/` | Exactly what goes to PCBWay: gerbers + drill, BOM with part numbers, pick-and-place (top / bottom / both), schematic PDF, assembly drawing, and the README for the assembler. |
| `3_design_notes/` | The pre-order audit, our risk list (`RISKS.txt`), the KiCad reports, a labelled picture, renders, the circuit source file, and the list of datasheets used. |
| `4_tail_USB_board/` | The tail board: `KiCad_project/` (open `sniffi_tail_usb.kicad_pro`), `fab_package/` (gerbers, BOM, pick-and-place, schematic, assembly drawing, renders, README for PCBWay), its KiCad reports, a picture, and its circuit source file. |

Two things that may confuse you:
- The audit's table still calls the cell mid-point a BLOCKER. It was fixed afterwards; see item 1 below and the
  "Fixes applied" section at the end of the audit.
- The comment block at the top of `circuit_source_design.py` still says the mid-point is made by R58/R59. That is
  out of date. R58/R59 are not fitted.

## Where a second pair of eyes helps most
1. **The charger (BQ25887) and the cell mid-point fix.** The first design made a fake mid-point with a 1 MΩ / 1 MΩ
   divider. The audit found that this cannot drive the MID pin (bias up to 15 µA). The fix: R58/R59 are not fitted,
   and the pack's real mid-point is hand-wired into J2 pin 2 (net CELL_MID, then R13 300 Ω to MID and
   R14 ∥ R15 = 50 Ω to CBSET). Is that fix complete and safe, including the order in which the three battery wires
   get connected? Please also look at the charger layout, the capacitor values after DC-bias derating
   (audit items 9–11), and the fixed 10 k that stands in for the pack thermistor (item 13).
2. **Heater power path and dead-man.** Q2, D5 (a 0.5 A Schottky as the freewheel diode on a coil that carries up
   to 4 A), the shunt's Kelvin connection, and the half-on time of Q2 when the dead-man releases (audit item 14).
   Can the heater ever turn on by itself at power-up, in reset, or with blank firmware?
3. **Current capacity and vias.** The audit found too few vias between the top layer and the In2 battery plane
   (items 7 and 8; the audit text describes the board before this change). On 3 Dec we added more:
   8 next to fuse F1 (was 3) for up to about 5 A, 6 next to heater switch Q2 (was 3) for up to about 4 A,
   2 at the charger's battery pins (was 1), and 3 at the 5 V regulator input (was 2). Is that enough? The copper
   from the via group to Q2's three source pins is now 1.0 mm wide and about 1.5 mm long. The other heater
   tracks are 0.8–1.5 mm wide on 1 oz copper. The fuse margin is small (item 6).
4. **Gas-sensor chamber rules.** On the top side, the area x 4–38, y 11–29 mm sits under a sealed lid with a
   gasket on a 1.6 mm band just inside that edge. Only U10, U11 and U12 are on top inside it. The sensors read
   ppb-level vapours, so there is no board wash and no coating there. 21 tented vias sit inside the chamber
   (none in the gasket band). Is tenting enough, or should those vias be plugged? Anything else that could leak
   or give off vapour?
5. **Our own footprints** in `sniffi.pretty`: the SGP41 DFN-6 (pads slightly shorter than Sensirion's drawing,
   audit item 22), the ESP32-S3-MINI-1 (stock pads, narrower antenna keep-out), the XT30 pattern (not fitted;
   its two 1.9 mm holes take the battery leads), and the M2 lid hole. Also: the three inductors are Coilcraft
   XGL4020 on KiCad's XAL4020 footprint. We did not compare the two land patterns.
6. **ESP32 antenna keep-out.** It is 34 mm wide (x 53.3–87.7) where Espressif and KiCad use 45 mm. The USB tongue
   starts right at its edge (x 88); it no longer has the metal USB-C shell, only J3's 8 holes and the lead's wires.
   Button SW1 sits at x 50.
7. **Connector pin-outs and polarity.** Battery J1 (pad 1 = −, pad 2 = +), mid-point J2 pin 2, heater J5,
   pump J6, fan J11, Qwiic J9, Hall J10, USB lead J3 (and J2 on the tail board). The table is in `2_fab_package/README_fab_PCBWay.txt`.
8. **Two-sided assembly.** 24 small parts on the bottom. The SGP41 must go through one reflow only (top side
   last). The tail board's USB-C socket has 4 through-hole shell tabs. Is there anything PCBWay is likely to query in the BOM or the
   pick-and-place files? The resistors have values and sizes but no maker part numbers.
9. **Autorouted layout quality.** Grounding and return paths, the switching loops of the two bucks and the
   charger, the analog lines from the TGS2620 to the ADS1115, and the USB data pair (autorouted, not drawn as a
   matched pair), which now also runs through 100–150 mm of plain, untwisted lead wire (USB 2.0 full speed only:
   the ESP32-S3's native USB). On both buck regulators the input capacitor
   now connects to the input pin and to the ground pin with copper on the top layer (added 3 Dec). To make
   room at the 5 V regulator, the +5 V track that ran between the capacitor and the ground pin now hops to
   the bottom layer for 2.7 mm through two 0.6/0.3 mm vias. That track is the regulator's feedback sense and
   also carries up to about 0.6 A to the 3.3 V regulator. Please check the hop.
10. **The tail board and the lead** (`4_tail_USB_board/`). USB4105 footprint and shell tabs, ESD placement, the 0.6 mm
   VBUS/GND tracks, and whether 2 × 26 AWG wires each for VBUS and GND over 150 mm are enough for the charger's 3 A input
   (voltage drop at the charger, and the CC sense reading through the lead). There is now ESD protection at both ends
   (U1 on the tail board, U2 on the main board); is the one on the main board still worth keeping?

`3_design_notes/RISKS.txt` lists everything we already know about. Please add anything you would change before
ordering, and mark each finding as **must fix before order**, **should fix**, or **fine for this first build**.
