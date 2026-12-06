"""Sniffi TAIL USB board (2026-12-03) - the circuit as data (schematic + board + BOM are generated from this file).

Brett wanted the charging port centred in the back of the device. The main board cannot reach there (the fan sits between),
so this small 2-layer board carries the USB-C socket inside the tail, and an 8-wire lead (soldered at both ends) joins it to
the main board's tongue (J3 there = 8 solder holes, pin n = wire n; this board's J2 = the same 8 holes). The main board keeps the CC 5.1k resistors (R3/R4), the CC
and VBUS sense dividers and its own USBLC6 (U2); this board adds a second USBLC6 right at the socket.

Lead pin-out (both ends):  1 CC1   2 VBUS   3 D+   4 GND   5 D-   6 GND   7 CC2   8 VBUS
2 pins each for VBUS / GND: USB charging draws up to ~3 A and a JST PH contact is rated 2 A.
"""
PARTS = []
NC = None


def part(ref, sym, value, fp, pins, mpn="", mfr="", desc="", dnp=False, group="misc"):
    PARTS.append(dict(ref=ref, sym=sym, value=value, fp=fp, pins=dict(pins), mpn=mpn, mfr=mfr, desc=desc,
                      dnp=dnp, group=group))


g = "1 USB-C"
part("J1", "Connector:USB_C_Receptacle_USB2.0_16P", "USB-C", "Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal",
     {"A1": "GND", "A12": "GND", "B1": "GND", "B12": "GND", "A4": "VBUS", "A9": "VBUS", "B4": "VBUS", "B9": "VBUS",
      "A5": "CC1", "B5": "CC2", "A6": "USB_DP", "B6": "USB_DP", "A7": "USB_DM", "B7": "USB_DM", "A8": NC, "B8": NC,
      "SH": "GND"}, mpn="USB4105-GF-A", mfr="GCT", desc="USB-C receptacle, USB 2.0, 16 pin (same part as the old main-board J3)", group=g)
part("U1", "Power_Protection:USBLC6-2SC6", "USBLC6-2SC6", "Package_TO_SOT_SMD:SOT-23-6",
     {"1": "USB_DM", "6": "USB_DM", "3": "USB_DP", "4": "USB_DP", "2": "GND", "5": "VBUS"}, mpn="USBLC6-2SC6",
     mfr="STMicroelectronics", desc="USB ESD protection at the socket", group=g)
part("C1", "Device:C", "1u", "Capacitor_SMD:C_0603_1608Metric", {"1": "VBUS", "2": "GND"}, mpn="CL10A105KA8NNNC",
     desc="1 uF 25 V X5R 0603 (VBUS bypass at the socket)", group=g)
g = "2 lead"
# 2026-12-03: solder holes, not a PH socket - the 21 mm-wide 8-pin socket and its plug did not fit inside the narrowing tail lobe.
# The lead is soldered at both ends; to take the shell off, undo the tail board's 2 screws and leave it on its lead.
part("J2", "Connector_Generic:Conn_02x04_Odd_Even", "USB lead pads", "sniffi:USB_Lead_Pads_2x4_P3.0mm",
     {"1": "CC1", "2": "VBUS", "3": "USB_DP", "4": "GND", "5": "USB_DM", "6": "GND", "7": "CC2", "8": "VBUS"},
     desc="8 solder holes for the lead to the main board's J3 holes (pin n = wire n); no part fitted", dnp=True, group=g)
# one M3 hole at the inner end: screws (from the board's underside) into a heat-set insert in a boss under the handle root
part("H1", "Mechanical:MountingHole", "M3", "MountingHole:MountingHole_3.2mm_M3", {}, group="mechanical")


def nets():
    out = {}
    for p in PARTS:
        for pin, net in p["pins"].items():
            if net is not None:
                out.setdefault(net, []).append((p["ref"], pin))
    return out
