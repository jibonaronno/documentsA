# CLAUDE.md: design-as-code PCB workflow (based on the MSE4 control board r1)

This folder is the **review package** for the MSE4 robot control board r1 (120 × 90 mm, 4 layers, KiCad 10).
It is the reference result for a repeatable workflow: Claude writes Python that generates the schematic,
placement, power copper and fab files. Freerouting routes the signals. Scripted checks gate every stage.

This file describes that workflow, and the skills to build for it, so the next board can be made the same way.

> The generator scripts are NOT in this package. They live in `MSE_Robot\pcb\control_r1\` on the build machine.
> The helper scripts in `..\..\Sniffi_main_board_MMA_r3_rect\1_KiCad_project\progress\` (fix.py, rmdangle.py,
> make_fab.py, stats.py, strip.py) are from the same pipeline and are good starting points.

---

## 1. Principles (why this board came out well)

1. **One source of truth, everything else generated.** `design.py` (circuit) + `placement.py` (outline, positions,
   power copper). Never hand-edit the `.kicad_sch` / `.kicad_pcb`. Change the source, regenerate.
2. **Rebuildable from scratch with one command** (`finish.sh` / `build_all.sh`). Every fix goes into a script, so
   a rebuild never loses it.
3. **Split the copper by importance.**
   - Power and high-current copper is drawn deliberately in code, with widths and via counts computed from the current.
   - Only signals go to the autorouter.
   - Leftovers are finished by a small, deterministic maze router, never by hand.
4. **Planes do the heavy lifting.** In1 = solid GND, In2 = main power plane (VSYS). GND fills on F.Cu / B.Cu.
5. **Placement by function, connectors on edges, drivers next to their connectors.** (See §4.)
6. **Datasheet-checked, pin by pin, twice** (while drawing, and again against the PDF before layout).
7. **Checks are scripts, and they gate the next stage:** ERC 0, netlist = design.py, every pad = a pin, DRC 0,
   0 unconnected, 0 parity differences, power audit, package check.
8. **Human approval gates** at: requirements, circuit, placement, routed board, order. Never place an order or send
   email without explicit OK from the owner.
9. **Honest documentation for the reviewer:** a RISKS list ("must fix / should fix / fine for rev 1"), a power-up test
   plan, status notes, labelled pictures.

---

## 2. Toolchain

| Tool | Use | Notes |
|---|---|---|
| KiCad 10.0.x (`%LOCALAPPDATA%\Programs\KiCad\10.0`) | schematic, PCB, ERC/DRC, fab output | Run pcbnew scripts with **KiCad's bundled Python** (`<KiCad python>`), not the system Python. |
| `kicad-cli` | ERC, DRC, netlist, gerbers, drill, PDF, 3D render | **kicad-cli DRC does not report syntax errors in `.kicad_dru` custom rules: a bad rule just does nothing.** Check rules in the GUI once. In rules, use `memberOfFootprint(...)`, not `A.Parent.Reference`. |
| System Python 3 | design.py, schematic generation, BOM, netlist checks, simulations | |
| Freerouting (Java, `freerouting.jar`) | signal autorouting via Specctra DSN → SES | Run headless, multi-pass. Expect a few nets left unrouted. |
| Bash (Git Bash) | `build_all.sh`, `finish.sh`, `make_fab.sh` | |
| Datasheets folder `datasheets/` | PDFs for every part, listed in `datasheets_used.txt` | Every pin/footprint claim cites a page. |

---

## 3. Project layout (generator project)

```
<board>/
  design.py            # parts, values, MPNs, footprints, nets  (SOURCE)
  placement.py         # outline, holes, part x/y/rot/side, power tracks, vias, zones  (SOURCE)
  gen_symlib.py        # custom symbols  -> mse.kicad_sym
  gen_fp.py            # custom footprints from makers' drawings -> mse.pretty/
  gen_sch.py           # schematic       -> <board>.kicad_sch
  check_netlist.py     # exported netlist == design.py
  check_pads.py        # every footprint pad <-> schematic pin, no orphans
  gen_pcb.py           # board from netlist + placement.py (+ power copper, zones, netclasses)
  dump_layout.py       # dump positions/courtyards for review & labelling
  autolabel.py         # silkscreen labels (connector names, pin-1 / "G" / +/- marks)
  export_dsn.py        # board -> Specctra DSN (power copper fixed)
  import_ses.py        # Freerouting SES -> board
  patch_route.py       # maze router for leftover nets -> patch_tracks.json
  apply_patch.py       # apply patch_tracks.json
  fix.py / rmdangle.py # remove router-added dangling tracks / vias-in-SMD-pads only
  widen.py             # widen signal segments where space allows
  audit_power.py       # every high-current pad: track width, via count, current capacity
  latch_sim.py etc.    # small behavioural sims of risky custom circuits
  make_fab.sh          # gerbers, drill, PnP, BOM, PDFs, assembly drawing, renders
  make_bom.py          # BOM with MPNs, not-fitted at end, PnP == BOM check
  check_package.py     # fab package vs board: layers, outline, hole counts, BOM == PnP
  build_all.sh / finish.sh
  datasheets/  REVIEW.md  RISKS.txt  STATUS.md  POWER_UP_TEST_PLAN.md
