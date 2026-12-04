# HANDOFF — MSE4 robot control board (PCB) → new Claude Code chat (3 Dec 2026)

(Saved to disk 2 Dec 2026 by the Claude Code chat from Brett's paste. The other three docs
— decisions-log, design-notes, plan — were NOT found on this computer or in Google Drive.)

Brett is moving the PCB design out of the long MSE robot cloud chat into a dedicated Claude Code chat. **This file is the single source of truth for the CURRENT design.** Where it disagrees with `control-board-plan.md` or `control-board-design-notes.md` (older, partly superseded), this file and `control-board-decisions-log.md` win. Read those three for background, datasheet values and sources.

## Status in one line
Planning is finished (parts, connections, power architecture). **No design files exist yet** — no schematic, no layout. Nothing has been ordered.

## How Brett wants to work
- Dyslexic: short, simple, step-by-step replies. Decisive, with honest caveats. One question at a time. Explain like he's 15.
- "Don't make mistakes — we need the MSE PCB perfect." No outside engineer: "you are my engineer." So: datasheet reference circuits only, check every section twice against the datasheet PDF, ERC + DRC at zero, and never call it finished until it is.
- Never guess a dimension or a pin order — read the maker's drawing or ask him to measure/photograph.
- Don't comment on price unless asked. Nothing is ordered without his OK.
- Least work for his team: PCBWay fits everything it can; the board accepts his existing cables as they are.
- Be honest about progress. Say what is done and what is still open at the end of every session, and save the design source somewhere durable each session.

## The robot (context)
MSE4 indoor robot: Jetson Orin Nano, 4 × GM37-520 mecanum motors (12 V, 110 rpm, 1:90, 12 PPR AB encoders), 12.8 V LiFePO4 battery (10–14.6 V; 5 Ah now, 20 Ah production), 3D-printed case, self-charging floor dock (14.6 V 5 A charger on two contact pads). The board replaces: Arduino Uno + motor shield, relay, MOSFET boards, Pololu #2812 switch, fuse block, two converters and the Dupont jumpers.

