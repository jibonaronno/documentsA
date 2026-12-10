# MSE control board r1 — section-by-section datasheet check

Two passes per section: pass 1 while drawing the circuit, pass 2 against the PDF before layout (2 Dec 2026).
"✓" = checked against the maker's PDF in `datasheets/`. Issues found and fixed are listed per section.

## 1. Battery input — XT60PW-M, Keystone 3568 + 20 A mini blade, SMBJ20CA, WSK2512 1 mΩ (low side)
- XT60PW-M holes 2 × Ø2.7 on 7.2 mm, slots 13.5 mm apart 6 mm behind ✓ (AMASS spec V1.2 p2). Polarity: KiCad footprint marks pad 1 "−", pad 2 "+". AMASS drawing has no +/− → **check with a meter before the first battery plug-in** (test plan step 0). A wrong lead is not destructive (see reverse-battery below).
- Keystone 3568: 4 holes Ø1.60 on 9.92 × 3.40 mm ✓ (drawing 3568 rev C).
- WSK2512 1–4.9 mΩ land pattern = KiCad R_Shunt_..._T2.21mm ✓; KiCad pads 1/4 = current, 2/3 = Kelvin sense.
  **Fixed:** first draft had sense and current pads swapped on R1 and R2 (caught by comparing symbol pin roles to the footprint).
- 1 mΩ at 20 A = 0.4 W (rated 1 W) ✓.
- Reverse battery: everything before the switch survives −14.6 V: SMBJ20CA is bidirectional, INA226 sits on the minus side (inputs stay ≈ 0 V), always-on LDO behind BAT54 + 1 k, LTC4368 VIN rated −40 V, LM74700 anode rated −65 V, cathode−anode ≥ −5 V (body diode clamps to −0.7 V), dock TVS bidirectional.

## 2. Main switch — LTC4368IMS-1 + 2 × CSD18510Q5B + WSK2512 2 mΩ
- Pinout MS10: 1 VIN, 2 UV, 3 OV, 4 RETRY, 5 GND, 6 /SHDN, 7 /FAULT, 8 VOUT, 9 SENSE, 10 GATE ✓ (Rev C p2).
- Topology = Figure 2: M1 drain at VIN, common sources, M2 drain → SENSE → RSENSE → VOUT; GATE straight to both gates;
  RGATE 22 k + CGATE in series to GND ✓ (p10, figure rendered and read).
- UV/OV divider (datasheet 3-step procedure, VOS 3 mV): R3 5.1 M, R4 137 k, R5 162 k → UV off 9.03 V / on 9.48 V, OV off 16.66 V / on 15.83 V ✓ (thresholds 500 mV ± 7.5 mV, 25 mV hysteresis, p4). Divider drain 2.7 µA.
- Breaker: 50 mV (40–60) / 2 mΩ = 25 A (20–30 A) forward; −1 version −50 mV (−42…−58) → regen current allowed back to the battery up to ~25 A ✓ (p3, p14).
- RETRY 0.22 µF → 31 × 5.5 ms/nF × 220 nF = 1.2 s auto-retry ✓ (p13). RETRY abs max 5 V → 16 V cap ✓.
- Inrush = COUT × 35 µA / 47 nF ≈ 0.5 A with ~700 µF ✓ (p13). M1 dissipates ½CV² ≈ 0.07 J over ~20 ms: far inside a 40 V / 0.79 mΩ part's SOA.
- Gate drive 7.2–13.1 V (p4); CSD18510Q5B VGS max ±20 V, RDS(on) 1.2 mΩ @ 4.5 V ✓ (SLPS632 p1). Pinout 1-3 S, 4 G, 5-8 D ✓ (label positions extracted from the PDF figure).
- CSD18510Q5B footprint from TI 7.2 land pattern + 7.3 stencil ✓.
- /SHDN threshold 0.4–1.2 V, 3.3 V drive ✓; /FAULT open drain to 3.3 V via 100 k ✓.
- SENSE/VOUT tied only to R2's Kelvin pads ✓ (layout rule p18). TVS SMBJ18A on VSYS (stand-off 18 V, above the 16.66 V OV).
- Note: S13V25F12 input is rated 22 V; SMBJ18A clamps at up to 29 V during a big surge — only a risk on a large transient.