```

Deliverable package (this folder's shape):
`00_READ_ME_FIRST_reviewer.md`, `1_KiCad_project/`, `2_fab_package/`, `3_design_notes/`.

---

## 4. Workflow, stage by stage

Each stage ends with a **gate**: its checks must pass, and the owner approves where marked (👤).

### Stage 0: Requirements handoff 👤
- Write `original_requirements_handoff.md`: function blocks, chosen parts with exact MPNs, connectors and which
  edge each one goes on, board size target, layer count, current budget (continuous/peak), fab house and quantity.
- Record decisions in a decisions log. The newest handoff file wins over older notes.
- Gate: owner confirms the parts list and the connector/edge map.

### Stage 1: Datasheets and circuit (`design.py`)
- Download every datasheet into `datasheets/`. List them in `datasheets_used.txt`.
- Write `design.py`: parts (ref, value, MPN, footprint, DNP flag), nets with meaningful names (`/VSYS`, `/M1_OUT1`,
  `/ENC3_B`, ...). Net names drive the netclass patterns later.
- Compute set-points in code (divider values, current limits, UV/OV thresholds) and print them.
- **Datasheet check, pass 1** while drawing: pinout, absolute max ratings, required external parts.
- Simulate risky custom circuits (e.g. the soft-latch power-up race → `latch_sim.py`).
- Gate: `REVIEW.md` section per block with ✓ + page references, and the issues found and fixed.

### Stage 2: Symbols, footprints, schematic
- `gen_symlib.py` for parts without a stock symbol.
- `gen_fp.py` for custom footprints **built from the maker's dimensioned drawing** (cite drawing and revision).
  Examples: Pololu module hole patterns, power MOSFETs (SON 5×6, PowerDI3333), HTSSOP with thermal-via array,
  2920 PTC.
- Prefer stock KiCad 10 footprints when they exist (Pico SMD, WAGO 2601, XT60PW-M, JST GH, WSK2512 shunt...), but
  check pad roles (e.g. a 4-terminal shunt's Kelvin pads were swapped in a first draft and caught by this check).
- `gen_sch.py` → readable schematic, one block per sheet area.
- Gate: `kicad-cli sch erc` = 0 errors / 0 warnings; `check_netlist.py` = 0 mismatches; `check_pads.py` = every pad
  matches a pin. **Datasheet check, pass 2** against the PDFs. 👤 Owner reviews the schematic PDF.

### Stage 3: Board setup (in `gen_pcb.py`)
- Outline with corner radius, mounting holes (e.g. M3, 3.2 mm, 4.5 mm from corners).
- Stack-up: F.Cu signal+power / In1 GND solid / In2 main power plane / B.Cu signal+power. 1.6 mm, 1 oz, ENIG.
- Design rules (fab capability: PCBWay/JLC standard). This board's rules:
  - clearance 0.15, min track 0.15, edge clearance 0.3, min hole 0.3, hole-to-hole 0.25
  - vias 0.6/0.3 (signal) and 0.8/0.4 (power)
- Netclasses by net-name pattern:
  - `Default` 0.2 mm / 0.15 clearance
  - `Pwr` 0.45 mm (rails, motor outputs, 3V3 rails)
  - `Big` 1.5 mm / 0.25 clearance (fused output terminals, dock, fan, lights)
- Zones: GND on F.Cu, B.Cu, In1; VSYS on In2.

### Stage 4: Placement (`placement.py`) 👤
Rules that made this board good:
1. **Fix the mechanical frame first:** board outline, holes, and every connector on its assigned edge with wire
   entries facing outward (check the maker's side-view drawing). Mark the front/rear/left/right of the robot.
2. **Group by function into blocks**, and place each block as a unit next to the connector it serves:
   - Battery input + fuse in one corner → main switch next to it → main power plane feeds the rest.
   - Each motor driver directly behind its motor terminal and encoder socket; its bulk cap right beside VM.
   - Power modules (DC-DC) in the centre, so both rails reach all output terminals with short trunks.
   - MCU module near the rear edge with its USB facing out; logic buffers between the MCU and the connectors they serve.
   - Load switches / PTC fuses directly behind the output terminals they protect.
3. **Two-sided:** large parts and all through-hole parts on top. Only small passives and small ICs (0603, SOT-23,
   MSOP) on the bottom, placed under the block they belong to (decoupling right under IC power pins).
4. Leave **routing channels** between blocks (especially across the MCU's pin rows) and keep the area under
   high-current paths free of signal parts.
5. Thermal: power ICs with exposed pads get a thermal-via array and copper on both sides; keep them apart.
6. Size honestly: sum the courtyard areas first (this board: ~7700 mm² of parts → 120 × 90 instead of 100 × 80).
   Tell the owner early if the outline must grow (the case CAD depends on it).
- Gate: DRC on the placed (unrouted) board = 0 errors, 0 courtyard overlaps; `dump_layout.py` + a **labelled
  picture** of the blocks (like `MSE_control_r1_labelled_board.png`); 👤 owner approves placement and edge map.

### Stage 5: Power copper by hand (in `placement.py`)
- Draw every high-current path explicitly: battery +/−, fuse, main switch, shunt (with **Kelvin sense traces
  from the inner pads**), dock path, rail trunks, motor outputs.
- Width from current (IPC-2152, 1 oz, target ΔT ≤ 20 °C). This board: 1.5–2.5 mm for the battery path, 0.45–1.0 mm
  for the motor outputs.
- **Via counts sized for current** where power changes layer or enters a plane (rule of thumb ~1 A per 0.3 mm via;
  after the re-check: 11 into VSYS, 6 GND return, 4 battery minus).
- Run `audit_power.py`: it lists every high-current pad with track width, via count and estimated capacity.
- Gate: power audit passes; DRC 0.

### Stage 6: Signal autorouting
1. `export_dsn.py`: DSN with power copper **fixed**, netclass widths and clearances, allowed layers F.Cu/B.Cu
   (inner planes not offered for routing).
2. Freerouting headless, several passes (e.g. `java -jar freerouting.jar -de board.dsn -do board.ses -mp 100`).
   Keep the SES files (`*_pass2.ses`) so the result can be rebuilt.
3. `import_ses.py` → board.
4. Clean-up: `fix.py` / `rmdangle.py` remove only **router-added** dangling tracks and vias inside SMD pads (compare
   against the pre-route board, never touch hand-drawn copper).
5. Leftover nets → `patch_route.py` (grid maze router, deterministic, saves `patch_tracks.json`, applied by
   `apply_patch.py`). Allowed to hop on the power plane only for slow signals, as short as possible. Record
   it in RISKS.
6. `widen.py`: widen signal segments where clearance allows.
7. Refill zones; stitch GND vias near layer changes and around the board edge.
- Gate: DRC 0 errors, **0 unconnected, 0 schematic-parity differences**. List and explain any remaining warnings
  (here: 16 cosmetic). Write the routing stats (track length per layer, via count, width histogram).

### Stage 7: Silkscreen, labels, final review 👤
- `autolabel.py`: connector names, +/− marks, pin-1 / "G" marks on every polarised connector, jumper meanings,
  board name + revision.
- 3D render top/bottom (`kicad-cli pcb render`), labelled block picture.
- **Final re-check pass** with fresh eyes, block by block. This board's re-check found 4 real bugs (latch
  power-up race, socket facing inward, too few power vias, missing pin-1 mark). Budget time for it.
- Gate: 👤 owner review of the renders and RISKS.

### Stage 8: Fab package (`make_fab.sh`, `make_bom.py`, `check_package.py`)
- Gerbers RS-274X + Excellon (PTH/NPTH separate) + drill map, zipped.
- BOM CSV + XLSX with MPNs, not-fitted parts at the end; centroid top / bottom / both (DNP excluded).
- Schematic PDF; assembly drawing (page 1 top, page 2 bottom seen from below, DNP crossed out).
- `README_fab_PCBWay.txt`: stack-up, finish, min track/drill, via tenting, electrical test, assembly sides,
  sourcing rule ("authorized distributors or LCSC only, no substitutes"), special parts (e.g. castellated module
  reflowed flat), hand-solder / not-fitted items.
- `check_package.py`: layers, outline, hole counts, BOM == PnP.
- Gate: the package checks pass; stock re-checked; 👤 **owner places the order, never Claude.**

### Stage 9: Reviewer package and bring-up docs
- `00_READ_ME_FIRST_reviewer.md`: what the board does, how it was made (AI + scripts + Freerouting, no human
  engineer yet), check results, folder map, numbered "where a second pair of eyes helps most".
- `RISKS.txt`: found-and-fixed, must-do-at-power-up, known limits, at-order-time items.
- `POWER_UP_TEST_PLAN.md`: step-by-step, bench supply with current limit first, battery last, test pad table
  with expected values, a stop on the first mismatch.
- `STATUS.md`: rebuild commands, done, open items.

---

## 5. Skills to build

Each skill = one `SKILL.md` (+ scripts). Build them in this order. A plugin `kicad-pcb-cowork` already exists
(plan-and-step layout with approval gates); extend it or keep these as separate skills.

| # | Skill | Trigger / purpose | Inputs → outputs | Built-in checks |
|---|---|---|---|---|
| 1 | `pcb-requirements` | Start a new board: capture requirements into a handoff + decisions log | chat/notes → `original_requirements_handoff.md` | parts have MPNs, every connector has an edge, current budget stated |
| 2 | `datasheet-check` | Pin-by-pin datasheet verification, 2 passes | `design.py`, `datasheets/` → `REVIEW.md` | every IC pin and footprint cites a page; set-points recomputed |
| 3 | `circuit-as-code` | Write/modify `design.py`, generate symbols + schematic | handoff → `design.py`, `.kicad_sym`, `.kicad_sch` | ERC 0, `check_netlist`, `check_pads` |
| 4 | `footprint-from-drawing` | Custom footprint from a maker's dimensioned drawing | drawing PDF → `.kicad_mod` in `<lib>.pretty` | pad count/pitch/holes vs drawing table; 3D/courtyard; pin-1 mark |
| 5 | `board-setup` | Outline, holes, stack-up, rules for the target fab, netclasses by net pattern, zones | handoff → `gen_pcb.py` config | rules ≥ fab minimums; `.kicad_dru` verified in GUI (kicad-cli hides errors) |
| 6 | `pcb-placement` | Block-based placement per the §4 rules, two-sided | netlist + edge map → `placement.py`, labelled PNG | 0 overlaps, DRC 0, connector wire entries outward, area budget |
| 7 | `power-copper` | Hand-drawn high-current paths, Kelvin sense, via counts sized for current | current budget → tracks/vias in `placement.py` | `audit_power.py` (IPC-2152 width, vias per amp) |
| 8 | `autoroute-freerouting` | DSN export → Freerouting → SES import → clean-up → maze patch → widen | placed board → routed board, `*.ses`, `patch_tracks.json` | 0 unconnected, 0 parity, cleanup only removes router copper |
| 9 | `pcb-drc-gate` | Run ERC/DRC/parity, classify warnings, block progress on errors | board → reports + summary | 0 errors; every warning explained |
| 10 | `circuit-sim-check` | Small behavioural sims of custom logic/latches/power-up races | sub-circuit → `*_sim.py` + result | starts in the safe state, clean on/off |
| 11 | `fab-package` | Gerbers, drill, BOM, PnP, PDFs, assembly drawing, fab README, renders | board → `2_fab_package/` | `check_package.py`, BOM == PnP, stock check |
| 12 | `review-package` | Reviewer README, RISKS, test plan, status, labelled pictures | all → `00_READ_ME_FIRST_reviewer.md`, `3_design_notes/` | every RISK has a severity class |
| 13 | `layout-review` | Independent review of a routed board (return paths, plane cuts, thermals, current, DFM) | board → findings list "must / should / fine" | cites coordinates/refs |

Orchestration: a top-level `pcb-design-as-code` skill that runs stages 0–9 in order, stops at each 👤 gate, and
keeps `STATUS.md` updated.

---

## 6. Lessons and gotchas (from MSE r1 and Sniffi r1–r3)

- `kicad-cli` DRC silently ignores broken `.kicad_dru` rules. Use `memberOfFootprint('REF')`, not `A.Parent.Reference`.
- Run all `pcbnew` scripts with KiCad's own Python. Load the board fresh after each script that saves it.
- Freerouting puts vias inside SMD pads and leaves dangling stubs. Clean up by comparing against the pre-route board.
- Freerouting won't finish every net on a dense board. Plan for a deterministic patch router, not hand routing.
- Check footprint pad *roles*, not just pinout: Kelvin vs current pads on shunts, MOSFET source/drain tab, exposed pads.
- Connector orientation errors are easy (a socket facing into the board, wire entries facing inward). Check against the
  maker's side view and the 3D render.
- Every polarised connector needs a silkscreen pin-1 / "G" / +/− mark. If a maker's drawing has no polarity, say so
  in RISKS and add a meter check to the test plan.
- Power-up races in custom latches: timing capacitors must sit on the always-on rail. Simulate.
- Via counts are easy to under-size on hand-drawn power paths. Let `audit_power.py` decide.
- Grow the board outline early rather than cramming. Tell the mechanical/case side about the new outline.
- Two-sided assembly costs more. Keep the bottom side to small passives and simple ICs.

---

## 7. Working rules for Claude in this project

- Edit the **source scripts**, then rebuild. Never patch the generated KiCad files by hand.
- Do not mark a stage done until its gate checks pass. Report failures with the actual output.
- Do not place orders, send email to suppliers, or share files outside without the owner's explicit OK.
- Keep `STATUS.md`, `RISKS.txt` and `REVIEW.md` current as you go, with dates.
- Write for a non-specialist owner: plain words, what was checked, what is still a risk.
