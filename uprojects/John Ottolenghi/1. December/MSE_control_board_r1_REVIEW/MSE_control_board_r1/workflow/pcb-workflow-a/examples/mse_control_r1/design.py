"""MSE4 robot control board, revision r1 - the circuit as data (single source for the schematic, the board and the BOM).

Battery  12.8 V LiFePO4 (10-14.6 V) on J1 (XT60PW-M) -> F1 20 A mini-blade -> VBAT_F.  The battery minus returns
         through the 1 mOhm low-side shunt R1 (INA226 U11) to GND, so dock charge current is counted too.
Switch   LTC4368-1 (U1) + back-to-back CSD18510Q5B (Q1, Q2) + 2 mOhm sense (R2): UV off 9.03 V / on 9.48 V,
         OV off 16.66 V, forward and reverse breaker 25 A, auto-retry 1.2 s, inrush ~0.5 A.  Its output is VSYS.
On/off   Always-on 3.3 V (U2 TPS709, ~20 uA) feeds a D flip-flop (U4).  Button press -> /PRE -> Q high -> LTC4368 /SHDN
         high -> robot on.  The Pico raises PWR_OFF (GP13) -> Q3 -> /CLR -> off.  Power-on reset holds /CLR low at
         battery connect, so the robot starts OFF.  JP1 = FORCE-ON service jumper.  Both latch inputs go through a
         Schmitt buffer (U3).  The latch does not depend on the Pico, so it stays on through Pico reset / flashing.
Dock     J2 -> F2 8 A -> LM74700 (U5) ideal diode with DMT6007LFG (Q4) -> VBAT_F.  Works with the robot off.
         DOCK_SNS (GP28 ADC) = dock voltage x 20k/120k.
Rails    Pololu D36V50F5 (U6) 5 V, Pololu S13V25F12 (U7) 12 V for the LiDAR, both hand-soldered on header pins.
         Jetson straight from VSYS (F5 5 A slow).  USB hub from 5 V (F3 5 A slow).  SEN66 from its own AP2112K (U8).
Motors   4 x DRV8874 (U12-U15), PWM (IN/IN) mode, 2.0 A chopping limit (3.65 k, VREF 3.3 V), fixed off-time, auto
         retry, shared nSLEEP (GP9) and wired-OR nFAULT (GP11).  VM = VSYS: firmware caps duty so motors see <= 12 V.
Encoders 5 V from F6 (0.5 A PTC); A/B through 1 k + 1 nF into 74LVC14A Schmitt inverters (U16, U17) -> Pico.
         NOTE: the inverters flip both A and B; quadrature direction is unchanged.
Outputs  Glow rings, IR board, fan, button ring LED: low-side DMT6007LFG switches driven at 5 V by a 74AHCT125 (U18);
         3 A PTC per output (0.5 A for the ring LED).  Fan supply = VSYS or 5 V by JP2.  PWM <= 2 kHz in firmware.
Logic    Raspberry Pi Pico (U9) as SMT module; its USB comes out on J7 (USB-C to the Jetson) via TP2/TP3.
         TCA9534 (U10, 0x20) for slow signals; INA226 (U11, 0x40); SEN66 0x6B on J6.
Pico pins GP0-7 motor IN1/IN2 x4, GP8 glow, GP9 nSLEEP, GP10 fan, GP11 nFAULT, GP12 IR, GP13 PWR_OFF, GP14/15 enc1,
         GP16/17 enc2, GP18/19 enc3, GP20/21 I2C0, GP22 button, GP26/27 enc4, GP28 dock ADC.
TCA9534  P0 LTC4368 /FAULT, P1 5 V power-good, P2 ring LED (output), P3 INA226 /ALERT, P4 Jetson USB VBUS present,
         P5-P7 unused.
Encoder  plug order 1 GND, 2 A, 3 B, 4 VCC (black, yellow, green, blue) confirmed from Brett's photos 3 Dec 2026.
"""

PARTS = []
NC = None


def part(ref, sym, value, fp, pins, mpn="", mfr="", desc="", dnp=False, group="misc"):
    PARTS.append(dict(ref=ref, sym=sym, value=value, fp=fp, pins=dict(pins), mpn=mpn, mfr=mfr, desc=desc,
                      dnp=dnp, group=group))


FP_R = {"0603": "Resistor_SMD:R_0603_1608Metric", "1206": "Resistor_SMD:R_1206_3216Metric"}
FP_C = {"0603": "Capacitor_SMD:C_0603_1608Metric", "0805": "Capacitor_SMD:C_0805_2012Metric",
        "1206": "Capacitor_SMD:C_1206_3216Metric", "1210": "Capacitor_SMD:C_1210_3225Metric"}

RMPN = {"0": "RC0603JR-070RL", "10": "RC0603FR-0710RL", "22": "RC0603FR-0722RL", "100": "RC0603FR-07100RL",
        "1k": "RC0603FR-071KL", "3.65k": "RC0603FR-073K65L", "5.1k": "RC0603FR-075K1L", "10k": "RC0603FR-0710KL",
        "20k": "RC0603FR-0720KL", "22k": "RC0603FR-0722KL", "68k": "RC0603FR-0768KL", "100k": "RC0603FR-07100KL",
        "137k": "RC0603FR-07137KL", "162k": "RC0603FR-07162KL", "1M": "RC0603FR-071ML", "5.1M": "RC0603FR-075M1L"}


