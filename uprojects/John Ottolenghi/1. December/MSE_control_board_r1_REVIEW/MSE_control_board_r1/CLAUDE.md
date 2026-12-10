# CLAUDE.md: design-as-code PCB workflow (based on the MSE4 control board r1)

This folder is the **review package** for the MSE4 robot control board r1 (120 × 90 mm, 4 layers, KiCad 10).
It is the reference result for a repeatable workflow: Claude writes Python that generates the schematic,
placement, power copper and fab files. Freerouting routes the signals. Scripted checks gate every stage.

This file describes that workflow (verified against the real scripts) and the skills to build for it, so the
next board can be made the same way.

**Reusable skill:** `workflow\pcb-workflow-a\` packages this workflow for new boards: `SKILL.md`, `init_board.py`,
the scripts, reference docs, and this board as a worked example (10 Dec 2026).

**Generator scripts:** `MSE_Robot\pcb\control_r1\` (in this folder). The scripts were cloned from the earlier
"Sniffi" board pipeline. The Sniffi leftovers were removed or renamed on 10 Dec 2026 (see §6). Only the tools
folder `%LOCALAPPDATA%\SniffiPcbTools` keeps the old name, because that's where it is installed.

---

## 1. Principles (why this board came out well)

1. **The circuit and the layout are data.** `design.py` (parts, pins → nets, MPNs, DNP, groups) and `placement.py`
   (outline, every part position, hand copper, labels) are the only sources. Every other file is generated.
2. **Rebuildable from scratch with one command.** `finish.sh` rebuilds the routed board from source plus the saved
   autorouter result plus the saved patches. `make_fab.sh` rebuilds the package. Nothing is fixed by hand in the
   KiCad GUI.
3. **Split the copper by importance.**
   - Heavy current paths and delicate local escapes (charge pumps, VREF, PMODE) are drawn in code and **locked**.
     Locked copper is exported to the autorouter as protected, so the router routes around it.
   - Only the remaining signals go to Freerouting.
   - Connections the router can't finish go to a small deterministic maze router, saved as data
     (`patch_tracks.json`).
   - After routing, power nets are **widened by script**. A widening step that collides is stepped back
     automatically until DRC is clean.
4. **Inner layers are planes, not routing layers.** In1 = solid GND, In2 = VSYS. Both are set to KiCad layer type
   `power` so Freerouting won't use them. GND pours on F.Cu/B.Cu are added **after** import, not before routing.
5. **Placement by function, connectors on edges, drivers next to their connectors, small parts under the block they
   serve on the bottom side.** (See §4, Stage 4.)
6. **Datasheet-checked, pin by pin, twice.** Every symbol pin and footprint dimension cites the maker's document.
7. **Every check is a script, and it gates the next stage:** ERC 0, netlist == design.py, every pad == a pin,
   courtyard overlaps 0, DRC 0 errors / 0 unconnected / 0 parity, power audit, package check.
8. **Human approval gates** at: requirements, circuit, placement, routed board, order. Claude never places the order
   or sends the email.
9. **Honest documentation:** RISKS ("must fix / should fix / fine for rev 1"), power-up test plan, status notes,
   labelled pictures, reviewer README.

---

## 2. Toolchain (as used)

| Tool | Where | Use |
|---|---|---|
| KiCad 10.0.8 | `%LOCALAPPDATA%\Programs\KiCad\10.0\bin` (`$K` in the scripts) | `kicad-cli` for ERC, DRC (JSON), netlist, gerbers, drill, pos, PDF, SVG, 3D render. `python.exe` there = **KiCad Python** with `pcbnew`. |
| Freerouting **2.6.0** | `%LOCALAPPDATA%\SniffiPcbTools\freerouting\freerouting-2.6.0.jar` | Headless autorouter, run with the bundled **JRE 25** (`SniffiPcbTools\jre25\jdk-*\bin\java.exe`). |
| System Python 3 | | design.py, gen_sch, gen_symlib, gen_fp, BOM, plots, patch router, audits, sims |
| Python packages | | `numpy`, `scipy` (patch router), `matplotlib` (review/labelled plots), `pymupdf` (assembly PDF merge, previews), xlsx writer for the BOM |
| Git Bash | | `finish.sh`, `make_fab.sh`, `render.sh` (all use `timeout` on every long step) |

Freerouting command (in `build_all.sh --reroute`):
```
timeout 1500 "$J" -Djava.awt.headless=true -jar freerouting-2.6.0.jar -de mse_control.dsn -do mse_control.ses --router.autorouter.max_passes=40 \
  --router.autorouter.via_in_pad=false --router.autorouter.via_touching_pad=false \
  --gui.enabled=false --usage_and_diagnostic_data.disable_analytics=true --api_server.enabled=false > route.log 2>&1
