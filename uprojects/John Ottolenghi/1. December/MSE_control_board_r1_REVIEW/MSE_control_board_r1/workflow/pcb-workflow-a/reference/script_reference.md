# Script reference

"KiCad" = run with KiCad's Python (`<KiCad>\bin\python.exe`, has `pcbnew`). "py" = system Python 3.
`<name>` = board file stem (`--name` of `init_board.py`).
KiCad-Python scripts end with `sys.stdout.flush(); os._exit(0)` (pcbnew can hang on exit). Keep that pattern.

## Pipeline scripts (`scripts/`)

| Stage | Script | Runs with | What it does |
|---|---|---|---|
| Symbols | `gen_symlib.py` | py | Writes `<lib>.kicad_sym` from `SYMS` (pin tables from datasheets). |
| Footprints | `gen_fp.py` | py | Writes `<lib>.pretty/` with an `FP` builder class + `module()` helper, from maker drawings. |
| Schematic | `gen_sch.py` | py | One sheet, every pin joined by a net label. Stock symbols from KiCad (`KICAD_BIN`) + the project lib. |
| Schematic | `symdump.py Lib:Sym ...` | py | Prints a library symbol's pins (for choosing symbols). |
| Schematic | `kisexp.py` | – | Minimal KiCad s-expression reader/writer (used by `gen_sch`, `check_netlist`, `gen_pcb`). |
| Check | `check_netlist.py <name>.net` | py | KiCad netlist == design.py. Prints `mismatches: N`. |
| Check | `check_pads.py` | KiCad | Every schematic pin has a pad and the reverse. Prints `problems: N`. |
| Board | `gen_pcb.py` | KiCad | Writes `.kicad_pro` (rules, netclasses) and a fresh 4-layer board. It places parts from `placement.PLACE`, assigns nets, adds the locked hand copper, the planes, rule areas and labels. Parks unplaced parts off-board. Prints `unplaced: [...]` and `courtyard overlaps: N`. |
| Review | `dump_layout.py` | KiCad | Writes `layout.json` (courtyards, pads, refs). |
| Review | `review_plot.py [out.png] [--nets]` | py | Placement picture from `layout.json`. |
| Review | `labelled_plot.py out.png` | py | Labelled block picture for the owner (`BLOCKS`). |
| Review | `render.sh [zoom]` | bash | `preview.png` of selected layers (`LAYERS=`). |
| Review | `zoom_plot.py dump` / `zoom_plot.py x0 y0 x1 y1 out.png` | KiCad / py | `tracks.json` (all copper with nets) / zoomed copper picture with pad numbers and nets. |
| Labels | `autolabel.py` | py | Free silkscreen spots near each connector → `labels.json` (read by `placement.py`). |
| Route | `export_dsn.py` | KiCad | Board → `<name>.dsn`. |
| Route | `import_ses.py` | KiCad | `<name>.ses` → board. Fixes stubs < 0.15 mm and annular rings, then adds the GND top/bottom pours. Run it on a board fresh from `gen_pcb.py`. |
| Route | `strip_pours.py` | KiCad | Removes those pours (to go back to the router). |
| Patch | `patch_route.py NET A.p B.q x0 y0 x1 y1 [--rip N1,N2] [--padmargin m]` | py | Grid maze router (0.05 mm) in a window. Appends to `patch_tracks.json`. Needs `tracks.json`. |
| Patch | `apply_patch.py` | KiCad | Lifts the router copper of the `rip` nets, then adds the patch copper, locked. |
| Clean | `fix_clearance.py drc.json` | KiCad | Narrows unlocked tracks that miss clearance by a hair. |
| Clean | `fix_dangling.py drc.json` | KiCad | Deletes dangling stubs < 3 mm. |
| Widen | `widen.py apply` / `widen.py fix drc.json` | KiCad | Widens nets to `TARGET`, then steps back colliding segments (target → middle → original). |
| Check | `check_via_pads.py [board]` | KiCad | Vias in or touching SMD pads. Autorouted = error (exit 1), locked = info. |
| Check | `drcsum.py drc.json [N]` | py | Short DRC summary. |
| Audit | `audit_power.py` | py | Per high-current pad: track amps (IPC-2221, outer, 1 oz, 20 °C) + via amps (0.4 drill 2.5 A, 0.3 drill 1.8 A). Prints `pads below their current: N`. Needs `tracks.json`. |
| Fab | `make_bom.py` | py | BOM csv + xlsx from design.py, grouped by MPN. Not-fitted parts, test pads and holes at the end. |
| Fab | `make_fab.sh` | bash | Gerbers, drill, pos, BOM, schematic PDF, assembly PDF/PNG, renders, final DRC. Copies to `FAB_DEST` (default `Downloads\<deliver>`). |
| Fab | `check_package.py "<folder>"` | KiCad | All layers + drills, outline = `placement.W × H`, drill hits == board holes, BOM == PnP, nothing stale. |
| Run | `finish.sh` | bash | Routed-board rebuild from `SES=` (default `<name>_pass2.ses`). |
| Run | `build_all.sh [--no-fab\|--reroute]` | bash | The whole pipeline with gates (see SKILL.md). |