def R(ref, value, a, b, group, desc="", dnp=False):
    part(ref, "Device:R", value, FP_R["0603"], {"1": a, "2": b}, mpn=RMPN[value], mfr="Yageo",
         desc=desc or (f"resistor {value} 1% 0603" if value != "0" else "0 ohm link 0603 (cut / remove to isolate)"),
         dnp=dnp, group=group)


CAPS = {  # value -> (size, mpn, mfr, desc)
    "100n": ("0603", "CL10B104KB8NNNC", "Samsung", "100 nF 50 V X7R 0603"),
    "1n": ("0603", "CL10B102KB8NNNC", "Samsung", "1 nF 50 V X7R 0603"),
    "22n": ("0603", "CL10B223KB8NNNC", "Samsung", "22 nF 50 V X7R 0603"),
    "47n": ("0603", "CL10B473KB8NNNC", "Samsung", "47 nF 50 V X7R 0603"),
    "220n": ("0603", "CL10B224KO8NNNC", "Samsung", "220 nF 16 V X7R 0603"),
    "1u": ("0603", "CL10A105KA8NNNC", "Samsung", "1 uF 25 V X5R 0603"),
    "2.2u": ("0805", "CL21B225KBFNNNE", "Samsung", "2.2 uF 50 V X7R 0805"),
    "4.7u": ("0805", "CL21B475KAFNNNE", "Samsung", "4.7 uF 25 V X7R 0805"),
    "10u6": ("0805", "CL21A106KAYNNNE", "Samsung", "10 uF 25 V X5R 0805 (5 V / 3.3 V rails only)"),
    "10u": ("1210", "GRM32ER71H106KA12L", "Murata", "10 uF 50 V X7R 1210"),
}


def C(ref, value, a, b, group):
    size, mpn, mfr, desc = CAPS[value]
    part(ref, "Device:C", value.replace("u6", "u"), FP_C[size], {"1": a, "2": b}, mpn=mpn, mfr=mfr, desc=desc, group=group)


def CP(ref, value, plus, group):
    if value == "470u":
        part(ref, "Device:C_Polarized", "470u 35V", "Capacitor_SMD:CP_Elec_10x10.5", {"1": plus, "2": "GND"},
             mpn="EEE-FK1V471P", mfr="Panasonic", desc="470 uF 35 V aluminium electrolytic, 10 x 10.2 mm SMD", group=group)
    else:
        part(ref, "Device:C_Polarized", "100u 35V", "Capacitor_SMD:CP_Elec_6.3x7.7", {"1": plus, "2": "GND"},
             mpn="EEE-FK1V101P", mfr="Panasonic", desc="100 uF 35 V aluminium electrolytic, 6.3 x 7.7 mm SMD", group=group)


def TP(ref, net, group):
    part(ref, "Connector:TestPoint", net, "TestPoint:TestPoint_Pad_D1.5mm", {"1": net}, desc="test pad 1.5 mm", group=group)


def LEVER(ref, value, pins, group, desc):
    n = len(pins)
    part(ref, f"Connector_Generic:Conn_01x0{n}", value,
         f"TerminalBlock_WAGO:TerminalBlock_WAGO_2601-110{n}_1x0{n}_P3.50mm_Horizontal",
         {str(i + 1): p for i, p in enumerate(pins)}, mpn=f"2601-110{n}", mfr="WAGO",
         desc=f"lever terminal, {n}-pole, 3.5 mm, wire parallel to board, 0.14-1.5 mm2 (26-14 AWG). {desc}", group=group)


SMBJ20CA = dict(mpn="SMBJ20CA-TR", mfr="STMicroelectronics", desc="TVS 600 W, 20 V stand-off, bidirectional, SMB")
DMT6007 = dict(mpn="DMT6007LFG-7", mfr="Diodes Inc", desc="N-MOSFET 60 V 8.5 mOhm @ 4.5 V, PowerDI3333-8")

# ====================================================================== 1 battery input
g = "1 battery input"
part("J1", "Connector_Generic:Conn_01x02", "BATTERY XT60", "Connector_AMASS:AMASS_XT60PW-M_1x02_P7.20mm_Horizontal",
     {"1": "BATT_N", "2": "VBAT_RAW"}, mpn="XT60PW-M", mfr="AMASS",
     desc="battery plug, male, right-angle PCB. PIN POLARITY TO BE CONFIRMED against the AMASS drawing (footprint step)", group=g)
part("F1", "Device:Fuse", "20A mini blade", "Fuse:Fuseholder_Blade_Mini_Keystone_3568", {"1": "VBAT_RAW", "2": "VBAT_F"},
     mpn="3568", mfr="Keystone", desc="mini (ATM) blade fuse holder, PCB. Fuse itself (20 A mini blade, e.g. Littelfuse 0297020.WXNV) is a loose part", group=g)
part("D1", "Device:D_TVS", "SMBJ20CA", "Diode_SMD:D_SMB", {"1": "VBAT_F", "2": "GND"}, group=g, **SMBJ20CA)
C("C1", "10u", "VBAT_F", "GND", g)
C("C2", "100n", "VBAT_F", "GND", g)
# low-side shunt, 1 mOhm 4-terminal. KiCad R_Shunt: pins/pads 1 and 4 = current, 2 = sense at the pad-1 end, 3 = sense at the pad-4 end
part("R1", "Device:R_Shunt", "1m", "Resistor_SMD:R_Shunt_Vishay_WSK2512_6332Metric_T2.21mm",
     {"1": "GND", "2": "SH_KP", "3": "SH_KN", "4": "BATT_N"}, mpn="WSK25121L000FEA", mfr="Vishay Dale",
     desc="1 mOhm 1 % 1 W 4-terminal shunt (battery current, low side). pads 1/4 current, 2/3 Kelvin sense (checked against the footprint)", group=g)
