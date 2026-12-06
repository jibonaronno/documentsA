# Sniffi main board r3 -> JLCPCB rework plan

Work copy: `1_KiCad_project/` (renamed from `1_KiCad_project_jlc/` on 2026-12-06; the original r3 folder was deleted by the user).
Started 2026-12-06. Tools: KiCad 10.0.7 `kicad-cli` + `pcbnew` Python (found in `C:\Program Files\KiCad\10.0\bin`).

## Who does what
| Claude | You |
|---|---|
| JLC rules in board setup, net classes, `.kicad_dru` | Hand routing in pcbnew |
| Strip tracks/vias, keep parts and planes | Decide anything about placement or routing style |
| Per-step routing worklist (which parts, which pins, width, layer) | Tell me "done step N" |
| DRC after every step, report what is left | Review / approve each gate |

## Findings on the original board (measured 2026-12-06)
Own DRC: 0 errors, 9 silkscreen warnings. It is clean only against its own rules; against JLC:

| # | Issue | Count | JLC impact |
|---|---|---|---|
| F1 | **Vias placed inside SMD pads** (open, tented 0.6/0.3 vias) | 138 pads | Solder wicks down the via → starved/open joints, tombstones. JLC only accepts via-in-pad with paid epoxy fill + cap (POFV). **Must fix.** |
| F2 | J12 PTH pads 0.65 drill / 1.0 pad = 0.175 mm ring | 6 pads | Below JLC recommended PTH ring (≥0.25 mm). Enlarge pad to ≥1.2 mm. |
| F3 | Schematic has `Manufacturer`/`MPN` but no `LCSC` part number field | 159 symbols | JLC assembly needs LCSC numbers in BOM. |
| F4 | 30 parts on bottom side + 8 THT on top | — | JLC PCBA two-sided = second setup/stencil + THT hand solder fee. Decide: keep or move to top. |
| F5 | Design was made for PCBWay; no JLC stackup set | — | Set JLC04161H-7628 (1.6 mm, 4L) in board setup. |
| F6 | Silkscreen: 5 at edge, 2 over copper, 2 overlapping | 9 | Fix before release. |
| F7 | Fab package (`2_fab_package`) is PCBWay format | — | Regenerate for JLC at the end (BOM + CPL format). |

Existing geometry that is already OK for JLC 4-layer: tracks ≥0.15 mm, vias 0.6/0.3 and 0.8/0.4, copper-edge 0.3 mm.

## JLC rule table (proposed, conservative, to be approved)
| Rule | Value | JLC 4L limit |
|---|---|---|
| Min track / clearance | 0.15 / 0.15 mm | 0.09 / 0.09 |
| Default signal track | 0.2 mm | |
| Via | 0.6 / 0.3 mm (min 0.5 / 0.3) | 0.25/0.15 (0.3+ drill standard price) |
| Min via annular ring | 0.15 mm | 0.075 |
| PTH annular ring | ≥ 0.25 mm | 0.15 (0.25 rec.) |
| Hole to hole | 0.5 mm | 0.5 |
| Hole to copper | 0.25 mm | 0.2 |
| Copper to board edge | 0.3 mm | 0.3 |
| Silk text min | 0.8 mm h / 0.15 mm stroke | 1.0/0.15 rec. |
| Silk to pad | 0.15 mm | |
| **Via in SMD pad** | **not allowed** (custom DRC rule) | |
| Via to SMD pad edge | ≥ 0.2 mm | |
| Net classes | keep Default 0.2, P3 0.3, Vbat 0.4, Pwr 0.5, Heater 1.2 (heavy paths 1.5–2.0 by hand) | |

## Phases
| Phase | What | Owner | Status |
|---|---|---|---|
| 0 | Intake | You | done |
| 1 | Schematic: add `LCSC` field + fill LCSC numbers for JLC PCBA | Claude | done, 6 lines need user |
| 2 | Apply JLC rules (`.kicad_pro` minimums + `sniffi_main.kicad_dru`) | Claude | done |
| 3 | Strip only bad copper (vias in/near SMD pads, close via pairs, stubs left behind) | Claude | done |
| 4 | Routing step 1: power + plane dog-bones (VBAT, +5V, +6V, VBUS, GND islands, heater/charger) | You | **needs-user** |
| 5 | Routing step 2: ESP32 U5 signals | You | todo |
| 6 | Routing step 3: I²C, sensors, analog, misc | You | todo |
| 7 | Silkscreen fixes (33 text size, 13 silk clearance) | Claude | done |
| 8 | Final DRC 0 errors, JLC BOM/CPL/gerbers, stackup JLC04161H-7628 note | Claude | todo |

