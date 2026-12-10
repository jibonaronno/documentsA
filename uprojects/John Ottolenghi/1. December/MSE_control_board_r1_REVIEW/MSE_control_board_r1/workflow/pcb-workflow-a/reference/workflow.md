# Workflow: stages 0–9 and their gates

Each stage ends with a **gate**: its checks must pass, and the owner approves where marked 👤.
Example files for every stage are in `examples/mse_control_r1/`.

## Principles (why MSE r1 came out well)

1. **The circuit and the layout are data** (`design.py`, `placement.py`). Everything else is generated.
2. **One-command rebuild** (`build_all.sh`). Every fix lives in a script or data file.
3. **Split the copper by importance:**
   - Heavy current paths and crowded IC escapes are drawn in code and **locked**.
   - Signals are routed by Freerouting.
   - Leftovers go to a deterministic maze router (`patch_tracks.json`).
   - Power nets are widened by script, with automatic step-back.
4. **Inner layers are planes** (In1 GND, In2 main power), typed `power` so the router stays off them. Outer GND
   pours are added *after* routing.
5. **Placement by function:** connectors on edges, drivers next to their connectors, small parts under their block
   on the bottom side.
6. **Every check is a script and gates the next stage.**

---

## Stage 0: Requirements handoff 👤
Write `original_requirements_handoff.md` (example in `docs/`):
- function blocks
- exact MPNs
- **connector → board edge map**
- size target, layer count
- current budget (continuous / peak)
- fab house, quantity, who solders what

Keep a decisions log. The newest handoff wins over older notes.

**Gate:** owner confirms the parts and the edge map.

## Stage 1: Datasheets and circuit (`design.py`)
- All datasheets go in `datasheets/`, listed in `datasheets_used.txt`.
- `design.py` API: `part(ref, sym, value, fp, pins={pad: net}, mpn, mfr, desc, dnp, group)` plus helpers
  (`R()`, caps table). `NC = None` for open pins. `PARTS`, `nets()`.
- **Net names matter:** netclasses (`gen_pcb.NETCLASSES`), widening (`widen.TARGET`) and the power audit key on them.
  Use `VSYS`, `M1_OUT1`, `ENC3_B`, not `N$12`.
- The docstring explains every block and its set-point math (dividers, current limits, inrush).
- Custom logic (latches, power sequencing) gets a time-step simulation `*_sim.py` that prints `SIM PASS` when every
  tolerance case ends in the safe state. `build_all.sh` runs every `*_sim.py`. (Example: `latch_sim.py` found the
  power-up race on MSE.)

**Gate:** `REVIEW.md` pass 1 (pinouts, absolute-max ratings, required external parts), each item with ✓ + page.

## Stage 2: Symbols, footprints, schematic
- `gen_symlib.py`: pin tables typed from the datasheets (cite the page per symbol).
- `gen_fp.py`: footprints **from the maker's dimensioned drawing or DXF drill file** (cite drawing + revision).
- Prefer stock KiCad 10 footprints, but **check pad roles**: Kelvin vs current pads on shunts, MOSFET tab,
  exposed pads.
- `gen_sch.py`: one sheet, every pin joined by a net label.
- Check:
  ```
  python gen_symlib.py ; python gen_fp.py ; python gen_sch.py
  kicad-cli sch export netlist --format kicadsexpr -o <name>.net <name>.kicad_sch
  kicad-cli sch erc --severity-all --format json -o erc.json <name>.kicad_sch
  python check_netlist.py <name>.net ; <KiCad python> check_pads.py
  ```

**Gate:** ERC 0 errors, netlist 0 mismatches, pads 0 problems, `REVIEW.md` pass 2 against the PDFs.
👤 Owner reviews the schematic PDF.

## Stage 3: Board setup (`gen_pcb.py`)
- 4 layers. In1 = GND plane, In2 = main power plane, both `LT_POWER`. 1.6 mm. Vias tented.
- Rules (PCBWay/JLC standard): clearance 0.15, min track 0.15, min via 0.5, min drill 0.3, hole clearance 0.15,
  hole-to-hole 0.25, copper-to-edge 0.3.