TP("TP1", "VBAT_F", g)
TP("TP2", "GND", g)

# ====================================================================== 2 main switch
g = "2 main switch LTC4368"
part("U1", "mse:LTC4368", "LTC4368IMS-1", "Package_SO:MSOP-10_3x3mm_P0.5mm",
     {"1": "VBAT_F", "2": "LTC_UV", "3": "LTC_OV", "4": "LTC_RETRY", "5": "GND", "6": "LTC_SHDN", "7": "LTC_FAULT_N",
      "8": "LTC_KV", "9": "LTC_KS", "10": "SW_GATE"}, mpn="LTC4368IMS-1#PBF", mfr="Analog Devices",
     desc="UV/OV/reverse protection controller, bidirectional breaker (-1 = -50 mV reverse threshold)", group=g)
part("Q1", "mse:NMOS_SON8", "CSD18510Q5B", "mse:TI_SON-8_5x6mm_CSD18510Q5B",
     {"4": "SW_GATE", "1": "SW_SRC", "2": "SW_SRC", "3": "SW_SRC", "5": "VBAT_F", "6": "VBAT_F", "7": "VBAT_F", "8": "VBAT_F",
      "9": "VBAT_F"}, mpn="CSD18510Q5B", mfr="Texas Instruments", desc="N-MOSFET 40 V 0.79 mOhm, SON 5x6 (input side M1)", group=g)
part("Q2", "mse:NMOS_SON8", "CSD18510Q5B", "mse:TI_SON-8_5x6mm_CSD18510Q5B",
     {"4": "SW_GATE", "1": "SW_SRC", "2": "SW_SRC", "3": "SW_SRC", "5": "SW_SNS", "6": "SW_SNS", "7": "SW_SNS", "8": "SW_SNS",
      "9": "SW_SNS"}, mpn="CSD18510Q5B", mfr="Texas Instruments", desc="N-MOSFET 40 V 0.79 mOhm, SON 5x6 (output side M2)", group=g)
part("R2", "Device:R_Shunt", "2m", "Resistor_SMD:R_Shunt_Vishay_WSK2512_6332Metric_T2.21mm",
     {"1": "SW_SNS", "2": "LTC_KS", "3": "LTC_KV", "4": "VSYS"}, mpn="WSK25122L000FEA", mfr="Vishay Dale",
     desc="2 mOhm 1 % 1 W 4-terminal sense resistor: 50 mV / 2 mOhm = 25 A breaker", group=g)
R("R3", "5.1M", "VBAT_F", "LTC_UV", g)
R("R4", "137k", "LTC_UV", "LTC_OV", g)
R("R5", "162k", "LTC_OV", "GND", g)
C("C3", "220n", "LTC_RETRY", "GND", g)                 # 31 cycles x 5.5 ms/nF x 0.22 uF = 1.2 s cool-down
R("R6", "22k", "SW_GATE", "SW_GRC", g)                  # RGATE (datasheet: 22 k for most applications)
C("C4", "47n", "SW_GRC", "GND", g)                      # CGATE: ~700 uF (4 x 100 uF + ceramics + module/Jetson inputs) x 35 uA / 47 nF = 0.5 A inrush
R("R7", "100k", "+3V3", "LTC_FAULT_N", g)
part("D2", "Device:D", "SMBJ18A", "Diode_SMD:D_SMB", {"1": "VSYS", "2": "GND"}, mpn="SMBJ18A-TR", mfr="STMicroelectronics",
     desc="TVS 600 W, 18 V stand-off, unidirectional, SMB (cathode = VSYS)", group=g)
C("C7", "10u", "VSYS", "GND", g)
C("C8", "10u", "VSYS", "GND", g)
C("C9", "100n", "VSYS", "GND", g)
TP("TP3", "VSYS", g)
TP("TP4", "LTC_SHDN", g)
# Kelvin: LTC4368 SENSE (pin 9) and VOUT (pin 8) connect only to R2's two sense terminals (datasheet layout rule)

# ====================================================================== 3 always-on supply + soft power latch
g = "3 soft on-off"
R("R8", "1k", "VBAT_F", "AO_R", g, desc="resistor 1k 1% 0603 (always-on supply: limits surge into U2)")
part("D3", "mse:BAT54_SOT23", "BAT54", "Package_TO_SOT_SMD:SOT-23", {"1": "AO_R", "2": NC, "3": "AO_VIN"},
     mpn="BAT54-7-F", mfr="Diodes Inc", desc="Schottky 30 V 200 mA, SOT-23 (reverse-battery block for the always-on supply)", group=g)
C("C10", "2.2u", "AO_VIN", "GND", g)
part("U2", "mse:TPS709_DBV", "TPS70933", "Package_TO_SOT_SMD:SOT-23-5",
     {"1": "AO_VIN", "2": "GND", "3": NC, "4": NC, "5": "+3V3_AO"}, mpn="TPS70933DBVR", mfr="Texas Instruments",
     desc="3.3 V 150 mA LDO, 30 V in, 1 uA Iq. EN left open = enabled (datasheet table 5-1; EN max 6.5 V)", group=g)