## Board files (one set per board, from the example or written new)

| File | What |
|---|---|
| `design.py` | Circuit as data. |
| `placement.py` | `W`, `H`, `OUTLINE`, `ZONE_BOX`, `PLACE`, `TRACKS`, `VIAS`, `POWER_ZONES`, `RULE_AREAS`, `LABELS`, `DRAWINGS`. |
| `*_sim.py` | Optional behavioural sims. Each must print `SIM PASS` when it passes. |
| `<name>_passN.ses` | Saved Freerouting results. The accepted one is the `finish.sh` default. |
| `patch_tracks.json` | Patch copper (format in `routing.md`). |
| `labels.json` | Written by `autolabel.py`. |
| `audit_power_baseline.txt` | LOW pads the owner has accepted (label column of `audit_power.txt`). Optional. |
| `fp-lib-table`, `sym-lib-table` | So the KiCad GUI finds the project library. |
| `README_fab.txt`, `POWER_UP_TEST_PLAN.md`, `labelled.png` | Copied into the package by `make_fab.sh`. |

## Board-specific sections inside the scripts (edit for every new board)

`init_board.py` renames the files and libraries. The **data** below is still MSE's until you change it.

| Script | Section | What to set |
|---|---|---|
| `gen_pcb.py` | `NETCLASSES` | Net lists for `Pwr` and `Big`. |
| `gen_pcb.py` | `zone("VSYS", In2_Cu …)` near the end; `zone("GND", In1_Cu …)` | Plane nets. Change `VSYS` to the board's main power net. |
| `gen_pcb.py` | design rules in `write_project()` / `build()` | Only if the fab house differs. |
| `gen_symlib.py` | `SYMS` | The board's custom symbols. |
| `gen_fp.py` | footprint definitions after the `FP` class | The board's custom footprints. |
| `gen_sch.py` | `title_block` (title, rev) | Board title. |
| `widen.py` | `TARGET` | Target width per power net. |
| `audit_power.py` | `CHECKS` = (label, ref, pad, amps) | Every high-current pad. Also `net in ("VSYS", "GND")` = plane nets. |
| `autolabel.py` | `LABELS` | Silkscreen text per connector ref. |
| `labelled_plot.py` | `BLOCKS`, `ax.set_title(...)` | Functional blocks and title for the owner picture. |
| `patch_route.py` | `LAYERS`, `LAYER_COST` | Which plane may be hopped (never the GND plane). |
| `import_ses.py` | GND pour net/name | Only if GND isn't `/GND`. |
| `make_fab.sh`, `check_package.py` | gerber layer lists | Only for a layer count other than 4. |
| `build_all.sh` | header comments | Board name. |
