"""Write mse.kicad_sym: schematic symbols KiCad does not ship (or ships only as multi-unit symbols).

Every pin number / name below was read from the maker's datasheet (see datasheets/ and the notes per symbol).
    python gen_symlib.py
"""
import pathlib

HERE = pathlib.Path(__file__).parent

# (number, name, electrical type, side)   side: L = left edge, R = right edge
SYMS = {
    # ADI LTC4368 Rev C, MS10 package, page 2 pin configuration
    "LTC4368": ("U", "LTC4368 UV/OV/reverse protection controller, MSOP-10", [
        ("1", "VIN", "power_in", "L"), ("2", "UV", "input", "L"), ("3", "OV", "input", "L"),
        ("4", "RETRY", "passive", "L"), ("5", "GND", "power_in", "L"),
        ("10", "GATE", "output", "R"), ("9", "SENSE", "input", "R"), ("8", "VOUT", "input", "R"),
        ("7", "~{FAULT}", "open_collector", "R"), ("6", "~{SHDN}", "input", "R")]),
    # TI DRV8874 SLVSF66A, PWP HTSSOP-16, page 3 pin functions; pin 17 = thermal pad (GND)
    "DRV8874": ("U", "DRV8874 H-bridge motor driver, HTSSOP-16 PowerPAD", [
        ("1", "EN/IN1", "input", "L"), ("2", "PH/IN2", "input", "L"), ("3", "~{SLEEP}", "input", "L"),
        ("4", "~{FAULT}", "open_collector", "L"), ("5", "VREF", "input", "L"), ("6", "IPROPI", "output", "L"),
        ("7", "IMODE", "input", "L"), ("16", "PMODE", "input", "L"),
        ("11", "VM", "power_in", "R"), ("12", "VCP", "passive", "R"), ("13", "CPH", "passive", "R"),
        ("14", "CPL", "passive", "R"), ("8", "OUT1", "output", "R"), ("10", "OUT2", "output", "R"),
        ("15", "GND", "power_in", "R"), ("9", "PGND", "power_in", "R"), ("17", "PAD", "passive", "R")]),
    # N-channel MOSFET, 8-lead power package: 1-3 source, 4 gate, 5-8 drain, 9 = drain tab.
    # CSD18510Q5B (TI SLPS632 p1 top view) and DMT6007LFG (Diodes DS37335 p1) share this pinout.
    "NMOS_SON8": ("Q", "N-channel MOSFET, 8-lead power package (1-3 S, 4 G, 5-8 + tab D)", [
        ("4", "G", "input", "L"), ("1", "S", "passive", "L"), ("2", "S", "passive", "L"), ("3", "S", "passive", "L"),
        ("5", "D", "passive", "R"), ("6", "D", "passive", "R"), ("7", "D", "passive", "R"), ("8", "D", "passive", "R"),
        ("9", "D_TAB", "passive", "R")]),
    # TI TPS709 SBVS186H table 5-1, DBV (SOT-23-5), base TPS709 column: 1 IN, 2 GND, 3 EN, 4 NC, 5 OUT
    "TPS709_DBV": ("U", "TPS709 150 mA 30 V 1 uA LDO, SOT-23-5 (TPS709 pinout, not TPS709A/B)", [
        ("1", "IN", "power_in", "L"), ("3", "EN", "input", "L"), ("2", "GND", "power_in", "L"),
        ("5", "OUT", "power_out", "R"), ("4", "NC", "no_connect", "R")]),
    # TI SN74LVC1G74 SCES794G p4, DCU (VSSOP-8): 1 CLK 2 D 3 /Q 4 GND 5 Q 6 /CLR 7 /PRE 8 VCC
    "74LVC1G74_DCU": ("U", "SN74LVC1G74 D flip-flop with preset and clear, VSSOP-8", [
        ("2", "D", "input", "L"), ("1", "CLK", "input", "L"), ("7", "~{PRE}", "input", "L"), ("6", "~{CLR}", "input", "L"),
        ("4", "GND", "power_in", "L"), ("8", "VCC", "power_in", "R"), ("5", "Q", "output", "R"), ("3", "~{Q}", "output", "R")]),
    # TI SN74LVC2G17 SCES381O table 4-1 (DBV/DCK): 1 1A, 2 GND, 3 2A, 4 2Y, 5 VCC, 6 1Y
    "74LVC2G17": ("U", "SN74LVC2G17 dual Schmitt-trigger buffer, SOT-23-6", [
        ("1", "1A", "input", "L"), ("3", "2A", "input", "L"), ("2", "GND", "power_in", "L"),
        ("6", "1Y", "output", "R"), ("4", "2Y", "output", "R"), ("5", "VCC", "power_in", "R")]),
    # TI SN74AHCT125 SCLS264R table 4-1 (PW): /OE1 1, 1A 2, 1Y 3, /OE2 4, 2A 5, 2Y 6, GND 7, 3Y 8, 3A 9, /OE3 10,
    # 4Y 11, 4A 12, /OE4 13, VCC 14
    "74AHCT125": ("U", "SN74AHCT125 quad buffer, 3-state, TTL inputs, TSSOP-14", [
        ("2", "1A", "input", "L"), ("1", "~{1OE}", "input", "L"), ("5", "2A", "input", "L"), ("4", "~{2OE}", "input", "L"),
        ("9", "3A", "input", "L"), ("10", "~{3OE}", "input", "L"), ("12", "4A", "input", "L"), ("13", "~{4OE}", "input", "L"),
        ("7", "GND", "power_in", "L"),
        ("3", "1Y", "tri_state", "R"), ("6", "2Y", "tri_state", "R"), ("8", "3Y", "tri_state", "R"), ("11", "4Y", "tri_state", "R"),
        ("14", "VCC", "power_in", "R")]),
    # TI SN74LVC14A SCAS285AC table 5-1 (PW): 1A 1, 1Y 2, 2A 3, 2Y 4, 3A 5, 3Y 6, GND 7, 4Y 8, 4A 9, 5Y 10, 5A 11,
    # 6Y 12, 6A 13, VCC 14
    "74LVC14": ("U", "SN74LVC14A hex Schmitt-trigger inverter, 5 V tolerant inputs, TSSOP-14", [
        ("1", "1A", "input", "L"), ("3", "2A", "input", "L"), ("5", "3A", "input", "L"), ("9", "4A", "input", "L"),
        ("11", "5A", "input", "L"), ("13", "6A", "input", "L"), ("7", "GND", "power_in", "L"),
        ("2", "1Y", "output", "R"), ("4", "2Y", "output", "R"), ("6", "3Y", "output", "R"), ("8", "4Y", "output", "R"),
        ("10", "5Y", "output", "R"), ("12", "6Y", "output", "R"), ("14", "VCC", "power_in", "R")]),
    # Nexperia 2N7002 Rev 7 table 2 (SOT23): 1 G, 2 S, 3 D
    "2N7002_SOT23": ("Q", "2N7002 N-MOSFET 60 V 300 mA, SOT-23 (1 G, 2 S, 3 D)", [
        ("1", "G", "input", "L"), ("3", "D", "passive", "R"), ("2", "S", "passive", "R")]),
    # Diodes BAT54 DS11005 p1 top view: pin 1 anode, pin 3 cathode, pin 2 not connected
    "BAT54_SOT23": ("D", "BAT54 Schottky diode, SOT-23 (1 A, 3 K, 2 NC)", [
        ("1", "A", "passive", "L"), ("2", "NC", "no_connect", "L"), ("3", "K", "passive", "R")]),
    # Raspberry Pi Pico datasheet fig. 2 pinout + sec. 2.1 test points (TP1 GND, TP2 USB DM, TP3 USB DP, TP4 GPIO23/SMPS PS,
    # TP5 GPIO25/LED, TP6 BOOTSEL) and debug pads D1 SWCLK, D2 GND, D3 SWDIO (KiCad RaspberryPi_Pico_SMD pad names)
    "Pico_SMD": ("U", "Raspberry Pi Pico (SC0915) as a reflow-soldered module, incl. underside test pads", [
        ("1", "GP0", "bidirectional", "L"), ("2", "GP1", "bidirectional", "L"), ("4", "GP2", "bidirectional", "L"),
        ("5", "GP3", "bidirectional", "L"), ("6", "GP4", "bidirectional", "L"), ("7", "GP5", "bidirectional", "L"),
        ("9", "GP6", "bidirectional", "L"), ("10", "GP7", "bidirectional", "L"), ("11", "GP8", "bidirectional", "L"),
        ("12", "GP9", "bidirectional", "L"), ("14", "GP10", "bidirectional", "L"), ("15", "GP11", "bidirectional", "L"),
        ("16", "GP12", "bidirectional", "L"), ("17", "GP13", "bidirectional", "L"), ("19", "GP14", "bidirectional", "L"),
        ("20", "GP15", "bidirectional", "L"), ("21", "GP16", "bidirectional", "L"), ("22", "GP17", "bidirectional", "L"),
        ("24", "GP18", "bidirectional", "L"), ("25", "GP19", "bidirectional", "L"), ("26", "GP20", "bidirectional", "L"),
        ("27", "GP21", "bidirectional", "L"), ("29", "GP22", "bidirectional", "L"), ("31", "GP26", "bidirectional", "L"),
        ("32", "GP27", "bidirectional", "L"), ("34", "GP28", "bidirectional", "L"),
        ("40", "VBUS", "power_in", "R"), ("39", "VSYS", "power_in", "R"), ("37", "3V3_EN", "input", "R"),
        ("36", "3V3_OUT", "power_out", "R"), ("35", "ADC_VREF", "passive", "R"), ("30", "RUN", "input", "R"),
        ("33", "AGND", "power_in", "R"),
        ("3", "GND", "power_in", "R"), ("8", "GND", "power_in", "R"), ("13", "GND", "power_in", "R"), ("18", "GND", "power_in", "R"),
        ("23", "GND", "power_in", "R"), ("28", "GND", "power_in", "R"), ("38", "GND", "power_in", "R"),
        ("TP1", "TP1_GND", "power_in", "R"), ("TP2", "TP2_USB_DM", "bidirectional", "R"), ("TP3", "TP3_USB_DP", "bidirectional", "R"),
        ("TP4", "TP4_GP23", "passive", "R"), ("TP5", "TP5_GP25", "passive", "R"), ("TP6", "TP6_BOOTSEL", "passive", "R"),
        ("D1", "SWCLK", "input", "R"), ("D2", "D2_GND", "power_in", "R"), ("D3", "SWDIO", "bidirectional", "R")]),
    # Pololu D36V50Fx (#4091): reg24d drill file + top-view label photo 0J10742 + product page "Connections".
    # Pads numbered by this project (see mse.pretty/Pololu_D36V50Fx.kicad_mod): odd = outer row, even = inner row.
    "Pololu_D36V50Fx": ("U", "Pololu D36V50Fx step-down regulator module (hand-soldered on header pins)", [
        ("7", "VIN", "power_in", "L"), ("8", "VIN", "power_in", "L"), ("9", "VRP", "passive", "L"), ("10", "VRP", "passive", "L"),
        ("11", "EN", "input", "L"),
        ("3", "GND", "power_in", "L"), ("4", "GND", "power_in", "L"), ("5", "GND", "power_in", "L"), ("6", "GND", "power_in", "L"),
        ("1", "VOUT", "power_out", "R"), ("2", "VOUT", "passive", "R"), ("12", "PG", "open_collector", "R")]),
    # Pololu S13V25Fx (#4984): reg29b drill file + labelled photo 0J12096 + product page. 1-5 small 0.1" row, 6-9 large row.
    "Pololu_S13V25Fx": ("U", "Pololu S13V25Fx step-up/step-down regulator module (hand-soldered on header pins)", [
        ("2", "VIN", "power_in", "L"), ("6", "VIN", "power_in", "L"), ("1", "EN", "input", "L"),
        ("3", "GND", "power_in", "L"), ("4", "GND", "power_in", "L"), ("7", "GND", "power_in", "L"), ("8", "GND", "power_in", "L"),
        ("5", "VOUT", "power_out", "R"), ("9", "VOUT", "passive", "R")]),
}