## Board architecture (current)
| Block | Decision |
|---|---|
| Battery in | XT60PW-M → on-board 20 A mini-blade fuse (holder) → shunt → main switch |
| Main switch + reverse-battery protection | **ADI LTC4368IMS-1#PBF** (MSOP-10) + 2 × **CSD18510Q5B** back-to-back (common source) + 2 mΩ sense resistor. The "-1" version lets motor braking current flow back to the battery. CGATE ~47 nF to GND via RGATE 22 k (inrush ~1 A into ~1300 µF). RETRY cap 0.22 µF (auto-retry). UV ≈ 9.0 V off, OV ≈ 16.7 V off (divider 5.1 M / 137 k / 162 k — recompute and verify). TVS SMBJ20CA at the input, SMBJ18A after the switch. |
| Soft on/off | Built into the board, **no Pololu #2812 and no backup pads for it.** Flip-flop (74LVC1G74 class) on an always-on low-current 3.3 V LDO: button press sets it (on); the Pico clears it after telling the Jetson to shut down (off). Its output drives LTC4368 SHDN. Must stay on through Pico reset/flashing. Keep one **FORCE-ON service jumper**. Not a datasheet circuit → simulate/reason it carefully and put it first in the bench test. |
| 5 V rail | **Pololu D36V50F5 (#4091) module, soldered on with header pins** (solder BOTH pins of each VIN/VOUT/GND pair: 3 A per pin). Feeds USB hub output (5 A fuse), Pico VSYS (via Schottky), encoders, fan 5 V option. |
| 12 V rail | **Pololu S13V25F12 (#4984) module, soldered on** — LiDAR only (12 V ~1.1 A, 2 A PTC). |
| Jetson | Straight from the switched battery rail (Jetson dev kit accepts 9–20 V), 5 A fuse. |
| Glow LEDs, IR board, fan, button ring LED | Low-side MOSFET PWM from the switched battery rail, 3 A each (PTC fused); firmware scales duty by battery voltage so they behave like 12 V. Fan has a 5 V / battery select link. Schottky across the fan output. |
| Motors ×4 | **DRV8874PWPR** (HTSSOP-16 PowerPAD; drop-in alternates DRV8876PWPR / TB67H453FNG with a different IPROPI resistor), 2 A current limit (RIPROPI 3.65 k at VREF 3.3 V), IN/IN PWM mode, shared nSLEEP, wired-OR nFAULT. Run from the switched battery rail; firmware caps duty so motors see ≤ 12 V average. |
| Encoders ×4 | Powered from 5 V (as today) through a 5 V-tolerant buffer into the Pico (Pico pins are NOT 5 V tolerant). |
| Controller | **Raspberry Pi Pico (SC0915)** as an SMT castellated module placed by PCBWay. USB to the Jetson through a board **USB-C** wired to the Pico's underside test pads TP1 GND / TP2 D− / TP3 D+ (CC1/CC2 5.1 k, USBLC6-2SC6 ESD). Keep the Pico's own micro-USB reachable at a board edge as a fallback. |
| Spare pins / status | TCA9534 I2C expander (the Pico has no spare pins). |
| Battery monitor | INA226 + 1 mΩ Kelvin shunt, placed so charge current from the dock is counted. |
| Dock charge input | 8 A fuse → LM74700 ideal-diode controller + DMT6007LFG → battery side of the main switch; divider to a Pico ADC pin for "docked" sensing; TVS. |
| Air sensor | Sensirion SEN66 on a JST GH 6-pin (SM06B-GHS-TB), own 3.3 V LDO (AP2112K-3.3), 10 k I2C pull-ups. |
| Safety nets | Test point on every rail, 0-ohm links between sections, FORCE-ON jumper, fuse on every output. |

## Pico pin map (planned)
GP0–7 motor IN1/IN2 ×4 (PWM slices 0–3) · GP8 glow LED PWM · GP9 nSLEEP · GP10 fan PWM · GP11 nFAULT · GP12 IR PWM · GP13 power-off signal to the latch · GP14/15, 16/17, 18/19, 26/27 encoders (adjacent pairs, PIO) · GP20/21 I2C0 · GP22 button sense · GP28 dock sense (ADC). Button ring LED and other slow signals → expander. Firmware later: arduino-pico core, PIO quadrature.

## Connectors (all confirmed with Brett)
All of Brett's device cables end in **bare wire** today → every power output is a **tool-free lever terminal** (WAGO 2601 class, 2-way unless noted).
| Connection | Connector | Notes |
|---|---|---|
| Battery | XT60PW-M | Battery has 6.3 mm spade tabs; lead = 12 AWG + female spades + XT60 female; keep a 20 A inline fuse at the battery |
| Dock pads | 2-way lever | 16 AWG silicone, 8 A fuse |
| Jetson power | 2-way lever | His lead ends in a 5.5 × 2.5 mm barrel plug (confirmed) |
| USB hub power | 2-way lever | 5 V, 5 A |
| LiDAR | 2-way lever | 12 V, 2 A |
| Glow rings | 2-way lever | 12 V LED modules, dimmable |
| IR board | 2-way lever | 12 V, switchable |
| Fan | 2-way lever | 5 V or battery (link), PWM |
| Power button | 5-way lever, silk **C · NO · NC · LED+ · LED−** | APIELE 16 mm momentary, 12 V ring LED. Wire colours: green C, blue NO, yellow NC, red LED+, black LED− |
| Motors ×4 | 2-way lever (red M+, white M−) + 4-pin **Molex PicoBlade 53047-0410** | Encoder plug order from the motor board: GND black, C1/A yellow, C2/B green, VCC blue — confirm the pin order at the board-end plug before fixing the socket pinout. Plug is PicoBlade-compatible (no latch, ~7 mm wide); not test-fitted (accepted risk — worst case re-terminate 4 cables) |
| Air sensor | JST GH 6-pin | pins 1 VDD, 2 GND, 3 SDA, 4 SCL |
| Jetson data | USB-C | on the edge facing the Jetson's ports |

## Mechanical
- Target about 100 × 80 mm, **≤ 40 mm tall including plugs**, 4 × M3 mounting holes; 65 mm clear above the mounting plate.
- Sits in the middle of "plate A" (new printed chassis top), between the two motor-wire slots, under the Jetson. Motor order: M1 front-left, M2 rear-left, M3 rear-right, M4 front-right. Encoder cords 270 mm.
- Board spec: 4 layers, 1.6 mm, ENIG, heavier copper for power paths (PCBWay 30 Nov: 2 oz outer cost much more than 1 oz — decide with real current/trace-width numbers).
- Final outline + hole positions must be given to the case-CAD chat.

## Verified vs NOT verified
Verified from datasheets/pages (details in the design notes + decisions log): LTC4368 pin table and front-page circuit topology; LM74502 rejected; DRV8874 pin table and current-limit formula; Jetson jack 5.5 × 2.5 mm, 9–20 V; L2 LiDAR "12 V 1 A"; Pololu module sizes, pin names, EN/PG behaviour, reverse protection.
**NOT verified yet — do these before layout:**
1. Pololu module **pin order and hole coordinates** — only in Pololu's drawing files (URLs in the decisions log). Brett has not yet OK'd downloading them in the old chat; ask him.
2. Pico TP1–TP3 pad coordinates and the castellated footprint (Raspberry Pi Pico datasheet / official KiCad files).
3. Pin tables of 74LVC1G74 (or the part chosen), the always-on LDO, the encoder buffer, CSD18510Q5B, DMT6007LFG, INA226, LM74700, TCA9534 — against the PDFs, not memory.
4. LTC4368 UV/OV divider math, CGATE/inrush vs MOSFET safe operating area, sense-resistor power.
5. LM74700 circuit for the dock input.
6. Lever-terminal part: the KiCad 7 library has WAGO 236/804 footprints, not 2601 → pick a part with a trustworthy footprint or build one from the maker's drawing.
7. Stock of every part again at order time. On 30 Nov / 2 Dec: DRV8874, INA228, TPS552892 were 0 at DigiKey/Mouser but in stock at LCSC; LTC4368IMS-1 169 at DigiKey; avoid brokers. Tell PCBWay: authorized distributors or LCSC only, no substitutes without approval.

## Work order
1. Circuit (schematic) + electrical rule check + full BOM with manufacturer part numbers.
2. Custom footprints (Pico with TP pads, the two Pololu modules, lever terminals).
3. Layout (power copper sized for 20 A battery path, thermal vias under the drivers), DRC at zero.
4. Two-pass review of every section against its datasheet; show Brett a labelled board picture + a short risk list.
5. PCBWay package (below) + a written first power-up test plan (bench supply with a low current limit first, battery last).
6. Brett's OK → he orders. **First order: 5 bare boards (PCBWay minimum), only 1 assembled.**

## Deliverable Brett asked for
Folder `Downloads\MSE PCB r1\` on his computer: gerbers as a zip · BOM (CSV) with manufacturer part numbers · pick-and-place (centroid) file for both sides · schematic PDF · README with board size, layer count, thickness, copper weight, finish, parts to leave unfitted (the two Pololu modules are hand-soldered by Brett's team), and assembly notes. Tell him when it is there; if it isn't finished, tell him what is still open.

## Parts Brett must get (not from PCBWay)
From Pololu (his contact there is Jan; Pololu is in Las Vegas, Brett is in Henderson): **D36V50F5 (#4091)** and **S13V25F12 (#4984)**, with their header pins. Needed when the board arrives, not before ordering. The two boards Jan already gave him are #2812 power switches — not used on this board.
(2 Dec 2026: Gmail draft to jan@pololu.com written, NOT sent — Brett sends it.)

## Tooling notes
The old chat used KiCad 7.0.11 (`kicad-cli`, `pcbnew` Python) and planned to write the circuit as code (SKiDL) because several parts have no library symbol (LTC4368, DRV8874, Pico, Pololu modules). Brett has KiCad on his laptop to view results. Use whatever toolchain gives the most checkable result; keep the source files with the deliverables.
(2 Dec 2026: this computer has KiCad 10.0.8 at %LOCALAPPDATA%\Programs\KiCad\10.0 and the proven Sniffi
pipeline — design.py → gen_sch.py → gen_pcb.py → Freerouting → DRC → make_fab.sh. The MSE board reuses it in
MSE_Robot\pcb\control_r1\. KiCad 10 already ships RaspberryPi_Pico_SMD (with TP1–TP6) and WAGO 2601-3102/-3105.)
