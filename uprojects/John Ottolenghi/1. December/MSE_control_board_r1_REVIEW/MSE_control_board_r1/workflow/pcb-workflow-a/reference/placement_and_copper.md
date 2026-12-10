# Placement and hand copper (`placement.py`)

Coordinates are KiCad board mm: x to the right, y down, origin at the top-left corner of the outline.
Rotation is counter-clockwise seen from the top. Full example: `examples/mse_control_r1/placement.py`.

## API

```python
W, H = 120.0, 90.0                     # board size (check_package.py checks the gerber outline against this)
R_CORNER = 3.0
ZONE_BOX = [(0.3, 0.3), (W - 0.3, 0.3), (W - 0.3, H - 0.3), (0.3, H - 0.3)]   # planes and pours
OUTLINE = [("line", p0, p1), ("arc", start, mid, end), ...]

at(ref, x, y, rot=0, side="F")         # footprint ORIGIN at (x, y). side "B" = flipped to the bottom
box(ref, rot=0, side="F", l=, r=, t=, b=, cx=, cy=)
                                       # align the ROTATED COURTYARD: one of l/r/cx and one of t/b/cy
row(refs, x0, y0, dx, dy=0, rot=0, side="F")   # rows of passives
```

- **Edge connectors:** `box(ref, rot, l=E)` with `E = -0.2`. The courtyard sits 0.2 mm past the edge, so the
  body is 0.3 mm inside the board.
- **Repeated blocks:** write a function that places the whole block relative to one point and call it once per
  copy. MSE: `driver(U, x, y, first_C, R_ipropi, mirrored)` places a DRV8874 + CFLY + VCP + VM caps + IPROPI
  resistor + 100 µF.
- **Comment the mechanical facts** behind each choice (which face a wire enters, which pin is +, which datasheet
  figure).
- Parts missing from `PLACE` are parked off-board and listed as `unplaced:`. The build stops on them.

## Placement rules

1. **Mechanical frame first:** outline, mounting holes, then every connector on the edge from the handoff's edge
   map, with wire entries facing out (check the maker's side view). Write down which edge is the robot's
   front/left.
2. **Power flows one way:** battery input corner → fuse → shunt → main switch → into the main power plane through a
   via field → the plane feeds everything.
3. **DC-DC modules central**, so the rail trunks to the output terminals are short.
4. **Each driver behind its connector:** motor driver directly behind its motor terminal and encoder socket, bulk
   cap beside VM.
5. **MCU at an edge** with its USB facing out. Logic/buffers between the MCU and the connectors they serve.
6. **PTC fuses / load switches directly behind the output terminals** they protect (MSE: in the gaps between the
   front terminals).
7. **Bottom side** = only small parts (0603, SOT-23, MSOP), placed **under the block they belong to**: current
   monitor under its shunt, logic under the MCU, decoupling under IC power pins. THT and tall parts go on top.
8. **Leave routing channels** between blocks, especially across MCU pin rows. Keep signal parts out from under
   high-current paths.
9. **Thermal:** exposed-pad power ICs get thermal-via footprints and copper on both sides. Keep them apart.
10. **Size honestly:** add up the courtyard areas first (MSE: ~7700 mm² → 120 × 90 instead of 100 × 80). Grow the
    board rather than cram it, and tell the owner early.

## Hand copper

```python
TRACKS.append((net, layer, width_mm, [point, point, ...]))
VIAS.append((net, x, y))               # default 0.8/0.4 power via
VIAS.append((net, x, y, 0.6, 0.3))     # signal via
```
Points can be `(x, y)`, `"REF.PAD"`, `"REF.PAD#i"` (the i-th pad with that number) or `"REF.PAD@y"` (the pad's x at
board y, for a straight drop). Net names are without the leading `/`. Everything is added **locked**, so the
autorouter routes around it and the clean-up and widen steps never touch it.

What to draw by hand:
- **Battery path** on both outer layers in parallel (MSE: 3.5–4.0 mm), tied with via groups along the way.
- **Battery minus to the shunt**, and the shunt's GND end into the GND plane with a via group (MSE: 6 vias).
- **Main switch:** source band, drain → sense resistor, sense resistor → main plane through a via field (MSE: 11 ×
  0.8/0.4). Keep the gate pins clear.
- **Kelvin sense lines** from the shunt's inner pads (check the footprint's pad roles).
- **Rail trunks** from the DC-DC outputs to the output terminals or fuses (MSE: 5 V 2.5 mm, 12 V 1.5 mm).
- **Via groups** at the fuse inputs that take power from the plane (MSE: 3 each).
- **Escapes for crowded IC pins** so the router can't box them in: charge pump (VCP/CPH/CPL), VREF, mode pins, an
  OUT pin behind decoupling caps.

Size widths and via counts from current with `audit_power.py` (IPC-2221, outer layer, 1 oz, 20 °C rise; 0.4 mm
drill via ≈ 2.5 A, 0.3 mm ≈ 1.8 A). Don't size them by eye. MSE's final re-check found too few power vias.