## 3. Soft on/off — TPS70933, 74LVC2G17, 74LVC1G74, 2N7002, BAT54
- TPS709 base version DBV: 1 IN, 2 GND, 3 EN, 4 NC, 5 OUT ✓ (SBVS186H table 5-1). EN may float (= on), EN max 6.5 V → left open ✓.
  VIN abs max 32 V ✓. **Fixed:** output cap 2.2 µF → 4.7 µF (needs ≥ 2.0 µF *effective*, 8.1.1).
- 74LVC1G74 DCU: 1 CLK, 2 D, 3 /Q, 4 GND, 5 Q, 6 /CLR, 7 /PRE, 8 VCC ✓ (SCES794G p4). /PRE + /CLR both low → Q = H (function table).
- 74LVC2G17: 1 1A, 2 GND, 3 2A, 4 2Y, 5 VCC, 6 1Y ✓ (SCES381O). Schmitt inputs take the slow RC edges.
- 2N7002 (Nexperia): 1 G, 2 S, 3 D ✓. BAT54 (Diodes): 1 A, 3 K, 2 NC ✓ (DS11005 top view, rendered).
- **Fixed in the 3 Dec re-check:** C14 (button debounce) now goes to +3V3_AO, not GND. With C14 to GND both /PRE and
  /CLR start low at battery connect (time constants 0.11 s vs 0.10 s) and '1G74 gives Q = H when both are low, so the
  latch came up ON in 162 of 243 tolerance cases (`latch_sim.py`). With C14 to the rail /PRE is never asserted during
  power-up: ON in 0 of 243 cases, Q never high.
- Behaviour: battery connect → /CLR held low ~0.1 s → starts OFF. Button → /PRE → ON. Pico GP13 high → OFF. FORCE-ON jumper JP1.
  If the battery drops below 9 V the switch opens but the latch stays set, so the robot turns itself back on when the
  voltage recovers (e.g. on the dock). Off-current ≈ 10–20 µA.
- Not a maker reference circuit (as the handoff said) → first item in the power-up test plan.

## 4. Dock input — LM74700-Q1 + DMT6007LFG
- Pinout DBV: 1 VCAP, 2 GND, 3 EN, 4 CATHODE, 5 GATE, 6 ANODE ✓ (SNOSD17G table 5-1). MOSFET source = anode side ✓.
- Datasheet example uses exactly DMT6007LFG ✓ (10.1.1.2.2). VCAP 0.1 µF ≥ 10 × Ciss (2.09 nF) ✓; CIN ≥ 22 nF, COUT ≥ 100 nF ✓.
- EN tied to ANODE (always on when docked) ✓ (EN abs max 65 V). TVS SMBJ20CA bidirectional ✓ (10.1.1.3 recommends bidirectional).
- DMT6007LFG pinout 1-3 S, 4 G, 5-8 D ✓ (DS37335 p1 bottom view, rendered); footprint from its suggested pad layout ✓.
- 5 A × 6.5 mΩ = 33 mV forward drop, inside the 20–50 mV regulation window ✓.

## 5. Rails — Pololu D36V50F5 + S13V25F12 modules, fuses
- Hole positions from Pololu drill DXFs (reg24d, reg29b); pin names from Pololu's labelled photos and the product page ✓.
  D36: rows at 0.05 / 0.15 in, columns VOUT, GND, GND, VIN, VRP, EN(outer)/PG(inner). S13: EN, VIN, GND, GND, VOUT (+ 3.5 mm row).
- D36V50F5 VIN 4.5–50 V, S13V25F12 VIN 2.8–22 V, EN open = on ✓. PG open drain → 10 k to 3.3 V → TCA9534 P1.
- Nano2 OMNI-BLOK 154: pads 4.24 × 3.81, 10.62 overall ✓ (Littelfuse 154 p2). 0154005.DRT (5 A slow), 0154008.DR (8 A fast) are in its ordering table ✓.
- Bourns MF-LSMF: 300/24X 3 A/24 V, 200/24X 2 A/24 V, 050X 0.5 A/60 V ✓; footprint from Bourns' pad layout (2.0 × 5.3, gap 4.6) ✓.

## 6. Pico + USB-C
- Pico pinout from datasheet fig. 2 ✓; TP1 GND, TP2 USB DM, TP3 USB DP ✓ (sec 2.1). KiCad pad positions match fig. 5 exactly ✓.
  TP2 / TP3 identity taken from the official KiCad footprint labels (which match fig. 5 positions); Brett confirmed 2 Dec this is enough.