C("C11", "4.7u", "+3V3_AO", "GND", g)                  # TPS709 needs >= 2.0 uF EFFECTIVE output capacitance (datasheet 8.1.1)
part("U3", "mse:74LVC2G17", "74LVC2G17", "Package_TO_SOT_SMD:SOT-23-6",
     {"1": "BTN_RC", "2": "GND", "3": "CLR_RC", "4": "CLR_N", "5": "+3V3_AO", "6": "PRE_N"}, mpn="SN74LVC2G17DBVR",
     mfr="Texas Instruments", desc="dual Schmitt-trigger buffer (clean edges into the flip-flop)", group=g)
C("C12", "100n", "+3V3_AO", "GND", g)
part("U4", "mse:74LVC1G74_DCU", "74LVC1G74", "Package_SO:VSSOP-8_2.3x2mm_P0.5mm",
     {"1": "GND", "2": "GND", "3": NC, "4": "GND", "5": "PWR_Q", "6": "CLR_N", "7": "PRE_N", "8": "+3V3_AO"},
     mpn="SN74LVC1G74DCUR", mfr="Texas Instruments", desc="D flip-flop = power latch (only /PRE and /CLR used)", group=g)
C("C13", "100n", "+3V3_AO", "GND", g)
R("R9", "10k", "PWR_Q", "LTC_SHDN", g)
R("R10", "1M", "LTC_SHDN", "GND", g, desc="resistor 1M 1% 0603 (holds the switch off if the latch is missing)")
part("JP1", "Connector_Generic:Conn_01x02", "FORCE-ON", "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",
     {"1": "+3V3_AO", "2": "LTC_SHDN"}, mpn="61300211121", mfr="Wurth",
     desc="FORCE-ON service jumper: shunt fitted = switch on regardless of the latch (shunt is a loose part, NOT fitted)", group=g)
# button: C = GND, NO pulls BTN_NO low.  10 k / 1 uF debounce (C14 to +3V3_AO); BTN_SENSE lets the Pico see presses while on.
R("R11", "100k", "+3V3_AO", "BTN_NO", g)
R("R12", "10k", "BTN_NO", "BTN_RC", g)
C("C14", "1u", "BTN_RC", "+3V3_AO", g)                 # to the RAIL, not GND: at battery connect BTN_RC rises with the rail, so
#   /PRE is never asserted during power-up and the power-on clear (R14/C15, cap to GND) always wins -> starts OFF.
#   (With C14 to GND both /PRE and /CLR start low with almost equal time constants -> the latch could come up ON.)
part("D4", "mse:BAT54_SOT23", "BAT54", "Package_TO_SOT_SMD:SOT-23", {"1": "BTN_SENSE", "2": NC, "3": "BTN_NO"},
     mpn="BAT54-7-F", mfr="Diodes Inc", desc="Schottky: button press pulls BTN_SENSE (GP22) low; blocks back-powering the Pico", group=g)
R("R13", "100k", "+3V3", "BTN_SENSE", g)
# off path + power-on reset: /CLR held low ~0.1 s when the battery is connected -> starts OFF
R("R14", "100k", "+3V3_AO", "CLR_RC", g)
C("C15", "1u", "CLR_RC", "GND", g)
part("Q3", "mse:2N7002_SOT23", "2N7002", "Package_TO_SOT_SMD:SOT-23", {"1": "PWR_OFF", "2": "GND", "3": "CLR_DIS"},
     mpn="2N7002,215", mfr="Nexperia", desc="N-MOSFET 60 V SOT-23 (Pico PWR_OFF -> latch clear)", group=g)
R("R15", "100", "CLR_DIS", "CLR_RC", g)
R("R16", "100k", "PWR_OFF", "GND", g, desc="resistor 100k 1% 0603 (keeps PWR_OFF low while the Pico resets / flashes)")
LEVER("J3", "BUTTON", ["GND", "BTN_NO", NC, "RING_P", "RING_N"], g,
      "Power button: 1 C (green), 2 NO (blue), 3 NC (yellow, unused), 4 LED+ (red), 5 LED- (black)")
TP("TP5", "+3V3_AO", g)

# ====================================================================== 4 dock charge input
g = "4 dock input"
LEVER("J2", "DOCK", ["DOCK_RAW", "GND"], g, "Dock contact pads: 1 = + , 2 = -  (16 AWG)")
part("F2", "Device:Fuse", "8A", "Fuse:Fuseholder_Littelfuse_Nano2_154x", {"1": "DOCK_RAW", "2": "DOCK_F"},
     mpn="0154008.DR", mfr="Littelfuse", desc="8 A fast Nano2 fuse in OMNI-BLOK holder (replaceable, spare fuse 0451008.MRL)", group=g)
part("D5", "Device:D_TVS", "SMBJ20CA", "Diode_SMD:D_SMB", {"1": "DOCK_F", "2": "GND"}, group=g, **SMBJ20CA)
C("C16", "100n", "DOCK_F", "GND", g)                    # ANODE capacitance >= 22 nF (datasheet 10.1.1.2.3)
part("U5", "Power_Management:LM74700", "LM74700-Q1", "Package_TO_SOT_SMD:SOT-23-6",
     {"1": "DOCK_VCAP", "2": "GND", "3": "DOCK_F", "4": "VBAT_F", "5": "DOCK_GATE", "6": "DOCK_F"},
     mpn="LM74700QDBVRQ1", mfr="Texas Instruments", desc="ideal diode controller, EN tied to ANODE (always on when docked)", group=g)