## Decisions
- 2026-12-06: Strip only bad copper (keep the rest of the autorouted copper and all zones).
- 2026-12-06: JLC does PCB + PCBA. Bottom-side parts stay on bottom (two-sided assembly).
- 2026-12-06: Rule table approved. J12 (1.27 mm header) exempt from the 0.25 mm PTH ring rule; its 0.175 mm ring meets JLC hard minimum 0.15 mm.

- 2026-12-06: User asked to try an autorouter for the 92 unconnected items (exception to hand routing).
  Freerouting CLI and KiCadRoutingTools Rust module both blocked by Windows Smart App Control. User chose to
  turn Smart App Control off themselves. Then: KiCadRoutingTools `route.py` with
  `--same-net-pad-clearance 0.2 --via-size 0.6 --via-drill 0.3 --hole-to-hole-clearance 0.5 --escalation off --strict-sizes`.
  Prep done: backup `board_p4_before_autoroute.kicad_pcb`; `progress/autoroute/input_locked.kicad_pcb` = board with all
  existing copper locked (673 items locked by Claude, UUIDs in `locked_by_claude.txt`, to unlock after import).

## Phase 4 autoroute result (2026-12-06)
- KiCadRoutingTools v0.24.3, F.Cu/B.Cu only, flags above. Run log `progress/autoroute/route.log`.
- All 776 original tracks/vias kept unchanged, footprints and zones unchanged; 673 temp locks removed again.
- Router vias closer than 0.2 mm to *other-net* SMD pads (5) removed by Claude, plus the router stubs left dangling
  (script `progress/autoroute/fix.py`, only touches router-added copper). Net added: 1911 tracks, 218 vias.
- `sniffi_main.kicad_pcb` = routed board (copy `board_p4_autorouted.kicad_pcb`; pre-route `board_p4_before_autoroute.kicad_pcb`).
- DRC (`progress/drc_p4_autorouted.rpt`): **0 copper errors, 0 via-in-pad, 0 parity. 14 unconnected** (was 92).
  46 silkscreen warnings unchanged (Phase 7).
- **Review needed (user):** VBUS was autorouted at 0.2 mm (~208 mm, Default class) but needs 0.5 mm for 3 A;
  PMID 1.7 mm at 0.2 mm; a few plane-tap stubs at 0.2 mm on VBAT/+5V. Autorouted USB_DP/DM not routed as a pair.
- Still unconnected (hand route): CELL_MID R13.2; VBUS U1.23; COL_P R37.1; SCL1 to R28.2; SDA0 (3 gaps around U5/U7);
  CC1_SNS U5.6 and R5.2; CHG_CBSET U1.10; COL_EN R36.1 to U5.17; INA_ALERT (43.9,18.3) to (54.7,22.6);
  GND zones F.Cu top vs In1/B.Cu not joined (2 items, stitching vias).

## Phase 2-3 result (2026-12-06)
- Backups: `board_p2_rules_before_strip.kicad_pcb` (JLC rules, original copper), `board_p3_stripped.kicad_pcb` (after strip).
- Removed: 182 vias (all vias inside or < 0.2 mm from an SMD pad, plus one via of each too-close hole pair), then the
  tracks they left dangling (iterated with DRC until no dangling track/via). Vias 266 -> 53. Heavy 1.5/2.0 mm paths kept.
- DRC now: **0 copper errors, 0 vias in pads, 0 parity issues. 92 unconnected** (your routing work).
  Remaining warnings are silkscreen only (Phase 7). Reports in `progress/`.

## How to route (rules for every step)
- **Never put a via on a pad.** Use a dog-bone: short track out of the pad, via with ≥ 0.2 mm gap to the pad edge (DRC flags it otherwise).
- Plane connections: GND pad → via to In1 (GND plane). VBAT pad → via to In2 (VBAT plane). One via per pad, 0.6/0.3; two for caps at regulator/charger power pins.
- Widths come from net class (press `W` / use "Use net class width"): Default 0.2, P3 0.3, Vbat 0.4, Pwr 0.5, Heater 1.2.
- Hole-to-hole ≥ 0.5 mm between vias.
- After each step: save, tell Claude "step N done"; Claude runs DRC and gives you the next list.