```
(25-minute ceiling, 40 passes, analytics and API server off. `-mp 40` was used for the r1 routes; Freerouting 2.6.0 deprecated it.)

KiCad Python scripts end with `sys.stdout.flush(); os._exit(0)`, because pcbnew can hang on interpreter exit.

`kicad-cli` DRC does **not** report syntax errors in `.kicad_dru` custom rules: a bad rule silently does nothing.
Check custom rules once in the GUI. Use `memberOfFootprint(...)`, not `A.Parent.Reference`.

---

## 3. Script map (`MSE_Robot\pcb\control_r1\`)

| Stage | Script | Runs with | What it does |
|---|---|---|---|
| Source | `design.py` | – | Circuit as data: `part(ref, sym, value, fp, pins{pad:net}, mpn, mfr, desc, dnp, group)` plus helpers like `R()`. The docstring explains every block (set-points, on/off logic). |
| Source | `placement.py` | – | `W,H`, outline (lines + arcs), `PLACE` via `at()` / `box()` / `row()` / `driver()`, `TRACKS`, `VIAS`, `POWER_ZONES`, `RULE_AREAS`, `LABELS`, `ZONE_BOX`. |
| Symbols | `gen_symlib.py` | py | `mse.kicad_sym`: pin tables typed from the datasheets (page cited per symbol). |
| Footprints | `gen_fp.py` | py | `mse.pretty`: Pololu modules from Pololu's DXF drill files and dimension PDFs, CSD18510Q5B from TI SLPS632 §7.2/7.3, etc. |
| Schematic | `gen_sch.py` | py | One sheet. Every pin joined by a **net label** (no wires). Uses stock KiCad symbols plus `mse.kicad_sym`. |
| Check | `symdump.py` | py | Prints a library symbol's pins (to choose symbols). |
| Check | `check_netlist.py` | py | KiCad-exported netlist == design.py. |
| Check | `check_pads.py` | KiCad | Every schematic pin number exists as a footprint pad and the reverse. |
| Board | `gen_pcb.py` | KiCad | Writes `.kicad_pro` (rules, netclasses by net-name pattern), new 4-layer board, places parts (`at` = origin, `box` = align the **rotated courtyard** edge/centre), flips bottom parts, assigns nets (incl. `unconnected-*` names for parity), adds locked hand copper, In1 GND / In2 VSYS zones, rule areas, labels. Parks unplaced parts off-board and **reports courtyard overlaps**. |
| Review | `dump_layout.py` → `layout.json`; `review_plot.py`, `labelled_plot.py`, `render.sh`, `zoom_plot.py` | KiCad / py | Placement review pictures, labelled block picture for the owner, zoomed copper with pad numbers and net names. `zoom_plot.py dump` → `tracks.json` (used by the patch router and the power audit). |
| Labels | `autolabel.py` → `labels.json` | py | Finds free silkscreen spots near each connector (0.3 mm clear of courtyards/pads, 1 mm inside the edge). `placement.py` reads `labels.json`. Then run `gen_pcb.py` again. |
| Route | `export_dsn.py` | KiCad | `pcbnew.ExportSpecctraDSN`. |
| Route | Freerouting | java | DSN → SES. Saved passes: `mse_control_pass1.ses`, `mse_control_pass2.ses` (final). |
| Route | `import_ses.py` | KiCad | `ImportSpecctraSES`, fixes hair-thin stubs (≥ 0.15 mm) and via annular rings, then adds the **GND top / GND bottom pours**. |
| Route | `strip_pours.py` | KiCad | Removes those pours if the board must go back to the router. |
| Patch | `patch_route.py NET REF.PAD REF.PAD x0 y0 x1 y1 [--rip NETS] [--padmargin m]` | py (numpy/scipy) | Grid maze router (0.05 mm grid, Dijkstra/heap) in a window. Layers F.Cu, B.Cu, and In2 at 4× cost as a last resort. **Never In1** (GND stays solid). Obstacles are grown by half width + clearance + margin. Appends to `patch_tracks.json`. |
| Patch | `apply_patch.py` | KiCad | Lifts the unlocked router copper of the `rip` nets, then adds the patch tracks/vias **locked**. |
| Clean | `fix_clearance.py drc.json` | KiCad | Narrows unlocked router tracks that miss clearance by a hair (−0.02 mm, min 0.16). |
| Clean | `fix_dangling.py drc.json` | KiCad | Deletes DRC-reported dangling stubs (< 3 mm). |
| Widen | `widen.py apply` / `widen.py fix drc.json` | KiCad | Per-net target widths (VSYS/VBAT_F/+5V/+12V/motor outputs 1.0, DOCK_F 1.5, 5 A outputs 2.5, GND 0.5 ...). Originals saved in `widen_orig.json`. `fix` steps colliding segments back (target → middle → original). |
| Audit | `audit_power.py` | py | Per high-current pad: track capacity (**IPC-2221**, outer, 1 oz, 20 °C rise) + vias (0.4 drill = 2.5 A, 0.3 drill = 1.8 A). THT pads count as plane-connected. |
| Audit | `drcsum.py drc.json N` | py | DRC JSON summary, hides silk/lib noise. |
| Sim | `latch_sim.py` | py | Time-step sim of the on/off latch over part tolerances and ramp times. It must never come up ON. |
| Fab | `make_bom.py` | py | BOM csv + xlsx from design.py, grouped by MPN. Not-fitted parts, test pads and holes at the bottom. |
| Fab | `make_fab.sh` | bash | Gerbers (subtract soldermask), Excellon (PTH/NPTH separate, PDF map), zip, pos files (both/top/bottom, DNP excluded), schematic PDF, 2-page assembly PDF (bottom mirrored, DNP crossed out) + PNGs, 3D renders, final DRC with parity, copies the deliverables to `Downloads\MSE PCB r1`. |
| Fab | `check_package.py "<folder>"` | KiCad | Zip has all layers + drills, outline 120 × 90, drill hit count == board holes, BOM == pick-and-place, nothing stale. |
| Orchestration | `build_all.sh [--no-fab \| --reroute]` | bash | **Full rebuild with hard stops** (`set -euo pipefail`): symbols/footprints/schematic → ERC (0 errors), netlist, pads, latch sim → `gen_pcb` (0 unplaced, 0 overlaps) + placed DRC → `finish.sh` → final DRC (0 errors / 0 unconnected / 0 parity) → `check_via_pads.py` (0 autorouted vias in/touching SMD pads; `ALLOW_VIA_IN_PAD=1` downgrades to a warning) → power audit vs `audit_power_baseline.txt` → `make_fab.sh` + `check_package.py`. `--reroute` runs Freerouting into a new `mse_control_passN.ses` and never makes the fab package. |
| Orchestration | `finish.sh` | bash | Routed-board rebuild (Stage 6). `SES=` picks the autorouter result (default `mse_control_pass2.ses`). |
| Config | env `KICAD_BIN`, `SNIFFI_TOOLS`, `FAB_DEST` | | KiCad bin folder (auto: `%LOCALAPPDATA%` then `C:\Program Files`), Freerouting/JRE folder, deliverable folder. |
| Check | `check_via_pads.py [board]` | KiCad | Lists vias in or touching an SMD pad. Autorouted ones = error (exit 1), locked hand-drawn ones = info. KiCad DRC does not catch same-net vias in pads. |
| Audit | `audit_power_baseline.txt` | | The 10 pads the delivered board already reports LOW. Known = warning, new = build stops. |

Docs kept next to the scripts: `REVIEW.md` (datasheet check), `RISKS.txt`, `STATUS.md`, `POWER_UP_TEST_PLAN.md`,
`README_fab.txt`, `pin_audit.txt`.

Deliverable package shape: `00_READ_ME_FIRST_reviewer.md`, `1_KiCad_project/`, `2_fab_package/`, `3_design_notes/`.

---

## 4. Workflow, stage by stage

Each stage ends with a **gate**: its checks must pass, and the owner approves where marked (👤).

### Stage 0: Requirements handoff 👤
- `original_requirements_handoff.md`: blocks, exact MPNs, connector → edge map, size target, layers, current budget,
  fab house and quantity. Keep a decisions log. The newest handoff wins over older notes.
- Gate: owner confirms the parts and the edge map.

### Stage 1: Datasheets and circuit (`design.py`)
- Every datasheet goes in `datasheets/` and is listed in `datasheets_used.txt`.
- Write `design.py`. Net names must be meaningful (`VSYS`, `M1_OUT1`, `ENC3_B`): netclasses and widen targets key
  on them. Give each part a `group` (block).
- Put set-point math in the docstring/comments (UV/OV dividers, current limits, inrush).
- Simulate any custom logic (`latch_sim.py`: found the power-up race, fixed by moving C14 to the always-on rail).
- Gate: `REVIEW.md`, pass 1 (pinouts, abs-max, required externals).

### Stage 2: Symbols, footprints, schematic
- `gen_symlib.py` (pin tables from datasheets), `gen_fp.py` (from maker drawings / DXF drill files).
- Stock KiCad 10 footprints where possible, but **check pad roles** (the 4-terminal shunt's Kelvin and current pads
  were swapped in the first draft).
- `gen_sch.py` → net-label schematic.
- Commands:
  ```
  python gen_symlib.py ; python gen_fp.py ; python gen_sch.py
  kicad-cli sch export netlist --format kicadsexpr -o mse_control.net mse_control.kicad_sch
  kicad-cli sch erc --severity-error -o erc.rpt mse_control.kicad_sch
  python check_netlist.py mse_control.net ; <KiCad python> check_pads.py
  ```
- Gate: ERC 0/0, netlist 0 mismatches, pads 0 mismatches, `REVIEW.md` pass 2 against the PDFs. 👤 schematic PDF.

### Stage 3: Board setup (inside `gen_pcb.py`)
- 4 layers. In1/In2 set to type `power`. 1.6 mm. Vias tented both sides.
- Rules: clearance 0.15, min track 0.15, via min 0.5, min drill 0.3, hole clearance 0.15, hole-to-hole 0.25,
  copper-to-edge 0.3.
- Netclasses (by `/NET` pattern, written into `.kicad_pro`):
  - `Default` 0.2 / 0.15, via 0.6/0.3
  - `Pwr` 0.45 / 0.15, via 0.8/0.4 (fits between 0.65 mm-pitch pins; widened later)
  - `Big` 1.5 / 0.25, via 0.8/0.4 (nets whose pads are all large: output terminals)
- Zones: In1 GND, In2 VSYS over `ZONE_BOX` (0.3 mm inside the edge).

### Stage 4: Placement (`placement.py`) 👤
How it's written:
- `at(ref, x, y, rot, side)` for small parts.
- `box(ref, rot, side, l=/r=/t=/b=/cx=/cy=)` to align a **courtyard edge** to a board edge or another part. Edge
  connectors use `E = -0.2` (courtyard 0.2 mm past the edge = body 0.3 mm inside).
- `row(refs, x0, y0, dx, dy, rot, side)` for resistor/cap rows.
- A **parametric block function** for repeated blocks: `driver(U, x, y, first_C, R_ipropi, mirrored)` places one
  DRV8874 with its CFLY, VCP, VM caps, IPROPI resistor and 100 µF bulk cap. It's called 4×.
- Comments record the mechanical facts behind each choice (WAGO wire-entry face from the side elevation, XT60 pin 2
  = + on the left, etc.).

Placement rules that made this board good:
1. **Mechanical frame first:** outline, M3 holes 4.5 mm from corners, then every connector on its edge with wire
   entries facing out. Front edge: Jetson, USB hub, LiDAR, SEN66, glow, IR, **with their PTC fuses in between**.
   Left: M1, dock, M2. Right: M4, fan, button, M3. Rear: XT60 + 20 A fuse, Pico USB, USB-C.
2. **Power flows one way:** battery corner (rear-left) → shunt (INA226 underneath) → LTC4368 switch → VSYS enters
   the In2 plane through an 11-via field → plane feeds everything.
3. **DC-DC modules in the centre** (5 V above 12 V), so the trunks to the front terminals are short.
4. **Each motor driver behind its motor terminal + encoder socket.** Encoder sockets just inboard of the motor
   terminals.
5. **MCU (Pico) at the rear edge**, USB facing out. Low-side output buffers and MOSFETs above it, near the outputs.
6. **Bottom side = small parts under the block they serve:** INA226 under the shunt, the always-on LDO + latch logic
   under the Pico, the encoder RC networks under the Pico, the LTC/dock dividers. Only 0603/SOT-23/MSOP on the bottom.
7. Grow the board instead of cramming (~7700 mm² of parts → 120 × 90 instead of 100 × 80). Tell the owner early.
- Loop: edit `placement.py` → `<KiCad python> gen_pcb.py` (prints overlaps) → `dump_layout.py` →
  `review_plot.py` / `render.sh` → look → repeat.
- Gate: courtyard overlaps 0, DRC on the placed board (`drc_placed.json`) clean apart from unrouted, labelled
  picture (`labelled_plot.py`). 👤 owner approves.

### Stage 5: Hand copper (`placement.py` `TRACKS` / `VIAS`)
- Format: `(net, layer, width, [points])`. Points may be `(x, y)`, `"REF.PAD"`, `"REF.PAD#i"`, `"REF.PAD@y"`.
  Vias: `(net, x, y[, dia, drill])`, default 0.8/0.4. Everything is added **locked**.
- Drawn by hand on this board:
  - battery + (3.5 mm) and fused battery (4.0 mm) **on both outer layers in parallel**, tied with vias
  - battery − to the shunt with a via column, and the shunt GND end with 6 vias into the GND plane
  - the dock branch, the main-switch source band and sense path, and the VSYS 11-via entry
  - VSYS via groups at the fuse inputs, 5 V and 12 V trunks
  - per-driver escapes for OUT2, VM, VREF, charge pump (VCP/CPH/CPL) and PMODE, so the router can't box them in
  - one long encoder signal (ENC1_A)
- Gate: DRC clean, `audit_power.py` OK (after routing, with `tracks.json`).

### Stage 6: Routing and finishing (`finish.sh`)
First routing (once, or after a placement change):
```
<KiCad python> gen_pcb.py ; <KiCad python> export_dsn.py
java ... freerouting-2.6.0.jar -de mse_control.dsn -do mse_control.ses --router.autorouter.max_passes=40 --router.autorouter.via_in_pad=false --router.autorouter.via_touching_pad=false ...   # keep the result as *_passN.ses
```
Leftovers: `zoom_plot.py dump` → `python patch_route.py NET A.p B.q x0 y0 x1 y1 [--rip ...]` → `patch_tracks.json`.
(This board: M3_IN1 needed ENC3_B ripped up first, then ENC3_B was re-routed. 6 and 10 vias, with short In2 hops.)

Then the routed board is **always rebuilt** with `bash finish.sh`:
1. `gen_pcb.py` (fresh placed board) → copy `mse_control_pass2.ses` → `import_ses.py` (+ GND pours)
2. `apply_patch.py` (locked patch copper)
3. DRC → `fix_clearance.py` → DRC → `fix_dangling.py` → DRC
4. `widen.py apply` → DRC → up to 5× `widen.py fix` until 0 violations
5. Up to 5× full DRC with `--schematic-parity --severity-all`, stepping back widening on any error
6. Prints `FINAL DRC: … | unconnected 0 | schematic parity 0`
- Gate: 0 errors, 0 unconnected, 0 parity. Every warning explained (here: 15 silk-at-edge + 1 stub).
  `audit_power.py`: no LOW pads beyond `audit_power_baseline.txt`. 👤 owner reviews.

### Stage 7: Labels and final re-check 👤
- `autolabel.py` → `labels.json` → `gen_pcb.py` (and then `finish.sh` again). Fixed notes go on B.SilkS
  (board name, orientation, terminal pin-1 convention, jumper meaning).
- **Fresh-eyes re-check, block by block.** On this board it found the latch race, the inward-facing SEN66 socket,
  too few power vias (3→11, 3→6, 2→4) and a missing encoder "G" mark.

### Stage 8: Fab package
- `bash make_fab.sh` → `fab/` + copy to `Downloads\MSE PCB r1`.
- `<KiCad python> check_package.py "<Downloads\MSE PCB r1>"`.
- `README_fab.txt`: stack-up, finish, tenting, electrical test, two-sided assembly, sourcing rule ("authorized
  distributors or LCSC only, no substitutes"), Pico reflowed flat, Pololu modules not fitted.
- Gate: package check passes, stock re-checked. 👤 **The owner orders. Claude never does.**

### Stage 9: Reviewer package and bring-up
- Copy into the `00_…/1_…/2_…/3_…` structure. Write `00_READ_ME_FIRST_reviewer.md`, `RISKS.txt`,
  `POWER_UP_TEST_PLAN.md` (bench supply with current limit first, battery last, TP table, stop on the first
  mismatch) and `STATUS.md`.

---

## 5. Skills to build

Each skill = `SKILL.md` + the generic versions of the scripts above (remove board names, read `NAME` from config).
A `kicad-pcb-cowork` skill already exists (plan-and-step layout with approval gates). Extend it or keep these
separate.

| # | Skill | Purpose | Scripts it owns | Gate it enforces |
|---|---|---|---|---|
| 1 | `pcb-requirements` | Capture the handoff + decisions log | template | parts have MPNs, every connector has an edge, current budget |
| 2 | `datasheet-check` | 2-pass pin-by-pin check, set-point math | `REVIEW.md` template, `pin_audit` | every pin/dimension cites a page |
| 3 | `circuit-as-code` | `design.py` conventions, symbol choice | `design.py` skeleton, `gen_symlib`, `gen_sch`, `symdump`, `kisexp` | ERC 0, `check_netlist`, `check_pads` |
| 4 | `footprint-from-drawing` | Custom footprints from drawings/DXF | `gen_fp` | pad table vs drawing, pin-1, courtyard |
| 5 | `board-setup` | Rules for the target fab, netclasses by net name, plane layers as `power` | `gen_pcb.write_project` / `build` | rules ≥ fab minimums; `.kicad_dru` checked in GUI |
| 6 | `pcb-placement` | `at/box/row` + block functions, edge map, two-sided rules, review loop | `placement.py` skeleton, `dump_layout`, `review_plot`, `render.sh`, `labelled_plot` | 0 overlaps, labelled picture approved |
| 7 | `power-copper` | Hand tracks/vias with pad references, parallel layers, via fields | `TRACKS/VIAS` patterns, `audit_power`, `zoom_plot` | power audit OK |
| 8 | `autoroute-freerouting` | DSN → Freerouting 2.6 headless → SES, pass bookkeeping | `export_dsn`, `import_ses`, `strip_pours` | router log, unrouted count |
| 9 | `patch-router` | Finish leftover nets deterministically | `patch_route`, `apply_patch` | DRC clean, In1 never used, plane hops recorded in RISKS |
| 10 | `pcb-finish` | Clean-up + widen + DRC-to-zero loop | `finish.sh`, `fix_clearance`, `fix_dangling`, `widen`, `drcsum` | 0 errors / 0 unconnected / 0 parity |
| 11 | `circuit-sim-check` | Behavioural sims of custom logic / power-up | `latch_sim` pattern | safe start state over tolerance sweep |
| 12 | `fab-package` | Gerbers, drill, pos, BOM, PDFs, renders, fab README | `make_fab.sh`, `make_bom`, `check_package` | package check, BOM == PnP |
| 13 | `review-package` | Reviewer README, RISKS, test plan, status, pictures | templates | every risk classified |
| 14 | `layout-review` | Independent review of a routed board | `zoom_plot`, `drcsum` | findings "must / should / fine" with refs + coordinates |

Orchestrator `pcb-design-as-code`: runs stages 0–9, stops at each 👤 gate, updates `STATUS.md`.

**Generalize before reuse:** a shared `board.toml` (name, size, layers, fab rules, KiCad/Freerouting/JRE paths,
deliverable folder), so no script hard-codes `mse_control` / `MSE PCB r1`.

---

## 6. Known issues in the current scripts (fix when turning them into skills)

- `build_all.sh` was **rewritten for MSE on 10 Dec 2026** (it had been the Sniffi version). Tested end to end on a
  scratch copy with KiCad 10.0.7: 0 errors / 0 unconnected / 0 parity / 16 warnings, PACKAGE OK.
  `--reroute` is untested (no Freerouting on that machine).
- `check_mech.py` (Sniffi MMA case check: XT30, ESP32, lid ears) was **deleted on 10 Dec 2026**. MSE has no
  mechanical check script yet. A case-fit check (part heights, outline, holes, connector edges) is a skill to build.
- `set_dnp.py` (Sniffi leftover that marked J1/J2, the XT60 and the dock terminal on MSE, as not fitted) was
  **deleted on 10 Dec 2026**. DNP comes only from `design.py` `dnp=True`, applied by `gen_pcb.py`.
- Sniffi/MMA names in the `gen_sch.py` docstring, the `make_fab.sh` header and the `gen_pcb.py` / `check_pads.py`
  library comments were corrected on 10 Dec 2026 (comments only, no code change).
- The board in `1_KiCad_project/` was re-saved in KiCad on 10 Dec 2026 and no longer byte-matches
  `MSE_Robot\pcb\control_r1\mse_control.kicad_pcb` (3 Dec). Rebuild from the scripts if in doubt.

## 7. Lessons and gotchas

- Lock every hand-drawn item. Locked = protected in the DSN, and the clean-up scripts skip locked copper.
- Add the outer GND pours **after** routing. Pours before routing block the autorouter.
- **Freerouting 2.6 puts vias in/touching pads unless told not to.** It copies the choice from the vias already on the
  board ("The board's own vias decide: router.autorouter.via_in_pad = true" in route.log). The r1 route has 163 such
  vias, all on the pad's own net, so KiCad DRC passes. Pass `--router.autorouter.via_in_pad=false
  --router.autorouter.via_touching_pad=false` (added 10 Dec 2026, not yet tested on a real run) and gate with
  `check_via_pads.py`.
- Freerouting leaves hair-thin stubs, odd via drills, clearance misses by ~0.01 mm and dangling ends. Fix them
  by script on every rebuild (`import_ses`, `fix_clearance`, `fix_dangling`).
- Route power nets at a pin-pitch-safe width, then widen by script with automatic step-back.
- Draw escapes for crowded IC pins (charge pump, VREF, mode pins) by hand before routing.
- Check footprint pad **roles** (Kelvin vs current, MOSFET tab, exposed pads), not only pin numbers.
- Check connector orientation against the maker's side view and the 3D render. Mark pin 1 / G / ± on every
  polarised connector. If a maker gives no polarity, add a meter check to the test plan.
- Timing caps in custom latches go on the always-on rail. Simulate.
- Size via counts with the power audit, not by eye.
- `kicad-cli` hides `.kicad_dru` errors. Use `memberOfFootprint()`.
- Wrap every long CLI step in `timeout`. Use `os._exit(0)` in pcbnew scripts.

## 8. Working rules for Claude in this project

- Edit the **source scripts**, then rebuild (`gen_pcb.py` → `finish.sh` → `make_fab.sh`). Never patch the
  generated KiCad files by hand, and never in the GUI.
- Don't mark a stage done until its gate passes. Report failures with the real output.
- Don't place orders, email suppliers, or share files outside without the owner's explicit OK.
- Keep `STATUS.md`, `RISKS.txt` and `REVIEW.md` current, with dates.
- Write for a non-specialist owner: plain words, what was checked, what is still a risk.
