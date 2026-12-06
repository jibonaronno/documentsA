# Sniffi main board r3: JLCPCB rework (session tracking)

## Read first, every session
1. `1_KiCad_project/PLAN.md`: phases, status, decisions. Update it after every step.
2. `00_READ_ME_FIRST_reviewer.md`: what the board is (written by an earlier AI session for a PCBWay review).

## Folder layout (changed 2026-12-06)
- `1_KiCad_project/`: **the JLC working copy** (was `1_KiCad_project_jlc/`; the user renamed it and deleted the
  original r3 folder). No untouched original remains, except the `board_p*.kicad_pcb` backups inside it.
- `4_tail_USB_board/KiCad_project/`: tail USB board (`sniffi_tail_usb.*`). Fields MPN/LCSC/DIGIKEY filled 2026-12-06.
- `2_fab_package/`: old PCBWay fab output (to be regenerated for JLC in Phase 8).

## Ground rules
- Split of work: Claude applies rules, runs DRC, removes bad copper, writes worklists.
  **The user routes by hand.** Claude does not autoroute or add tracks unless asked.
- Never move footprints unless asked. Bottom-side parts stay on the bottom (JLC two-sided PCBA).
- KiCad must be closed (no `~*.lck` files in the project folder) before Claude edits `.kicad_pcb` or `.kicad_sch`
  by script. Check for lock files first, every time.
- Back up before each scripted change: `board_pN_<what>.kicad_pcb` / `*_before_<what>.kicad_sch.bak` in the project folder.
- Schematic field edits must be copied to the board footprints too (else DRC parity fails), or the user runs
  "Update PCB from Schematic".
- Never claim DRC-clean without running it after the last change.

## Tools
- KiCad 10: `"/c/Program Files/KiCad/10.0/bin/kicad-cli.exe"` and `"/c/Program Files/KiCad/10.0/bin/python.exe"` (has `pcbnew`).
- DRC: `kicad-cli pcb drc --schematic-parity --refill-zones -o <rpt> sniffi_main.kicad_pcb`
- Helper scripts in `1_KiCad_project/progress/` (stats.py: track/via/via-in-pad counts; strip.py, rmdangle.py: copper strip).
- Part lookups: web search on lcsc.com / jlcpcb.com / digikey.com (direct LCSC/JLC API calls are blocked).

## JLC rules (approved 2026-12-06)
In `sniffi_main.kicad_pro` + `sniffi_main.kicad_dru`: 0.15/0.15 mm track/space, vias 0.6/0.3 (min 0.5/0.3),
via ring ≥ 0.15, PTH ring ≥ 0.25 (J12 exempt, 0.15), hole-to-hole 0.5, hole-to-copper 0.25, copper-edge 0.3,
silk text ≥ 0.8 mm / 0.15 mm, **no via inside or < 0.2 mm from an SMD pad**.

## Status log
- 2026-12-06: Rules applied; 182 bad vias + stubs removed. Autorouted at user request, then user finished routing
  and widened VBUS by hand. Silkscreen fixed (Phase 7).
- 2026-12-06: Phase 1: MPN, LCSC, DIGIKEY fields on all 159 main-board parts (schematic + board).
  DRC 0 errors, 0 unconnected, 0 parity (only 2 lib_footprint_mismatch warnings, F1/U5, from silk edits).
- Open (user decision): L2/L3 4.7 µH and RS2 not on LCSC (Digi-Key has both); R10 5.23k, R46 63.4k, R49 24.3k no LCSC.
  Next: Phase 8 (JLC stackup, gerbers, BOM/CPL).