## Routing step 1 (Phase 4): power and plane hookups
| # | Net | Connect | Width / how |
|---|---|---|---|
| 1 | VBAT | C1.1, C13.1, R58.1, C2.1, U8.3, R1.1, R20.1, R45.1, R34.1, TP1.1 | Dog-bone via to In2 next to each pad (0.4 mm). C2.1 + U8.3: buck input, 2 vias, keep loop short |
| 2 | +5V | U8.2 → D9.2 → R55.1; track (65.0,23.9) → (73.5,24.1); J11.1 ↔ D8.1 ↔ track (82.6,28.5) | 0.5 mm |
| 3 | +6V | D6.1 ↔ B.Cu track end (39.1,15.2); D7.1 ↔ F.Cu track end (70.9,33.3) | 0.5 mm |
| 4 | +3V3 | J9.2 ↔ J10.1 and track (27.0,16.5); C43.1; C23.1; R24.1; join the 4 broken +3V3 track pieces (31.1,15.9)↔(28.7,14.8), (33.0,18.8)↔(40.1,17.8), (47.5,19.3)↔(60.3,14.7), (62.3,9.5)↔(61.2,13.8) | 0.3 mm |
| 5 | VBUS | D2.2 ↔ B.Cu track (92.6,0.8); U1.23 ↔ track (95.0,10.2); (97.4,3.1) ↔ (102.6,7.8) | 0.5 mm (3 A input) |
| 6 | GND | 5 isolated F.Cu/B.Cu pour islands: add 1-2 stitching vias to In1 in each island (Claude marks positions after refill) | via 0.6/0.3 |
| 7 | Heater/charger | COL_P: R37.1 ↔ (45.4,25.5). COL_KP: RS2.2 → U7.10, COL_KN: RS2.3 → U7.9 (Kelvin pair, route side by side, 0.2 mm). CELL_MID: R13.2 ↔ (108.4,28.1). PMID (98.3,13.4)↔(98.0,14.6). REGN (98.8,20.9)→R10.1. CHG_BTST (99.2,19.0)→C7.1. CHG_CBSET U1.10↔(112.6,29.5) | P3 0.3 mm for CELL_MID/REGN/CBSET |

Full list of all 92 connections: `progress/drc_p3_stripped.rpt` (section "unconnected_items").

## Open questions
- None.

## Check after user hand edits (2026-12-06, 19:40)
- `sniffi_main.kicad_pcb` edited by user since autoroute (saved 19:32). DRC `progress/drc_check_now.rpt`:
  **0 copper errors, 0 unconnected, 0 parity, 0 via-in-pad.** 46 silkscreen warnings (Phase 7, unchanged).
- JLC: 4L 1.6 mm, outline closed (114.1 x 52.8), min track 0.15, vias 0.6/0.3 + 0.8/0.4, PTH ring OK except J12 (exempt).
- Still open: VBUS 221 mm at 0.2 mm (needs ~0.5-1.0 for 3 A); short under-class necks on VBAT (4.1 mm), +3V3, +5V,
  REGN, SGP_VDD, CHG_CBSET (22.9 mm at 0.2, low current, OK). COL_P 0.2 mm piece is only the R37 tap (OK).
  Stackup not set to JLC04161H-7628 (Phase 8).

## Phase 7 silkscreen result (2026-12-06)
- Backup before: `board_p7_before_silk.kicad_pcb`; after: `board_p7_silk_fixed.kicad_pcb`. Script: scratchpad silkfix.py/silkfix2.py (silk only, no copper, no footprint moves).
- 17 texts (8 board texts, 8 J3 pin labels, J3 ref) raised to 0.8 mm / 0.15 mm.
- F1 silk bottom line pulled in from y 40.175 to 39.75 (was over board edge).
- U5 (module overhangs top edge): 2 silk lines above the edge removed, side lines trimmed to start at y 0.25.
- Moved board texts: RST/BOOT x 78.9 -> 79.05; "+" at J11 y 31.6 -> 31.4; "SNIFFI MMA r3 - bottom" (B.Silk) (80,37) -> (63,34.5).
- DRC `progress/drc_p7_silk.rpt`: **0 errors, 0 unconnected, 0 parity.** Only 2 warnings: F1/U5 "footprint differs from library" (expected, from the silk edits).

