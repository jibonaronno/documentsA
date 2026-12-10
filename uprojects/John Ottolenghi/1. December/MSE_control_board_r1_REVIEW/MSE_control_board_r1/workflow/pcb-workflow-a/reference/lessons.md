# Lessons and gotchas (MSE4 control r1, Sniffi r1–r3)

## KiCad
- `kicad-cli` DRC does **not** report syntax errors in `.kicad_dru` custom rules: a bad rule silently does nothing.
  Check custom rules once in the GUI. Use `memberOfFootprint('REF')`, not `A.Parent.Reference`.
- KiCad DRC allows **same-net vias in SMD pads**. Use `check_via_pads.py`.
- Run `pcbnew` scripts with KiCad's own Python, and end them with `os._exit(0)`. Load the board fresh in each
  script.
- Wrap every long CLI step in `timeout`, and use `set -euo pipefail` in bash. Without `pipefail`, `cmd | tail -1`
  hides failures.
- Schematic parity needs the `unconnected-(...)` net names copied from the netlist into the board (`gen_pcb.py`
  does this).

## Freerouting
- Turn off via-in-pad and via-touching-pad explicitly (see `routing.md`).
- It leaves hair-thin stubs, odd via drills, clearance misses of ~0.01 mm and dangling ends. Fix them by script on
  every rebuild (`import_ses`, `fix_clearance`, `fix_dangling`).
- It won't finish every net on a dense board. Use the deterministic patch router, not GUI hand routing.
- Lock all hand copper. Add the outer GND pours **after** routing (pours before routing block the router).
- Route power nets at a pin-pitch-safe width (0.45 mm), then widen by script with automatic step-back.
- Keep the saved `.ses` passes. Never rerun the router over the accepted pass.

## Circuit and footprints
- Check footprint pad **roles**, not just pin numbers: Kelvin vs current pads on shunts (swapped in the MSE first
  draft), MOSFET tab, exposed pads.
- Custom latches: timing capacitors go on the always-on rail. Simulate power-up over tolerances.
- Every IC pin is checked against the datasheet twice, with page references (`REVIEW.md`).

## Layout
- Connector orientation is easy to get wrong (MSE: SEN66 socket facing inward; WAGO wire entry). Check against the
  maker's side view and the 3D render.
- Every polarised connector gets a silkscreen pin-1 / "G" / +/− mark. If the maker's drawing has no polarity, say
  so in RISKS and add a meter check to the test plan.
- Size via counts with the power audit (MSE re-check: 3 → 11 VSYS, 3 → 6 GND, 2 → 4 battery minus).
- The power audit is IPC-2221 and pessimistic for very short tracks. Keep a reviewed `audit_power_baseline.txt`
  rather than pretending the board passes at the fuse rating.
- Grow the outline early rather than cramming. The case CAD depends on it.
- Two-sided assembly costs more: keep the bottom side to small passives and simple ICs.

## Process
- Do a fresh-eyes re-check, block by block, before ordering. On MSE it found 4 real bugs.
- Clean leftovers out of cloned scripts (MSE carried a Sniffi `set_dnp.py` that would have marked the battery
  connector not fitted).
- Fab package: the owner orders, Claude never does. Tell the fab house: authorized distributors or LCSC only, no
  substitutes, the exact suffixes of critical parts (e.g. LTC4368-**1**).
