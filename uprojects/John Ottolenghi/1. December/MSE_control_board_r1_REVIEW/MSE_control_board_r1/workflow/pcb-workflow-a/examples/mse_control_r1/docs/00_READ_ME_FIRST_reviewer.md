# MSE4 robot control board, rev 1: notes for the reviewer (3 Dec 2026)

Thank you for reviewing this board. It has **not been ordered yet**. We'd like your review before we send it to
PCBWay for 2 fully assembled boards.

## What the board does
This is the main board of a small 4-wheel indoor robot (12 V LiFePO4 battery, 4S).

**Power and protection**
- XT60 battery input with a 20 A fuse.
- Main switch: LTC4368-1 driving back-to-back CSD18510Q5B MOSFETs, with under/over-voltage cut-off and a 25 A
  electronic breaker.
- Battery gauge: INA226 on a 1 mΩ low-side shunt.
- Dock charging input: LM74700 ideal diode with a DMT6007LFG MOSFET.

**Motors and power rails**
- 4 × DRV8874 motor drivers, current limit about 2 A.
- Pololu D36V50F5 (5 V) and S13V25F12 (12 V) modules. These are hand-soldered and NOT fitted by the assembler.
- Fused/PTC 5 V and 12 V outputs: Jetson, USB hub, LiDAR, fan, glow, IR.

**Controller and I/O**
- Raspberry Pi Pico (SC0915), soldered flat as a castellated module, USB-C with USBLC6 ESD protection.
- Soft-latch on/off from a big pushbutton: TPS70933 always-on 3.3 V, 74LVC2G17, 74LVC1G74.
- Encoder buffers: 74LVC14A. 5 V low-side output buffers: 74AHCT125.
- SEN66 air-quality sensor on JST GH. WAGO 2601 lever terminals for the wiring.

**Board**
- 120 × 90 mm, 4 layers: F.Cu, In1 = solid GND, In2 = VSYS plane, B.Cu.
- 1.6 mm FR-4, 1 oz copper, ENIG.
- Parts on both sides: 129 on the top, 58 small parts on the bottom.

## How it was made (please keep this in mind)
The design was drawn with an AI assistant (Claude) as design-as-code: a Python script generated the schematic and the
board in **KiCad 10.0**.
- Power copper was drawn by hand in the script.
- Signals were autorouted with Freerouting.
- Two leftover signals were finished by a small maze-router script (see RISKS item 10).

Every chip pin was checked against its datasheet (`3_design_notes/design_review_datasheet_check.md`), but **no human
engineer has reviewed it**. That is why we're asking you.

KiCad results:
- ERC: 0 errors.
- DRC: 0 errors, 0 unconnected, 0 schematic-parity differences.
- 16 cosmetic warnings (silkscreen at the board edge, plus one short stub inside a wide track).

## Folders
| Folder | What |
|---|---|
| `1_KiCad_project/` | Open `mse_control.kicad_pro` in **KiCad 10**. The custom symbols (`mse.kicad_sym`) and footprints (`mse.pretty`) are included. The other libraries are the stock KiCad 10 libraries. |
| `2_fab_package/` | Exactly what goes to PCBWay: gerbers + drill, BOM with MPNs, pick-and-place (top/bottom), schematic PDF, assembly drawing, assembler README. |
| `3_design_notes/` | Datasheet check log, risk list, power-up test plan, status notes, the original requirements, labelled pictures, and the list of datasheets used. |

## Where a second pair of eyes helps most
1. **Main power path and protection.** LTC4368-1 set-points (UV 9.03/9.48 V, OV 16.66 V), the sense resistor
   Kelvin connection, MOSFET SOA at turn-on into the bulk caps, and the reverse-battery behaviour.
2. **The soft on/off latch** (TPS70933 + 74LVC2G17 + 74LVC1G74). It's our own circuit with no reference design.
   We found and fixed a power-up race (C14 now goes to +3V3_AO). Does it always start OFF, and turn on/off cleanly?
3. **Custom footprints** in `mse.pretty`, built from the makers' drawings: Pololu module hole patterns,
   CSD18510Q5B, DMT6007LFG, DRV8874 PWP0016J with thermal vias, and Bourns MF-LSMF 2920.
4. **Current capacity.** Battery path about 16 A continuous (20 A fuse; the robot draws about 5 A, peaks 12–14 A).
   Motor outputs are 0.45–1.0 mm wide on 1 oz copper. Via counts into the planes.
5. **Layout quality.** Grounding and return paths, the two maze-routed signals with short hops on the In2 power
   plane, and the DRV8874 thermal design.
6. **Connector pin-outs and polarity.** XT60, WAGO terminals, Molex PicoBlade encoders, JST GH SEN66, USB-C.
7. **Manufacturability.** Two-sided assembly, paste on the Pico castellations, BOM parts in stock, anything PCBWay
   is likely to query.

`3_design_notes/RISKS.txt` lists everything we already know about. Please add anything you would change before
ordering, and mark each item **must fix before order** / **should fix** / **fine for rev 1**.