## Check 2 (2026-12-06, after user VBUS rework, board saved 21:23)
- DRC `progress/drc_check2.rpt`: 0 errors, 0 unconnected, 0 parity, 0 via-in-pad. Warnings: 1 dangling VBUS via (9.3,13.1); F1/U5 lib mismatch (expected).
- VBUS now mostly 0.5-1.0 mm; still 0.2 mm: J3 via (97.4,-4.7) -> (97.4,3.1) -> U2.5 (~8.7 mm) and C4.1 -> U1.23 (~3.6 mm).
- Other under-class necks unchanged (VBAT 4.1 mm, +3V3 2.3, +5V 0.9, REGN 1.8, SGP_VDD 0.7).
- 2026-12-06: Removed dangling VBUS via (9.3,13.1) (backup `board_p7_before_rmvia.kicad_pcb`). DRC `progress/drc_check3.rpt`:
  0 errors, 0 unconnected, 0 parity; only warnings F1/U5 lib mismatch (expected). VBUS 0.2 mm runs near J3/U1 still open (user).
- 2026-12-06 (board saved 22:06, user widened VBUS/VBAT): DRC `progress/drc_check4.rpt` 0 errors, 0 unconnected, 0 parity,
  0 via-in-pad; only F1/U5 lib-mismatch warnings. VBUS now >= 0.5 mm except pad necks (longest 1.0 mm into U1.23). VBAT under-class 0.5 mm total.
  Routing considered done; next: Phase 1 (LCSC fields) + Phase 8 (stackup, gerbers, BOM/CPL).

## Phase 1 LCSC result (2026-12-06)
- Backups: `sniffi_main_p1_before_lcsc.kicad_sch.bak`, `board_p1_before_lcsc.kicad_pcb`. LCSC numbers looked up on lcsc.com / jlcpcb.com (web search).
- Hidden `LCSC` field added to all 159 parts (schematic + board footprints, so parity stays 0). 137 filled, 50 distinct codes. BOM: `progress/bom_lcsc.csv`.
- DRC `progress/drc_p1.rpt`: 0 errors, 0 unconnected, 0 parity. ERC: 7 (6 lib_symbol_mismatch, 1 pin_to_pin), not caused by this change.
- Substitutions made by Claude (check): SS34 -> MDD SS34 C8678 (onsemi SS34 is SMC, footprint is SMA); 1N4148WS onsemi C118873;
  100n MPN CL10B104KB8NNNC = C1591; passives without MPN -> UNI-ROYAL 0603WAF (300R C23025, 4R7 C23164), YAGEO 383R C245961,
  30.1k C137745, 13.7k C482771, RALEC 158k C103320.
- Stock warnings at lookup time: WS2812B-2020 C965555 out of stock (WS2812B-2020-V6 C52917434 in stock, 3.3 V capable);
  AP63200WU-7 C2071868 out of stock.
- **Left blank, user decision:** L2/L3 XGL4020-472MEC (not on LCSC; nearest XFL4020-472MEC C5156236, Isat 2.7 A);
  RS2 WSK2512R0200FEA 4-terminal (not on LCSC; WSL2512R0200FEA C553969 is 2-terminal, footprint is Kelvin);
  R10 5.23k, R46 63.4k, R49 24.3k (no 1 % 0603 found). DNP parts (J3, J7, J12, U10) and H/TP have no LCSC (not assembled).

## MPN / DIGIKEY fields (2026-12-06)
- Folder renamed by user: `1_KiCad_project_jlc/` -> `1_KiCad_project/`; original r3 folder deleted.
- MPN filled for 52 parts that had none (= MPN of the chosen LCSC part), Manufacturer for 45 caps; DIGIKEY field on all 159
  (85 filled, cut-tape numbers). No Digi-Key number: UNI-ROYAL/RALEC resistors, SS34 (onsemi SS34 is SMC, footprint SMA),
  DG350 terminals, WS2812B-2020, TGS2620. Digi-Key warnings: GRM31CR61E226KE15L obsolete, BME680 not for new designs.
- Fields copied to board footprints (backup `board_p1_before_dk_sync.kicad_pcb`). DRC `progress/drc_p1_fields.rpt`:
  0 errors, 0 unconnected, 0 parity; 2 lib_footprint_mismatch warnings (F1/U5).
- Tail USB board (`4_tail_USB_board/KiCad_project`): MPN/LCSC/DIGIKEY on C1, U1, J1 (J2 DNP, H1 hole blank). DRC clean.