C("C17", "100n", "DOCK_VCAP", "DOCK_F", g)              # VCAP >= 10 x Ciss (2.09 nF) and >= 0.1 uF
part("Q4", "mse:NMOS_SON8", "DMT6007LFG", "mse:Diodes_PowerDI3333-8_DMT6007LFG",
     {"4": "DOCK_GATE", "1": "DOCK_F", "2": "DOCK_F", "3": "DOCK_F", "5": "VBAT_F", "6": "VBAT_F", "7": "VBAT_F", "8": "VBAT_F",
      "9": "VBAT_F"}, group=g, **DMT6007)
C("C18", "100n", "VBAT_F", "GND", g)                    # CATHODE capacitance >= 0.1 uF, at Q4
R("R17", "100k", "DOCK_F", "DOCK_SNS", g)
R("R18", "20k", "DOCK_SNS", "GND", g)
C("C19", "100n", "DOCK_SNS", "GND", g)
TP("TP7", "DOCK_F", g)

# ====================================================================== 5 power rails and outputs
g = "5 rails"
part("U6", "mse:Pololu_D36V50Fx", "D36V50F5", "mse:Pololu_D36V50Fx",
     {"7": "VSYS", "8": "VSYS", "9": NC, "10": NC, "11": NC, "3": "GND", "4": "GND", "5": "GND", "6": "GND",
      "1": "+5V", "2": "+5V", "12": "PG_5V"}, mpn="D36V50F5 (#4091)", mfr="Pololu",
     desc="5 V 5.5 A step-down module. NOT FITTED by PCBWay: Brett's team solders it on its header pins (solder all 12)", dnp=True, group=g)
R("R19", "10k", "+3V3", "PG_5V", g)
C("C21", "10u6", "+5V", "GND", g)
C("C22", "100n", "+5V", "GND", g)
part("U7", "mse:Pololu_S13V25Fx", "S13V25F12", "mse:Pololu_S13V25Fx",
     {"1": NC, "2": "VSYS", "6": "VSYS", "3": "GND", "4": "GND", "7": "GND", "8": "GND", "5": "+12V", "9": "+12V"},
     mpn="S13V25F12 (#4984)", mfr="Pololu",
     desc="12 V 2.5 A step-up/down module (LiDAR only). NOT FITTED by PCBWay: hand-soldered on its 5-pin header", dnp=True, group=g)
C("C24", "10u", "+12V", "GND", g)
# Jetson: straight from VSYS (dev kit accepts 9-20 V)
part("F5", "Device:Fuse", "5A slow", "Fuse:Fuseholder_Littelfuse_Nano2_154x", {"1": "VSYS", "2": "JETSON_P"},
     mpn="0154005.DRT", mfr="Littelfuse", desc="5 A time-lag Nano2 fuse in OMNI-BLOK holder (spare 0452005.MRL)", group=g)
LEVER("J4", "JETSON", ["JETSON_P", "GND"], g, "Jetson power: 1 = + (barrel centre), 2 = -")
# USB hub 5 V
part("F3", "Device:Fuse", "5A slow", "Fuse:Fuseholder_Littelfuse_Nano2_154x", {"1": "+5V", "2": "USBHUB_P"},
     mpn="0154005.DRT", mfr="Littelfuse", desc="5 A time-lag Nano2 fuse in OMNI-BLOK holder (spare 0452005.MRL)", group=g)
LEVER("J5", "USB HUB 5V", ["USBHUB_P", "GND"], g, "USB hub power: 1 = +5 V, 2 = -")
# LiDAR 12 V
part("F4", "Device:Polyfuse", "2A PTC", "mse:Bourns_MF-LSMF_2920", {"1": "+12V", "2": "LIDAR_P"},
     mpn="MF-LSMF200/24X-2", mfr="Bourns", desc="PTC 2.0 A hold / 4.0 A trip, 24 V, 2920", group=g)
LEVER("J8", "LIDAR 12V", ["LIDAR_P", "GND"], g, "LiDAR power: 1 = +12 V, 2 = -")
TP("TP8", "+5V", g)
TP("TP9", "+12V", g)
TP("TP10", "GND", g)

# ====================================================================== 6 Raspberry Pi Pico
g = "6 Pico"
part("U9", "mse:Pico_SMD", "Pico", "Module:RaspberryPi_Pico_SMD",
     {"1": "M1_IN1", "2": "M1_IN2", "4": "M2_IN1", "5": "M2_IN2", "6": "M3_IN1", "7": "M3_IN2", "9": "M4_IN1",
      "10": "M4_IN2", "11": "GLOW_PWM", "12": "MOT_NSLEEP", "14": "FAN_PWM", "15": "MOT_NFAULT", "16": "IR_PWM",
      "17": "PWR_OFF", "19": "ENC1_A", "20": "ENC1_B", "21": "ENC2_A", "22": "ENC2_B", "24": "ENC3_A", "25": "ENC3_B",
      "26": "SDA", "27": "SCL", "29": "BTN_SENSE", "31": "ENC4_A", "32": "ENC4_B", "34": "DOCK_SNS",
      "40": "PICO_VBUS", "39": "VSYS_PICO", "37": NC, "36": "PICO_3V3", "35": NC, "30": "PICO_RUN", "33": "GND",
      "3": "GND", "8": "GND", "13": "GND", "18": "GND", "23": "GND", "28": "GND", "38": "GND",
      "TP1": "GND", "TP2": "USB_DM", "TP3": "USB_DP", "TP4": NC, "TP5": NC, "TP6": "PICO_BOOTSEL",
      "D1": "SWCLK", "D2": "GND", "D3": "SWDIO"}, mpn="SC0915", mfr="Raspberry Pi",
     desc="Raspberry Pi Pico (RP2040), reflow-soldered as a castellated module; micro-USB stays usable at the board edge", group=g)
