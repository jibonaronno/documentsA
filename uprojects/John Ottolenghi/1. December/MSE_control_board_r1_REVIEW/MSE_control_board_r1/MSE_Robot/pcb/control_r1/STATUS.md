# MSE control board r1 — status (updated 2 Dec 2026, late evening)

Source of truth: `design.py` (parts, values, MPNs, nets) + `placement.py` (outline, positions, hand-drawn power copper).
Everything else is generated.  Datasheet check log: `REVIEW.md`.  Test plan: `POWER_UP_TEST_PLAN.md`.

## Rebuild
```
python gen_symlib.py ; python gen_fp.py ; python gen_sch.py
kicad-cli sch erc / sch export netlist ; python check_netlist.py mse_control.net ; <KiCad python> check_pads.py
<KiCad python> gen_pcb.py ; <KiCad python> dump_layout.py ; python autolabel.py ; <KiCad python> gen_pcb.py
<KiCad python> export_dsn.py ; Freerouting (see build_all.sh) ; <KiCad python> import_ses.py ; DRC ; bash make_fab.sh
python make_bom.py
```

## Done
- Datasheets / drawings in `datasheets/` (Brett OK'd 2 Dec).
- Circuit: 210 parts, 142 nets. ERC 0 errors / 0 warnings; schematic = design.py (0 mismatches); every pad matches a pin.
- BOM with MPNs for every fitted line.
- Custom footprints from makers' drawings: Pololu D36V50Fx + S13V25Fx, CSD18510Q5B, DMT6007LFG, Bourns MF-LSMF 2920,
  DRV8874 PWP0016J. Library footprints checked: XT60PW-M, Keystone 3568, Nano2 154, WAGO 2601, JST GH, WSK2512, Pico SMD.
- Board 120 x 90 mm (grew from the 100 x 80 target: the parts need ~7700 mm² before routing). Placement 0 overlaps,
  DRC 0 errors on the placed board. Wire entries of all lever terminals face the board edges (checked against WAGO's drawing).
- Power copper hand-drawn: battery +/- , 20 A fuse path, main switch, dock path, 5 V and 12 V trunks.

## Finished 3 Dec 2026 (after the final re-check)
- Re-check found and fixed: on/off latch power-up race (C14 to +3V3_AO, `latch_sim.py`), SEN66 socket direction,
  via counts on VSYS / GND / BATT_N, missing encoder "G" mark.
- Routed: 0 errors, 0 unconnected, 0 schematic differences. 16 cosmetic warnings.
- Rebuild the routed board from scratch: `bash finish.sh` (gen_pcb -> mse_control_pass2.ses -> apply_patch -> clean-up
  -> widen -> full DRC), then `bash make_fab.sh`, then `<KiCad python> check_package.py "<Downloads\MSE PCB r1>"`.
  `patch_tracks.json` holds the two maze-routed nets (M3_IN1, ENC3_B; made with `patch_route.py`).
- `audit_power.py`: power-copper audit.  Package handed to the "1st Product" chat to set up the PCBWay order
  (NOT to be placed without Brett's OK).

## Open items
1. (closed 3 Dec) Encoder order confirmed; orientation checked with a meter at first power-up (test plan step 0).
2. (closed 2 Dec, Brett) Pico TP2 = D-, TP3 = D+: use the official KiCad footprint labels (match datasheet fig. 5); no meter check.
3. (closed 2 Dec, Brett) PicoBlade 53047-0410: KiCad official library footprint accepted; Molex drawing optional.
4. Board size 120 x 90 and the connector edges must go to the case-CAD chat.