def pin_line(num, name, etype, x, y, ang):
    return (f'\t\t\t(pin {etype} line (at {x} {y} {ang}) (length 2.54) '
            f'(name "{name}" (effects (font (size 1.27 1.27)))) (number "{num}" (effects (font (size 1.27 1.27)))))')


def build():
    out = ["(kicad_symbol_lib", "\t(version 20241209)", '\t(generator "mse")', '\t(generator_version "9.0")']
    for name, (ref, desc, pins) in SYMS.items():
        left = [p for p in pins if p[3] == "L"]
        right = [p for p in pins if p[3] == "R"]
        rows = max(len(left), len(right))
        wl = max([len(p[1]) for p in left] + [2])
        wr = max([len(p[1]) for p in right] + [2])
        half = max(5.08, round((wl + wr) * 0.7 / 2.54 + 1) * 2.54 / 2 + 2.54)
        half = round(half / 2.54) * 2.54
        top = 2.54 * (rows // 2 + 1)
        bot = top - 2.54 * (rows + 1)
        out += [f'\t(symbol "{name}"', "\t\t(exclude_from_sim no)", "\t\t(in_bom yes)", "\t\t(on_board yes)",
                f'\t\t(property "Reference" "{ref}" (at {-half} {top + 1.27} 0) (effects (font (size 1.27 1.27)) (justify left)))',
                f'\t\t(property "Value" "{name}" (at {-half} {bot - 1.27} 0) (effects (font (size 1.27 1.27)) (justify left)))',
                '\t\t(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))',
                '\t\t(property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))',
                f'\t\t(property "Description" "{desc}" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))',
                f'\t\t(symbol "{name}_0_1"',
                f"\t\t\t(rectangle (start {-half} {top}) (end {half} {bot}) (stroke (width 0.254) (type default)) (fill (type background)))",
                "\t\t)", f'\t\t(symbol "{name}_1_1"']
        for i, (num, pname, etype, _) in enumerate(left):
            out.append(pin_line(num, pname, etype, round(-half - 2.54, 2), round(top - 2.54 * (i + 1), 2), 0))
        for i, (num, pname, etype, _) in enumerate(right):
            out.append(pin_line(num, pname, etype, round(half + 2.54, 2), round(top - 2.54 * (i + 1), 2), 180))
        out += ["\t\t)", "\t)"]
    out.append(")")
    (HERE / "mse.kicad_sym").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("wrote mse.kicad_sym:", ", ".join(SYMS))


if __name__ == "__main__":
    build()