part("D6", "Device:D_Schottky", "B340A", "Diode_SMD:D_SMA", {"1": "VSYS_PICO", "2": "+5V"}, mpn="B340A-13-F", mfr="Diodes Inc",
     desc="Schottky 40 V 3 A, SMA: 5 V -> Pico VSYS (OR-ed with the Pico's own USB diode, datasheet fig. 16)", group=g)
C("C25", "10u6", "VSYS_PICO", "GND", g)
R("R20", "0", "PICO_3V3", "+3V3", g)                    # 0-ohm link: isolates the Pico's 3.3 V from the board logic
C("C26", "10u6", "+3V3", "GND", g)
C("C27", "100n", "+3V3", "GND", g)
R("R21", "10k", "+3V3", "SDA", g)
R("R22", "10k", "+3V3", "SCL", g)
TP("TP11", "+3V3", g)
TP("TP12", "VSYS_PICO", g)
TP("TP13", "PICO_RUN", g)
TP("TP14", "PICO_BOOTSEL", g)
TP("TP15", "SWCLK", g)
TP("TP16", "SWDIO", g)

# ====================================================================== 7 USB-C to the Jetson
g = "7 USB-C"
part("J7", "Connector:USB_C_Receptacle_USB2.0_16P", "USB-C JETSON",
     "Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal",
     {"A1": "GND", "A12": "GND", "B1": "GND", "B12": "GND", "A4": "USBC_VBUS", "A9": "USBC_VBUS", "B4": "USBC_VBUS",
      "B9": "USBC_VBUS", "A5": "CC1", "B5": "CC2", "A6": "USB_DP", "B6": "USB_DP", "A7": "USB_DM", "B7": "USB_DM",
      "A8": NC, "B8": NC, "SH": "GND"}, mpn="USB4105-GF-A", mfr="GCT", desc="USB-C receptacle, USB 2.0 device", group=g)
R("R23", "5.1k", "CC1", "GND", g)
R("R24", "5.1k", "CC2", "GND", g)
part("U19", "Power_Protection:USBLC6-2SC6", "USBLC6-2SC6", "Package_TO_SOT_SMD:SOT-23-6",
     {"1": "USB_DM", "6": "USB_DM", "3": "USB_DP", "4": "USB_DP", "2": "GND", "5": "USBC_VBUS"}, mpn="USBLC6-2SC6",
     mfr="STMicroelectronics", desc="USB ESD protection", group=g)
R("R25", "0", "USBC_VBUS", "PICO_VBUS", g, dnp=True)   # developer option: lets a laptop on J7 power the Pico
R("R26", "68k", "USBC_VBUS", "USBV_SNS", g)
R("R27", "100k", "USBV_SNS", "GND", g)

# ====================================================================== 8 expander + battery monitor
g = "8 expander and battery monitor"
part("U10", "Interface_Expansion:TCA9534", "TCA9534", "Package_SO:TSSOP-16_4.4x5mm_P0.65mm",
     {"1": "GND", "2": "GND", "3": "GND", "4": "LTC_FAULT_N", "5": "PG_5V", "6": "RING_CTL", "7": "INA_ALERT_N",
      "8": "GND", "9": "USBV_SNS", "10": NC, "11": NC, "12": NC, "13": NC, "14": "SCL", "15": "SDA",
      "16": "+3V3"}, mpn="TCA9534PWR", mfr="Texas Instruments", desc="8-bit I2C I/O expander, address 0x20", group=g)
C("C28", "100n", "+3V3", "GND", g)
part("U11", "Sensor_Energy:INA226", "INA226", "Package_SO:MSOP-10_3x3mm_P0.5mm",
     {"1": "GND", "2": "GND", "3": "INA_ALERT_N", "4": "SDA", "5": "SCL", "6": "+3V3", "7": "GND", "8": "VSYS",
      "9": "INA_INN", "10": "INA_INP"}, mpn="INA226AIDGSR", mfr="Texas Instruments",
     desc="current / voltage / power monitor, address 0x40 (A0 = A1 = GND). Low-side: IN+ = GND side of R1", group=g)
R("R28", "10", "SH_KP", "INA_INP", g)
R("R29", "10", "SH_KN", "INA_INN", g)
C("C29", "100n", "INA_INP", "INA_INN", g)
C("C30", "100n", "+3V3", "GND", g)
R("R30", "10k", "+3V3", "INA_ALERT_N", g)

# ====================================================================== 9 air sensor
g = "9 air sensor"
R("R31", "0", "+5V", "SEN_5V", g)
part("U8", "Regulator_Linear:AP2112K-3.3", "AP2112K-3.3", "Package_TO_SOT_SMD:SOT-23-5",
     {"1": "SEN_5V", "2": "GND", "3": "SEN_5V", "4": NC, "5": "+3V3_SEN"}, mpn="AP2112K-3.3TRG1", mfr="Diodes Inc",
     desc="3.3 V 600 mA LDO for the SEN66", group=g)
C("C31", "1u", "SEN_5V", "GND", g)
C("C32", "10u6", "+3V3_SEN", "GND", g)
part("J6", "Connector_Generic_MountingPin:Conn_01x06_MountingPin", "SEN66", "Connector_JST:JST_GH_SM06B-GHS-TB_1x06-1MP_P1.25mm_Horizontal",
     {"1": "+3V3_SEN", "2": "GND", "3": "SDA", "4": "SCL", "5": "GND", "6": "+3V3_SEN", "MP": "GND"},
     mpn="SM06B-GHS-TB(LF)(SN)", mfr="JST",
     desc="SEN66 plug: 1 VDD, 2 GND, 3 SDA, 4 SCL, 5 GND, 6 VDD (SEN6x datasheet table 17: 1=6 and 2=5 inside the sensor)", group=g)
