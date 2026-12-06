SNIFFI TAIL USB BOARD, REV 1  (sniffi_tail_usb)        2026-12-03
Small second board in the same order as the Sniffi main board (MMA r2). It carries the USB-C charging socket, centred on the
back of the handheld; an 8-wire lead, soldered at both ends, joins it to the main board.

BOARD
  Outline        13.0 x 24.0 mm rectangle, corner radius 1 mm.
  Layers         2 copper, 1.6 mm FR-4, 1 oz. GND pour on both sides.
  Rules          min track 0.2 mm (VBUS/GND 0.6), min clearance 0.15 mm, vias 0.6/0.3 and 0.8/0.4, tented.
  Finish         ENIG preferred (same as the main board), green mask, white silk.
  Holes          1 x 3.2 mm NPTH (M3) at (6.5, 21.4), the inner end. 8 x 1.0 mm plated holes (J2) for the lead.

PARTS (all on the TOP side; 3 placed parts)
  J1  GCT USB4105-GF-A   USB-C receptacle at the outer edge; mouth 1.0 mm past the board edge. SMD pins + 4 plated
                         through-hole shell tabs (pin-in-paste or hand-solder).
  U1  USBLC6-2SC6        USB ESD protection (SOT-23-6), right behind the socket.
  C1  1 uF 25 V 0603     VBUS bypass (CL10A105KA8NNNC or equal).
  J2  (not fitted)       8 plated solder holes, 2 x 4 at 3.0 mm, for the lead. Nothing is placed here.
  BOM: sniffi_tail_usb_BOM.csv (3 lines). Pick-and-place: sniffi_tail_usb_centroid.csv (3 parts).

ORDER
  5 bare boards, assemble 2 (with the 2 main boards). Same finish as the main board if it can share the order.

LEAD (not from PCBWay): 8 wires, about 26 AWG, 100-150 mm (a JST PH 8-pin lead with the plug cut off works).
  Soldered into J2 here and into the main board's J3 holes; hole n to hole n, same numbering on both boards:
  1 CC1   2 VBUS   3 D+   4 GND   5 D-   6 GND   7 CC2   8 VBUS   (VBUS and GND are doubled for the 3 A charge current)

CHECKS: ERC 0, DRC 0 errors / 0 warnings, 0 unconnected, schematic parity clean (KiCad 10.0.8).
CAD: SniffiRig\pcb\tail_usb (design.py -> gen_sch.py, build_tail.py place/dsn/pour + Freerouting, make_fab_tail.sh).