- Netclasses by net name (`NETCLASSES`):
  - `Default` 0.2 mm
  - `Pwr` 0.45 mm (power nets that touch fine-pitch pins; widened later)
  - `Big` 1.5 mm / 0.25 clearance (nets whose pads are all large)

## Stage 4: Placement (`placement.py`) 👤
See `placement_and_copper.md`. Loop:
1. Edit `placement.py`.
2. `<KiCad python> gen_pcb.py` (prints unplaced parts and courtyard overlaps).
3. `dump_layout.py`, then `review_plot.py` / `render.sh` / `labelled_plot.py`.
4. Look at the pictures. Repeat.

**Gate:**
- 0 unplaced, 0 overlaps, placed-board DRC 0 errors.
- Labelled block picture.
- 👤 Owner approves the placement and edge map. Tell the owner early if the outline must grow (case CAD).

## Stage 5: Hand copper (`placement.py` `TRACKS` / `VIAS`)
Draw by hand:
- every high-current path, with the battery path on both outer layers in parallel
- Kelvin sense lines
- via fields into the planes
- escapes for crowded IC pins (charge pumps, VREF, mode pins)

Everything is locked.

**Gate:** DRC clean. Power audit after routing (Stage 6).

## Stage 6: Routing and finishing
See `routing.md`.
1. First route: `bash build_all.sh --reroute`. This runs Freerouting with via-in-pad off into `<name>_passN.ses`.
2. Leftovers: `patch_route.py` → `patch_tracks.json`.
3. Make the accepted pass the default in `finish.sh` (`SES=` or edit the default).
4. `bash build_all.sh --no-fab` → `finish.sh` (import → patches → clean-up → widen → DRC loop).

**Gate:**
- 0 errors, 0 unconnected, 0 parity.
- 0 autorouted vias in pads.
- No new LOW pads in the power audit.
- Every remaining warning explained.
- 👤 Owner review.

## Stage 7: Labels and a fresh-eyes re-check 👤
- `autolabel.py` → `labels.json` → rebuild.
- Fixed notes go on B.SilkS: board name and rev, orientation, terminal pin-1 convention, jumper meanings.
- **Re-check block by block with fresh eyes.** On MSE this found 4 real bugs:
  - a latch power-up race
  - a socket facing into the board
  - too few power vias
  - a missing pin-1 mark

## Stage 8: Fab package
- `bash build_all.sh` (with fab).
- `make_fab.sh` makes:
  - gerbers + drill
  - pos files (top / bottom / both)
  - BOM csv + xlsx
  - schematic PDF
  - 2-page assembly drawing
  - renders
- `check_package.py` checks layers, outline, drill hits, BOM == pick-and-place, and that nothing is stale.
- `README_fab.txt` (example): stack-up, finish, tenting, electrical test, two-sided assembly, sourcing rule
  ("authorized distributors or LCSC only, no substitutes"), special parts, not-fitted items.

**Gate:** PACKAGE OK, stock re-checked. 👤 **The owner orders. Claude never does.**

## Stage 9: Reviewer package and bring-up
Deliverable folder:
```
00_READ_ME_FIRST_reviewer.md
1_KiCad_project/
2_fab_package/
3_design_notes/
```
Notes to write:
- `00_READ_ME_FIRST_reviewer.md`: what the board does, how it was made (AI + scripts + Freerouting, no human
  engineer yet), check results, folder map, a numbered "where a second pair of eyes helps most".
- `RISKS.txt`: found-and-fixed, must-do at power-up, known limits, at-order items. Each is "must fix / should fix /
  fine for rev 1".
- `POWER_UP_TEST_PLAN.md`: step 0 with no power (polarity, orientation checks with a meter), then a bench supply
  with a current limit, battery last, a TP table with expected values, stop on the first mismatch.
- `STATUS.md`: rebuild commands, done, open items.