TP("TP17", "+3V3_SEN", g)

# ====================================================================== 10 motors
g = "10 motors"
for i, (u, jm, je) in enumerate([("U12", "J10", "J14"), ("U13", "J11", "J15"), ("U14", "J12", "J16"), ("U15", "J13", "J17")], start=1):
    m = f"M{i}"
    part(u, "mse:DRV8874", "DRV8874", "mse:TI_PWP0016J_HTSSOP-16_ThermalVias",
         {"1": f"{m}_IN1", "2": f"{m}_IN2", "3": "MOT_NSLEEP", "4": "MOT_NFAULT", "5": "+3V3", "6": f"{m}_IPROPI",
          "7": "GND", "16": "+3V3", "11": "VSYS", "12": f"{m}_VCP", "13": f"{m}_CPH", "14": f"{m}_CPL",
          "8": f"{m}_OUT1", "10": f"{m}_OUT2", "15": "GND", "9": "GND", "17": "GND"}, mpn="DRV8874PWPR",
         mfr="Texas Instruments", desc=f"motor {i} H-bridge: PMODE high = PWM mode, IMODE GND = fixed off-time + auto retry", group=g)
    n0 = 30 + 6 * i
    R(f"R{n0 + 2}", "3.65k", f"{m}_IPROPI", "GND", g, desc="resistor 3.65k 1% 0603 (ITRIP = 3.3 V / (3.65 k x 450 uA/A) = 2.0 A)")
    C(f"C{n0}", "22n", f"{m}_CPH", f"{m}_CPL", g)
    C(f"C{n0 + 1}", "100n", f"{m}_VCP", "VSYS", g)
    C(f"C{n0 + 2}", "100n", "VSYS", "GND", g)
    C(f"C{n0 + 3}", "10u", "VSYS", "GND", g)
    CP(f"C{n0 + 4}", "100u", "VSYS", g)
    LEVER(jm, f"MOTOR {i}", [f"{m}_OUT1", f"{m}_OUT2"], g, "Motor: 1 = M+ (red), 2 = M- (white)")
    part(je, "Connector_Generic:Conn_01x04", f"ENCODER {i}", "Connector_Molex:Molex_PicoBlade_53047-0410_1x04_P1.25mm_Vertical",
         {"1": "GND", "2": f"E{i}A_5V", "3": f"E{i}B_5V", "4": "ENC_5V"}, mpn="53047-0410", mfr="Molex",
         desc="encoder plug, PicoBlade 1.25 mm vertical: 1 GND (black), 2 A (yellow), 3 B (green), 4 VCC (blue) - order confirmed from Brett's photos 3 Dec; plug orientation checked with a meter at first power-up", group=g)
R("R33", "10k", "+3V3", "MOT_NFAULT", g)
C("C35", "100n", "+3V3", "GND", g)

# ====================================================================== 11 encoder inputs
g = "11 encoder inputs"
part("F6", "Device:Polyfuse", "0.5A PTC", "mse:Bourns_MF-LSMF_2920", {"1": "+5V", "2": "ENC_5V"},
     mpn="MF-LSMF050X-2", mfr="Bourns", desc="PTC 0.5 A hold / 1.0 A trip, 60 V, 2920 (encoder supply)", group=g)
C("C60", "10u6", "ENC_5V", "GND", g)
enc_in = []
rn, cn = 60, 61
for i in range(1, 5):
    for ch in "AB":
        src, flt = f"E{i}{ch}_5V", f"E{i}{ch}_F"
        R(f"R{rn}", "10k", "ENC_5V", src, g, desc="resistor 10k 1% 0603 (encoder output pull-up to 5 V)")
        R(f"R{rn + 1}", "1k", src, flt, g)
        C(f"C{cn}", "1n", flt, "GND", g)
        rn += 2
        cn += 1
        enc_in.append((flt, f"ENC{i}_{ch}"))
part("U16", "mse:74LVC14", "74LVC14A", "Package_SO:TSSOP-14_4.4x5mm_P0.65mm",
     {"1": enc_in[0][0], "2": enc_in[0][1], "3": enc_in[1][0], "4": enc_in[1][1], "5": enc_in[2][0], "6": enc_in[2][1],
      "9": enc_in[3][0], "8": enc_in[3][1], "11": enc_in[4][0], "10": enc_in[4][1], "13": enc_in[5][0], "12": enc_in[5][1],
      "7": "GND", "14": "+3V3"}, mpn="SN74LVC14APWR", mfr="Texas Instruments",
     desc="hex Schmitt inverter, 5 V tolerant inputs at 3.3 V supply (encoders 1-3)", group=g)
part("U17", "mse:74LVC14", "74LVC14A", "Package_SO:TSSOP-14_4.4x5mm_P0.65mm",
     {"1": enc_in[6][0], "2": enc_in[6][1], "3": enc_in[7][0], "4": enc_in[7][1], "5": "GND", "6": NC,
      "9": "GND", "8": NC, "11": "GND", "10": NC, "13": "GND", "12": NC,
      "7": "GND", "14": "+3V3"}, mpn="SN74LVC14APWR", mfr="Texas Instruments",
     desc="hex Schmitt inverter (encoder 4; unused inputs tied to GND)", group=g)