- VSYS via B340A Schottky (fig. 16 method) → ~4.6 V ✓ (VSYS 1.8–5.5 V). 3V3 OUT load < 300 mA ✓.
- USB-C: 5.1 k on CC1/CC2, USBLC6-2SC6 (1/6 I/O1, 2 GND, 3/4 I/O2, 5 VBUS) ✓. USB-C VBUS not connected to the Pico (DNP R25).

## 7. Motors — 4 × DRV8874
- Pin table ✓ (SLVSF66A p3). PMODE high = PWM (IN/IN) mode ✓ (table 4). IMODE GND = fixed off-time, auto-retry, nFAULT on faults only ✓ (table 6).
- ITRIP = 3.3 V / (3.65 k × 450 µA/A) = 2.0 A ✓ (eq. 3; VREF max 3.6 V ✓).
- CVCP 100 nF VCP–VM, CFLY 22 nF CPH–CPL (50 V parts), 0.1 µF + 10 µF + 100 µF on VM ✓ (table 1). nFAULT 10 k pull-up (≤ 5 mA) ✓.
- PWP0016J footprint from the datasheet example board layout: 1.5 × 0.45 pads on 5.8 mm, mask opening 2.46 × 3.55, 12 vias ✓.
  (KiCad's closest library footprint had a different mask opening.)

## 8. Encoders — 74LVC14A
- Pinout ✓ (SCAS285AC table 5-1). "Inputs accept voltages to 5.5 V" ✓; Schmitt inputs tolerate slow open-collector edges.
  **Changed from the plan:** a 74LVC245 has no Schmitt inputs and needs fast edges (≤ 10 ns/V) — wrong for 270 mm cables.

## 9. Low-side outputs — 74AHCT125 + DMT6007LFG
- 74AHCT125 pinout ✓ (SCLS264R table 4-1). TTL inputs accept 3.3 V; 5 V output gives the MOSFET its specified 4.5 V+ gate drive.
- DMT6007LFG 8.5 mΩ max @ 4.5 V ✓. Firmware: PWM ≤ 2 kHz (keeps switching loss small with the 19 nC gate charge).

## 10. Expander, battery monitor, air sensor
- TCA9534 pinout ✓, A0–A2 GND → 0x20. INA226 pinout ✓, A1 = A0 = GND → 0x40 ✓ (table 6-2); 10 Ω + 100 nF input filter ✓.
- SEN66 pins 1 VDD, 2 GND, 3 SDA, 4 SCL, 5 GND, 6 VDD ✓ (SEN6x v1.0 table 17); 3.15–3.6 V, peak 190 mA → AP2112K-3.3 ✓; 10 k pull-ups ✓.
- JST GH SM06B-GHS-TB land pattern ✓ (JST GH p2: 0.6 × 1.7 pads, 1.25 pitch, 1.0 × 2.7 mounting pads).
  **Fixed in the 3 Dec re-check:** the socket had been turned so its solder tails were at the board edge (opening into
  the board). Signal tails are the footprint's −y side, opening = +y; now rot 180 → opening at the front edge.

## 11. Connectors — WAGO 2601-1102 / 1105, Molex PicoBlade
- WAGO: 2 holes per pole, 5 mm apart, Ø1.2, 3.5 mm pitch ✓ (WAGO 2601-1103 data sheet). 17.5 A IEC / 10–15 A UL, 26–14 AWG ✓.
  **Fixed:** wire-entry side. WAGO's side elevation (14.5 mm body, pins 4.15 mm from the BACK face, lever overhanging the
  entry face) shows the entry is the footprint's +y face — all 12 terminals were turned 180° so the wires go in at the board edge.
- Molex PicoBlade 53047-0410: KiCad official library footprint (Brett accepted 2 Dec; Molex drawing optional).
  **Encoder pin order still assumed** (1 GND, 2 A, 3 B, 4 VCC) — needs Brett's photo of the board-end plug.
  Wire colours (motor encoder board): black GND, yellow C1/A, green C2/B, blue VCC; motor red M+, white M-.

## 12. Power copper (3 Dec re-check)
- VSYS: all switched current entered the In2 plane through 3 vias (≈ 7 A). Now 11 × 0.8/0.4 vias + 3.4 mm copper both sides.
- GND return at the shunt: 3 → 6 vias (+ top/bottom pour). Battery − : 2 → 4 vias. Glow / IR PTC inputs: +3 vias each.
- `audit_power.py` lists, for every high-current pad, the track + via capacity against the current it carries.
