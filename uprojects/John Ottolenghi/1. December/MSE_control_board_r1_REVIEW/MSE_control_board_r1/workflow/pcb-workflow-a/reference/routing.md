# Routing: Freerouting, patches, finishing, hand fixes

## 1. Freerouting (first route, or after a placement change)

`bash build_all.sh --reroute` runs:
```
<KiCad python> export_dsn.py                                   # board -> <name>.dsn
java -Djava.awt.headless=true -jar freerouting-2.6.0.jar -de <name>.dsn -do <name>_passN.ses \
     --router.autorouter.max_passes=40 \
     --router.autorouter.via_in_pad=false --router.autorouter.via_touching_pad=false \
     --gui.enabled=false --usage_and_diagnostic_data.disable_analytics=true --api_server.enabled=false
```
- 25-minute ceiling (`timeout 1500`). The log goes to `route.log`. It never overwrites an existing pass.
- The locked hand copper is exported as protected, so the router keeps it. The In1/In2 planes are `power` layers,
  so the router stays off them.
- **Via in pad:** without the two `false` settings, Freerouting 2.6 copies the choice from the vias already on the
  board ("The board's own vias decide: router.autorouter.via_in_pad = true"). MSE r1 got 163 vias on SMD pads that
  way. KiCad DRC doesn't flag same-net vias in pads, so `check_via_pads.py` (build step 5b) does.
  *The two settings were added after MSE r1 and haven't been tested on a real run yet:* check `route.log` and
  step 5b after the first one.
- `-mp 40` is deprecated in 2.6.0. Use `--router.autorouter.max_passes=40`.
- Review the new pass with `build_all.sh --no-fab` (set `SES=<name>_passN.ses` or change the default in
  `finish.sh`). When the owner accepts it, make it the `finish.sh` default.

## 2. Leftover connections: `patch_route.py` → `patch_tracks.json`

When Freerouting leaves connections unrouted (MSE: 2 of 452):
```
<KiCad python> zoom_plot.py dump                                     # tracks.json = current copper
python patch_route.py NET REF.PAD REF.PAD x0 y0 x1 y1 [--rip NET2]   # window x0..x1, y0..y1 in mm
python zoom_plot.py x0 y0 x1 y1 check.png                            # look at it
```
- Grid maze router at 0.05 mm. Layers F.Cu, B.Cu, and the inner power plane at 4× cost as a last resort. **Never
  the GND plane.** A hop on the power plane leaves a thin slit, so record it in RISKS.
- Obstacles = all other-net copper, grown by half the track width + clearance + margin.
- `--rip NET2`: lifts NET2's autorouted copper first (then route NET2 again as its own entry).

### `patch_tracks.json` format
A list. Entries are applied in order:
```json
[{ "net": "M3_IN1", "frm": "U9.6", "to": "U14.1",
   "width": 0.2, "via": [0.6, 0.3],
   "rip": ["ENC3_B"],
   "tracks": [["F.Cu", 85.7, 74.5, 87.4, 74.5], ["In2.Cu", 89.85, 71.4, 91.65, 67.75]],
   "vias":   [[88.95, 76.05], [89.85, 71.4]] }]
```
- `tracks`: `[layer, x1, y1, x2, y2]` mm.
- `vias`: `[x, y]`, size from `via`, through-hole F.Cu–B.Cu.
- `rip`: nets whose **unlocked (autorouted) copper is deleted** before this entry's copper is added. A ripped net
  must therefore be **complete** in the file (its own entry), not just the changed piece.
- `apply_patch.py` adds everything **locked**.

## 3. Finishing: `finish.sh` (the routed-board rebuild)

1. `gen_pcb.py`: fresh placed board.
2. Copy `${SES:-<name>_pass2.ses}` → `<name>.ses`, then `import_ses.py`.
3. `apply_patch.py`.
4. DRC → `fix_clearance.py` → DRC → `fix_dangling.py` → DRC.
5. `widen.py apply` → DRC → up to 5 × `widen.py fix` until 0 violations.
6. Up to 5 × full DRC (`--schematic-parity --severity-all`), stepping back widening on any error.
7. Prints `FINAL DRC: … | unconnected 0 | schematic parity 0`.

Clean-up only touches **unlocked** copper. Hand copper and patches are safe.

## 4. Capturing hand fixes made in the KiCad GUI

GUI edits disappear on the next rebuild unless they're written back:
- **Moved parts:** copy the new positions into `placement.py` (`at(...)` with the KiCad origin, rotation, side).
- **Rerouted nets:** export each changed net **completely** (every segment and via of that net from the edited
  board) into `patch_tracks.json`, with the net itself in `rip`, so its autorouted copper is replaced. A small
  KiCad-Python script can read the edited board and write those entries. Then rebuild and confirm:
  0 errors / 0 unconnected / 0 parity, and 0 vias in pads.
- **Many changes** (e.g. most vias moved): it may be cleaner to reroute (`--reroute`, via-in-pad off) and patch only
  what is left.