C("C69", "100n", "+3V3", "GND", g)
C("C70", "100n", "+3V3", "GND", g)

# ====================================================================== 12 low-side outputs
g = "12 low-side outputs"
part("U18", "mse:74AHCT125", "74AHCT125", "Package_SO:TSSOP-14_4.4x5mm_P0.65mm",
     {"2": "GLOW_PWM", "1": "GND", "5": "IR_PWM", "4": "GND", "9": "FAN_PWM", "10": "GND", "12": "RING_CTL", "13": "GND",
      "7": "GND", "3": "GLOW_DRV", "6": "IR_DRV", "8": "FAN_DRV", "11": "RING_DRV", "14": "+5V"},
     mpn="SN74AHCT125PWR", mfr="Texas Instruments", desc="quad buffer at 5 V: 3.3 V logic in, 5 V gate drive out", group=g)
C("C71", "100n", "+5V", "GND", g)
outs = [("GLOW", "Q5", "J18", "F7", "GLOW RINGS"), ("IR", "Q6", "J19", "F8", "IR BOARD"),
        ("FAN", "Q7", "J20", "F9", "FAN"), ("RING", "Q8", None, "F10", None)]
rn = 80
for name, q, j, f, label in outs:
    R(f"R{rn}", "100k", f"{name}_PWM" if name != "RING" else "RING_CTL", "GND", g,
      desc="resistor 100k 1% 0603 (input pull-down: output stays off while the Pico / expander boots)")
    R(f"R{rn + 1}", "22", f"{name}_DRV", f"{name}_G", g)
    R(f"R{rn + 2}", "100k", f"{name}_G", "GND", g)
    part(q, "mse:NMOS_SON8", "DMT6007LFG", "mse:Diodes_PowerDI3333-8_DMT6007LFG",
         {"4": f"{name}_G", "1": "GND", "2": "GND", "3": "GND", "5": f"{name}_N", "6": f"{name}_N", "7": f"{name}_N",
          "8": f"{name}_N", "9": f"{name}_N"}, group=g, **DMT6007)
    rn += 3
part("F7", "Device:Polyfuse", "3A PTC", "mse:Bourns_MF-LSMF_2920", {"1": "VSYS", "2": "GLOW_P"},
     mpn="MF-LSMF300/24X-2", mfr="Bourns", desc="PTC 3.0 A hold / 5.2 A trip, 24 V, 2920", group=g)
LEVER("J18", "GLOW RINGS", ["GLOW_P", "GLOW_N"], g, "Glow LED rings: 1 = + , 2 = - (switched)")
part("F8", "Device:Polyfuse", "3A PTC", "mse:Bourns_MF-LSMF_2920", {"1": "VSYS", "2": "IR_P"},
     mpn="MF-LSMF300/24X-2", mfr="Bourns", desc="PTC 3.0 A hold / 5.2 A trip, 24 V, 2920", group=g)
LEVER("J19", "IR BOARD", ["IR_P", "IR_N"], g, "IR board: 1 = + , 2 = - (switched)")
part("JP2", "Connector_Generic:Conn_01x03", "FAN SUPPLY", "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical",
     {"1": "VSYS", "2": "FAN_SEL", "3": "+5V"}, mpn="61300311121", mfr="Wurth",
     desc="fan supply select: shunt on 1-2 = battery (VSYS), 2-3 = 5 V. Shunt is a loose part (fit before use)", group=g)
part("F9", "Device:Polyfuse", "3A PTC", "mse:Bourns_MF-LSMF_2920", {"1": "FAN_SEL", "2": "FAN_P"},
     mpn="MF-LSMF300/24X-2", mfr="Bourns", desc="PTC 3.0 A hold / 5.2 A trip, 24 V, 2920", group=g)
part("D7", "Device:D_Schottky", "B340A", "Diode_SMD:D_SMA", {"1": "FAN_P", "2": "FAN_N"}, mpn="B340A-13-F", mfr="Diodes Inc",
     desc="Schottky 40 V 3 A, SMA: fan flyback clamp", group=g)
LEVER("J20", "FAN", ["FAN_P", "FAN_N"], g, "Fan: 1 = + , 2 = - (switched)")
part("F10", "Device:Polyfuse", "0.5A PTC", "mse:Bourns_MF-LSMF_2920", {"1": "VSYS", "2": "RING_P"},
     mpn="MF-LSMF050X-2", mfr="Bourns", desc="PTC 0.5 A hold / 1.0 A trip, 60 V, 2920 (button ring LED)", group=g)

# ====================================================================== mechanical
for i in range(1, 5):
    part(f"H{i}", "Mechanical:MountingHole", "M3", "MountingHole:MountingHole_3.2mm_M3", {}, group="mechanical",
         desc="M3 mounting hole (plate A)")


def nets():
    out = {}
    for p in PARTS:
        for pin, net in p["pins"].items():
            if net is not None:
                out.setdefault(net, []).append((p["ref"], pin))
    return out


if __name__ == "__main__":
    n = nets()
    refs = [p["ref"] for p in PARTS]
    assert len(refs) == len(set(refs)), [r for r in refs if refs.count(r) > 1]
    print(len(PARTS), "parts,", len(n), "nets")
    for name, pins in sorted(n.items()):
        flag = "   <-- single pin" if len(pins) == 1 else ""
        print(f"{name:12s} {len(pins):3d}  " + " ".join(f"{r}.{p}" for r, p in pins[:14]) + (" ..." if len(pins) > 14 else "") + flag)
