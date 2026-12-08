"""Sniffi main board, MMA model (Rev B circuit, column only) - the circuit as data (single source for the schematic, the board and the BOM).

Power:   2-cell Li-ion pack (6.0-8.4 V) on J1 (+ balance tap on J2), USB-C charging through a BQ25887.
         F1 is a Nano2 fuse in a clip holder (replaceable without soldering).
Logic:   ESP32-S3-MINI-1 (native USB for flashing and logging, Wi-Fi and Bluetooth LE on the module antenna).
MMA MODEL: ONE heater channel (column), no trap channel, no blower, no J8. Fuse 5 A. 3-wire AOLIKES pack.
         r3 (2026-12-04): battery (J1), cell mid-point (J2), heater (J5), pump (J6) and fan (J11) are 3.5 mm screw terminals
         (DEGSON DG350, all fitted by the assembler); was XT30 / XH / Micro-Fit / JST PH in r1. J10 Hall unchanged.
Heaters: high-side P-FET channel (column; the full model also has a trap channel). Each coil returns through a 4-terminal shunt read by an
         INA226, which also reads the coil's high-side voltage, so the nickel coil is its own thermometer.
         Dead-man: both heater gate drivers return through Q10, which only conducts while the ESP32 keeps
         toggling ALIVE (IO41) in software. A frozen or resetting ESP32 drops both heaters in about 0.5 s.
Loads:   pump and valve from a 6.0 V buck (U8), so they can never see pack voltage; cooling fan (J11, IO16 PWM) from 5 V.
Sensors: on the board, on I2C bus 1: BME680 (0x77), SGP41 (0x59), ADS1115 (0x48) reading the Figaro TGS2620
         through its 2 x 4.7 k load. J8/J9 stay as expansion plugs on the same bus. J10 = wand Hall sensor.
Power on/off: SW1 or USB power or the ESP32 (PWR_HOLD) raises PWR_EN, which switches the pack onto a divider
         at the 5 V regulator's enable pin. The regulator itself then refuses to run below about 5.8 V
         (falling) and will not start below about 6.55 V: a hardware low-battery cut-off. Released = off.
Firmware notes: toggle ALIVE at 50-200 Hz from the control loop (NOT from a PWM peripheral).
         TGS2620 bottom view, tab up: pin 4 top-left, 1 top-right, 3 bottom-left, 2 bottom-right.
"""

PARTS = []
NC = None

FP_R = {"0603": "Resistor_SMD:R_0603_1608Metric", "1206": "Resistor_SMD:R_1206_3216Metric"}
FP_C = {"0603": "Capacitor_SMD:C_0603_1608Metric", "0805": "Capacitor_SMD:C_0805_2012Metric",
        "1206": "Capacitor_SMD:C_1206_3216Metric"}


def part(ref, sym, value, fp, pins, mpn="", mfr="", desc="", dnp=False, group="misc"):
    PARTS.append(dict(ref=ref, sym=sym, value=value, fp=fp, pins=dict(pins), mpn=mpn, mfr=mfr, desc=desc,
                      dnp=dnp, group=group))


def R(ref, value, a, b, group, size="0603", mpn="", desc=""):
    part(ref, "Device:R", value, FP_R[size], {"1": a, "2": b}, mpn=mpn, desc=desc or f"resistor {value} 1% {size}",
         group=group)


def C(ref, value, a, b, group, size="0603", mpn="", desc=""):
    part(ref, "Device:C", value, FP_C[size], {"1": a, "2": b}, mpn=mpn, desc=desc or f"capacitor {value} {size}",
         group=group)


C22U = dict(size="1206", mpn="GRM31CR61E226KE15L", desc="22 uF 25 V X5R 1206")
C10U = dict(size="0805", mpn="GRM21BR61E106KA73L", desc="10 uF 25 V X5R 0805")
C100N = dict(size="0603", mpn="CL10B104KB8NNNC", desc="100 nF 50 V X7R 0603")
C1U = dict(size="0603", mpn="CL10A105KA8NNNC", desc="1 uF 25 V X5R 0603")

# r3 (2026-12-04, Brett): the battery, mid-tap, heater, pump and fan wires go into 3.5 mm PCB screw terminals at the board
# edge (horizontal wire entry, screws from above). One part for all five: DEGSON DG350-3.5-02P-14-00A(H), LCSC C2760668,
# 2-pole (the DG350 series starts at 2 poles, so J2 = 2-pole with pin 1 unused). IEC 10 A / UL 7 A, 0.5-1.0 mm2, 8.4 mm tall.
# J5 uses the mirrored-pad-number footprint so pin 1 stays on the right as in r1 (same physical part). J10 (Hall) unchanged.
TB = dict(mpn="DG350-3.5-02P-14-00A(H)", mfr="DEGSON")
TB_FP = "sniffi:Degson_DG350-3.5-02P_1x02_P3.50mm_Horizontal"

# ------------------------------------------------------------------ battery input
g = "1 battery in"
part("J1", "Connector_Generic:Conn_01x02", "BATTERY", TB_FP,
     {"1": "GND", "2": "VBAT_RAW"}, desc="screw terminal 2-pole 3.5 mm, battery: pin 1 = pack - (black), pin 2 = pack + (red)", group=g, **TB)
part("J2", "Connector_Generic:Conn_01x02", "CELL MID", TB_FP,
     {"1": NC, "2": "CELL_MID"}, desc="screw terminal 2-pole 3.5 mm, cell mid-point (yellow wire / pack B-M pad) into pin 2; pin 1 not connected. The charger needs the real mid-point to charge a 2-cell pack.",
     group=g, **TB)
part("F1", "Device:Fuse", "5A", "Fuse:Fuseholder_Littelfuse_Nano2_154x", {"1": "VBAT_RAW", "2": "VBAT"},
     mpn="0154005.DR", mfr="Littelfuse", desc="5 A fast fuse in a clip holder (OMNI-BLOK); spare fuse 0451005.MRL",
     group=g)
part("D1", "Diode:SS34", "SS34", "Diode_SMD:D_SMA", {"1": "VBAT", "2": "GND"}, mpn="SS34", mfr="onsemi",
     desc="reverse-battery clamp (blows F1)", group=g)
C("C1", "22u", "VBAT", "GND", g, **C22U)
C("C2", "22u", "VBAT", "GND", g, **C22U)
C("C3", "100n", "VBAT", "GND", g, **C100N)
R("R58", "1M", "VBAT", "CELL_MID", g, desc="resistor 1M 1% 0603 (holds the cell mid-point at half pack voltage when a 2-wire pack has no mid tap)")
R("R59", "1M", "CELL_MID", "GND", g, desc="resistor 1M 1% 0603 (see R58)")
R("R1", "220k", "VBAT", "VBAT_SNS", g)
R("R2", "100k", "VBAT_SNS", "GND", g)
C("C26", "100n", "VBAT_SNS", "GND", g, **C100N)
part("TP1", "Connector:TestPoint", "VBAT", "TestPoint:TestPoint_Pad_D1.5mm", {"1": "VBAT"}, group=g)

# ------------------------------------------------------------------ USB-C
g = "2 USB-C"
# 2026-12-03 (Brett): the USB-C socket moves to a small TAIL BOARD at the back of the case (sniffi_tail_usb). Here the tongue
# keeps 8 solder holes for the lead: a ready-made JST PH 8-pin lead, plug end at the tail board, tinned wires soldered here.
# 2 holes each for VBUS and GND (charging draws up to ~3 A; PH is 2 A per pin). U2 ESD and the CC/VBUS parts stay here.
part("J3", "Connector_Generic:Conn_02x04_Odd_Even", "USB lead pads", "sniffi:USB_Lead_Pads_2x4_P3.0mm",
     {"1": "CC1", "2": "VBUS", "3": "USB_DP", "4": "GND", "5": "USB_DM", "6": "GND", "7": "CC2", "8": "VBUS"},
     desc="8 solder holes for the USB lead to the tail USB-C board (pin n = wire n of the JST PH 8-pin lead); no part fitted",
     dnp=True, group=g)
part("U2", "Power_Protection:USBLC6-2SC6", "USBLC6-2SC6", "Package_TO_SOT_SMD:SOT-23-6",
     {"1": "USB_DM", "6": "USB_DM", "3": "USB_DP", "4": "USB_DP", "2": "GND", "5": "VBUS"}, mpn="USBLC6-2SC6",
     mfr="STMicroelectronics", desc="USB ESD protection", group=g)
R("R3", "5.1k", "CC1", "GND", g)
R("R4", "5.1k", "CC2", "GND", g)
R("R5", "100k", "CC1", "CC1_SNS", g)
R("R6", "100k", "CC2", "CC2_SNS", g)
C("C29", "100n", "CC1_SNS", "GND", g, **C100N)
C("C30", "100n", "CC2_SNS", "GND", g, **C100N)
R("R7", "100k", "VBUS", "VBUS_SNS", g)
R("R8", "100k", "VBUS_SNS", "GND", g)
C("C31", "100n", "VBUS_SNS", "GND", g, **C100N)

# ------------------------------------------------------------------ charger
g = "3 charger"
part("U1", "Battery_Management:BQ25887RGE", "BQ25887", "Package_DFN_QFN:Texas_RGE0024H_VQFN-24-1EP_4x4mm_P0.5mm_EP2.7x2.7mm",
     {"1": "CHG_PG", "2": NC, "3": "CHG_CD", "4": "SDA0", "5": "SCL0", "6": "CHG_INT", "7": "CHG_TS", "8": "CHG_ILIM",
      "9": "CHG_MID", "10": "CHG_CBSET", "11": "REGN", "12": "CHG_BTST", "13": "VBAT", "14": "VBAT", "15": "CHG_SNS",
      "16": "CHG_SNS", "17": "CHG_SW", "18": "CHG_SW", "19": "GND", "20": "GND", "21": "PMID", "22": "PMID",
      "23": "VBUS", "24": "CHG_PSEL", "25": "GND"}, mpn="BQ25887RGER", mfr="Texas Instruments",
     desc="2-cell boost charger with cell balancing, 5 V USB input", group=g)
part("L1", "Device:L", "1uH", "Inductor_SMD:L_Coilcraft_XAL4020-XXX", {"1": "PMID", "2": "CHG_SW"},
     mpn="XGL4020-102MEC", mfr="Coilcraft", desc="1 uH shielded inductor 4x4x2 mm (XGL4020 replaces the discontinued XAL4020, same land pattern)", group=g)
C("C4", "1u", "VBUS", "GND", g, **C1U)
C("C5", "22u", "PMID", "GND", g, **C22U)
C("C6", "22u", "PMID", "GND", g, **C22U)
C("C7", "47n", "CHG_BTST", "CHG_SW", g, mpn="CL10B473KB8NNNC", desc="47 nF 50 V X7R 0603")
C("C8", "4.7u", "REGN", "GND", g, mpn="CL10A475KP8NNNC", desc="4.7 uF 10 V X5R 0603")
C("C9", "22u", "CHG_SNS", "GND", g, **C22U)
C("C10", "22u", "CHG_SNS", "GND", g, **C22U)
C("C11", "22u", "CHG_SNS", "GND", g, **C22U)
C("C12", "10u", "VBAT", "GND", g, **C10U)
R("R9", "383", "CHG_ILIM", "GND", g, desc="resistor 383R 1% 0603 (input-current ceiling about 3.3 A)")
R("R10", "5.23k", "REGN", "CHG_TS", g)
R("R11", "30.1k", "CHG_TS", "GND", g)
R("R12", "10k", "CHG_TS", "GND", g, desc="stands in for the pack thermistor (fit a 10k NTC here later)")
R("R13", "300", "CHG_MID", "CELL_MID", g)
R("R14", "100", "CHG_CBSET", "CELL_MID", g, size="1206", desc="resistor 100R 1% 1206 (balance current, 2 in parallel)")
R("R15", "100", "CHG_CBSET", "CELL_MID", g, size="1206", desc="resistor 100R 1% 1206 (balance current, 2 in parallel)")
R("R16", "100k", "VBUS", "CHG_PSEL", g)
R("R17", "100k", "CHG_PSEL", "GND", g)
R("R18", "10k", "+3V3", "CHG_PG", g)
R("R19", "10k", "+3V3", "CHG_INT", g)

# ------------------------------------------------------------------ rails and power switch
g = "4 rails and power switch"
part("U3", "Regulator_Switching:AP63205WU", "AP63205", "Package_TO_SOT_SMD:TSOT-23-6",
     {"1": "+5V", "2": "BUCK_EN", "3": "VBAT", "4": "GND", "5": "BUCK_SW", "6": "BUCK_BST"}, mpn="AP63205WU-7",
     mfr="Diodes Inc", desc="5 V 2 A buck regulator", group=g)
part("L2", "Device:L", "4.7uH", "Inductor_SMD:L_Coilcraft_XAL4020-XXX", {"1": "BUCK_SW", "2": "+5V"},
     mpn="XGL4020-472MEC", mfr="Coilcraft", desc="4.7 uH shielded inductor 4x4x2 mm (XGL4020 replaces the discontinued XAL4020)", group=g)
C("C13", "10u", "VBAT", "GND", g, **C10U)
C("C14", "100n", "BUCK_BST", "BUCK_SW", g, **C100N)
C("C15", "22u", "+5V", "GND", g, **C22U)
C("C16", "22u", "+5V", "GND", g, **C22U)
part("U4", "Regulator_Linear:AP2112K-3.3", "AP2112K-3.3", "Package_TO_SOT_SMD:SOT-23-5",
     {"1": "+5V", "2": "GND", "3": "+5V", "4": NC, "5": "+3V3"}, mpn="AP2112K-3.3TRG1", mfr="Diodes Inc",
     desc="3.3 V 600 mA regulator", group=g)
C("C17", "1u", "+5V", "GND", g, **C1U)
C("C18", "10u", "+3V3", "GND", g, **C10U)
# MMA case: a printed plunger presses SW1 from above, so it is a top-push switch (the Rev B EVQ-PUJ02K is side-push)
part("SW1", "Switch:SW_Push", "POWER/START", "Button_Switch_SMD:SW_Push_1P1T_NO_CK_KMR2", {"1": "BTN_VB", "2": "BTN_RAW"},
     mpn="KMR221NGLFS", mfr="C&K", desc="top-push tactile switch (printed plunger from above)", group=g)
R("R20", "1k", "VBAT", "BTN_VB", g)
part("D3", "Diode:BAT54C", "BAT54C", "Package_TO_SOT_SMD:SOT-23", {"1": "BTN_RAW", "2": "BTN_RAW", "3": "PWR_EN"},
     mpn="BAT54C", mfr="Nexperia", desc="dual Schottky, common cathode", group=g)
part("D2", "Diode:BAT54C", "BAT54C", "Package_TO_SOT_SMD:SOT-23", {"1": "PWR_HOLD", "2": "VBUS", "3": "PWR_EN"},
     mpn="BAT54C", mfr="Nexperia", desc="dual Schottky, common cathode", group=g)
R("R21", "470k", "PWR_EN", "GND", g)
C("C25", "1u", "PWR_EN", "GND", g, **C1U)     # with R21: a tap on the button holds power for about 0.5 s
# PWR_EN switches the pack onto the regulator's enable divider: on/off and low-battery cut-off in one
part("Q8", "Transistor_FET:2N7002", "2N7002", "Package_TO_SOT_SMD:SOT-23", {"1": "PWR_EN", "2": "GND", "3": "SW_G"},
     mpn="2N7002", mfr="Nexperia", desc="N-channel MOSFET, gate driver", group=g)
part("Q9", "Transistor_FET:BSS84", "BSS84", "Package_TO_SOT_SMD:SOT-23", {"1": "SW_G", "2": "VBAT", "3": "VBAT_EN"},
     mpn="BSS84", mfr="Nexperia", desc="P-channel MOSFET 50 V 130 mA (feeds the low-battery divider)", group=g)
R("R45", "1M", "VBAT", "SW_G", g)
R("R46", "63.4k", "VBAT_EN", "BUCK_EN", g)     # with R47: off below about 5.8 V, on above about 6.55 V
R("R47", "13.7k", "BUCK_EN", "GND", g)
C("C32", "100n", "BUCK_EN", "GND", g, **C100N)
# 6 V rail for the pump and the valve (both are 6 V parts)
part("U8", "Regulator_Switching:AP63200WU", "AP63200", "Package_TO_SOT_SMD:TSOT-23-6",
     {"1": "P6_FB", "2": "+5V", "3": "VBAT", "4": "GND", "5": "P6_SW", "6": "P6_BST"}, mpn="AP63200WU-7",
     mfr="Diodes Inc", desc="adjustable 2 A buck regulator, set to 6.0 V", group=g)
part("L3", "Device:L", "4.7uH", "Inductor_SMD:L_Coilcraft_XAL4020-XXX", {"1": "P6_SW", "2": "+6V"},
     mpn="XGL4020-472MEC", mfr="Coilcraft", desc="4.7 uH shielded inductor 4x4x2 mm (XGL4020 replaces the discontinued XAL4020)", group=g)
C("C33", "10u", "VBAT", "GND", g, **C10U)
C("C34", "100n", "P6_BST", "P6_SW", g, **C100N)
C("C35", "22u", "+6V", "GND", g, **C22U)
C("C36", "22u", "+6V", "GND", g, **C22U)
R("R48", "158k", "+6V", "P6_FB", g)
R("R49", "24.3k", "P6_FB", "GND", g)
C("C37", "100p", "+6V", "P6_FB", g, mpn="CL10C101JB8NNNC", desc="100 pF 50 V C0G 0603")
R("R22", "220k", "BTN_RAW", "BTN_SNS", g)
R("R23", "100k", "BTN_SNS", "GND", g)
C("C27", "100n", "BTN_SNS", "GND", g, **C100N)
part("TP4", "Connector:TestPoint", "GND", "TestPoint:TestPoint_Pad_D1.5mm", {"1": "GND"}, group=g)
part("TP5", "Connector:TestPoint", "PWR_EN", "TestPoint:TestPoint_Pad_D1.5mm", {"1": "PWR_EN"}, group=g)

# ------------------------------------------------------------------ controller
g = "5 controller"
esp = {str(n): "GND" for n in (1, 2, 42, 43, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65)}
esp.update({
    "3": "+3V3", "45": "ESP_EN",
    "4": "BOOT",          # IO0
    "5": "VBAT_SNS",      # IO1  ADC1
    "6": "CC1_SNS",       # IO2  ADC1
    "7": NC,              # IO3  strapping pin, left open
    "8": "CC2_SNS",       # IO4  ADC1
    "9": "HALL",          # IO5  ADC1
    "10": "BTN_SNS",      # IO6  ADC1
    "11": "VBUS_SNS",     # IO7  ADC1
    "12": "SDA0",         # IO8
    "13": "SCL0",         # IO9
    "14": "SDA1",         # IO10
    "15": "SCL1",         # IO11
    "16": NC,             # IO12 (trap enable in the full model)
    "17": "COL_EN",       # IO13
    "18": "PUMP_PWM",     # IO14
    "19": "VALVE_CTL",    # IO15
    "20": "BLOWER_CTL",   # IO16  cooling fan PWM (not a strapping pin)
    "21": "PWR_HOLD",     # IO17
    "22": "LED_DIN",      # IO18
    "23": "USB_DM",       # IO19
    "24": "USB_DP",       # IO20
    "25": "INA_ALERT",    # IO21
    "26": NC,             # IO26
    "27": NC, "28": NC, "29": NC, "30": NC, "31": NC, "32": NC, "33": NC,
    "34": "CHG_INT",      # IO38
    "35": "CHG_PG",       # IO39
    "36": "CHG_CD",       # IO40
    "37": "ALIVE",        # IO41  dead-man: toggle in software or the heaters drop out
    "38": "ADS_RDY",      # IO42
    "39": "UART_TX", "40": "UART_RX",
    "41": NC,             # IO45 strapping
    "44": NC,             # IO46 strapping
})
part("U5", "RF_Module:ESP32-S3-MINI-1", "ESP32-S3-MINI-1-N8", "sniffi:ESP32-S3-MINI-1_EdgeAntenna_Keepout17", esp,
     mpn="ESP32-S3-MINI-1-N8", mfr="Espressif", desc="ESP32-S3 module, 8 MB flash, PCB antenna", group=g)
C("C19", "10u", "+3V3", "GND", g, **C10U)
C("C20", "100n", "+3V3", "GND", g, **C100N)
R("R24", "10k", "+3V3", "ESP_EN", g)
C("C21", "1u", "ESP_EN", "GND", g, **C1U)
part("SW2", "Switch:SW_Push", "RESET", "Button_Switch_SMD:SW_Push_1P1T_NO_CK_KMR2", {"1": "ESP_EN", "2": "GND"},
     mpn="KMR221NGLFS", mfr="C&K", desc="tactile switch", group=g)
part("SW3", "Switch:SW_Push", "BOOT", "Button_Switch_SMD:SW_Push_1P1T_NO_CK_KMR2", {"1": "BOOT", "2": "GND"},
     mpn="KMR221NGLFS", mfr="C&K", desc="tactile switch", group=g)
R("R25", "4.7k", "+3V3", "SDA0", g)
R("R26", "4.7k", "+3V3", "SCL0", g)
R("R27", "2.2k", "+3V3", "SDA1", g)
R("R28", "2.2k", "+3V3", "SCL1", g)
R("R29", "10k", "+3V3", "INA_ALERT", g)
part("LED1", "LED:WS2812B-2020", "WS2812B-2020", "LED_SMD:LED_WS2812B-2020_PLCC4_2.0x2.0mm",
     {"1": NC, "2": "GND", "3": "LED_DIN", "4": "LED_VDD"}, mpn="WS2812B-2020", mfr="Worldsemi",
     desc="RGB status LED", group=g)
part("D9", "Diode:1N4148WS", "1N4148WS", "Diode_SMD:D_SOD-323", {"1": "LED_VDD", "2": "+5V"}, mpn="1N4148WS",
     mfr="onsemi", desc="drops the LED supply so 3.3 V data is read reliably", group=g)
C("C24", "100n", "LED_VDD", "GND", g, **C100N)
part("J12", "Connector_Generic:Conn_01x06", "PROG", "Connector_PinHeader_1.27mm:PinHeader_1x06_P1.27mm_Vertical",
     {"1": "GND", "2": "+3V3", "3": "UART_TX", "4": "UART_RX", "5": "ESP_EN", "6": "BOOT"}, dnp=True,
     desc="serial/programming pads, not fitted", group=g)


# ------------------------------------------------------------------ heaters
def heater(n, name, shunt_val, shunt_mpn, a0, refs):
    g = f"{n} {name.lower()} heater"
    q, qd, d, rs, u, j, rpu, rg, rpd, rvb, cd = refs
    part(q, "Transistor_FET:DMP3013SFV", "DMP3013SFV", "Package_SON:Diodes_PowerDI3333-8",
         {"1": "VBAT", "2": "VBAT", "3": "VBAT", "4": f"{name}_G", "5": f"{name}_P"}, mpn="DMP3013SFV-7",
         mfr="Diodes Inc", desc="P-channel MOSFET 30 V 17 mOhm, heater high-side switch", group=g)
    R(rpu, "10k", "VBAT", f"{name}_G", g, desc="resistor 10k 1% 0603 (holds the heater OFF by default)")
    R(rg, "100", f"{name}_G", f"{name}_GD", g)
    part(qd, "Transistor_FET:2N7002", "2N7002", "Package_TO_SOT_SMD:SOT-23",
         {"1": f"{name}_EN", "2": "HEAT_RTN", "3": f"{name}_GD"}, mpn="2N7002", mfr="Nexperia",
         desc="N-channel MOSFET, gate driver", group=g)
    R(rpd, "10k", f"{name}_EN", "GND", g, desc="resistor 10k 1% 0603 (gate pull-down: OFF while the ESP32 boots)")
    part(d, "Device:D_Schottky", "MBR0540", "Diode_SMD:D_SOD-123", {"1": f"{name}_P", "2": "GND"}, mpn="MBR0540T1G",
         mfr="onsemi", desc="Schottky 40 V 0.5 A", group=g)
    part(j, "Connector_Generic:Conn_01x02", f"{name} coil", TB_FP + "_Pin1Right",
         {"1": f"{name}_P", "2": f"{name}_N"}, desc="screw terminal 2-pole 3.5 mm, heater coil: pin 1 = high side, pin 2 = to the shunt",
         group=g, **TB)
    part(rs, "Device:R_Shunt", shunt_val, "Resistor_SMD:R_Shunt_Vishay_WSK2512_6332Metric_T2.21mm",
         {"1": f"{name}_N", "4": "GND", "2": f"{name}_KP", "3": f"{name}_KN"}, mpn=shunt_mpn, mfr="Vishay",
         desc=f"4-terminal current shunt {shunt_val} 1% 1 W", group=g)
    R(rvb, "100", f"{name}_P", f"{name}_VB", g)
    part(u, "Sensor_Energy:INA226", "INA226", "Package_SO:TSSOP-10_3x3mm_P0.5mm",
         {"1": "GND", "2": a0, "3": "INA_ALERT", "4": "SDA0", "5": "SCL0", "6": "+3V3", "7": "GND",
          "8": f"{name}_VB", "9": f"{name}_KN", "10": f"{name}_KP"}, mpn="INA226AIDGSR", mfr="Texas Instruments",
         desc="current/voltage monitor (coil resistance = coil temperature)", group=g)
    C(cd, "100n", "+3V3", "GND", g, **C100N)


heater(7, "COL", "20m", "WSK2512R0200FEA", "+3V3", ("Q2", "Q4", "D5", "RS2", "U7", "J5", "R34", "R35", "R36", "R37", "C23"))

# dead-man: ALIVE must keep toggling or Q10 opens and both heater gate drivers lose their ground
g = "7z heater dead-man"
R("R50", "1k", "ALIVE", "DM_A", g)
C("C38", "1u", "DM_A", "DM_X", g, **C1U)
part("D10", "Diode:BAT54S", "BAT54S", "Package_TO_SOT_SMD:SOT-23", {"1": "GND", "2": "HEAT_ARM", "3": "DM_X"},
     mpn="BAT54S", mfr="Nexperia", desc="dual Schottky, series pair (charge pump)", group=g)
C("C39", "1u", "HEAT_ARM", "GND", g, **C1U)
R("R51", "470k", "HEAT_ARM", "GND", g)
part("Q10", "Transistor_FET:AO3400A", "AO3400A", "Package_TO_SOT_SMD:SOT-23",
     {"1": "HEAT_ARM", "2": "GND", "3": "HEAT_RTN"}, mpn="AO3400A", mfr="Alpha & Omega",
     desc="N-channel MOSFET 30 V 5.7 A", group=g)
part("TP6", "Connector:TestPoint", "HEAT_ARM", "TestPoint:TestPoint_Pad_D1.5mm", {"1": "HEAT_ARM"}, group=g)


# ------------------------------------------------------------------ pump, valve, blower
def lowside(name, rail, refs, jdesc, dnp=False):
    g = "8 pump valve blower"
    q, d, j, rg, rpd = refs
    part(q, "Transistor_FET:AO3400A", "AO3400A", "Package_TO_SOT_SMD:SOT-23",
         {"1": f"{name}_G", "2": "GND", "3": f"{name}_N"}, mpn="AO3400A", mfr="Alpha & Omega",
         desc="N-channel MOSFET 30 V 5.7 A", dnp=dnp, group=g)
    R(rg, "100", f"{name}_PWM" if name == "PUMP" else f"{name}_CTL", f"{name}_G", g)
    R(rpd, "10k", f"{name}_G", "GND", g, desc="resistor 10k 1% 0603 (gate pull-down)")
    for r in (rg, rpd):
        PARTS[[x["ref"] for x in PARTS].index(r)]["dnp"] = dnp
    part(d, "Device:D_Schottky", "MBR0540", "Diode_SMD:D_SOD-123", {"1": rail, "2": f"{name}_N"}, mpn="MBR0540T1G",
         mfr="onsemi", desc="Schottky 40 V 0.5 A", dnp=dnp, group=g)
    if dnp:          # J7 valve plug (not fitted): unchanged JST PH
        part(j, "Connector_Generic_MountingPin:Conn_01x02_MountingPin", jdesc, "Connector_JST:JST_PH_S2B-PH-SM4-TB_1x02-1MP_P2.00mm_Horizontal",
             {"1": rail, "2": f"{name}_N", "MP": "GND"}, mpn="S2B-PH-SM4-TB", mfr="JST", desc=f"JST PH 2-pin, {jdesc}",
             dnp=dnp, group=g)
    else:            # r3: pump J6 and fan J11 on screw terminals (the JST PH's GND mounting tabs are gone with it)
        part(j, "Connector_Generic:Conn_01x02", jdesc, TB_FP,
             {"1": rail, "2": f"{name}_N"}, desc=f"screw terminal 2-pole 3.5 mm, {jdesc}: pin 1 = {rail}, pin 2 = {name}_N (low-side switch)",
             group=g, **TB)


lowside("PUMP", "+6V", ("Q5", "D6", "J6", "R38", "R39"), "pump")
# MMA model: the valve is dropped (2026-11-30). Its driver and plug stay on the board, not fitted, for a later version.
lowside("VALVE", "+6V", ("Q6", "D7", "J7", "R40", "R41"), "valve", dnp=True)
# MMA change 2026-12-01 (Brett): cooling fan in the tail (30-40 mm 5 V fan or 4010 blower, up to ~200 mA) = the Rev B blower channel
lowside("BLOWER", "+5V", ("Q7", "D8", "J11", "R42", "R43"), "fan 5V")

# ------------------------------------------------------------------ sensors on the board (I2C bus 1)
g = "9a on-board sensors"
part("U9", "Analog_ADC:ADS1115IDGS", "ADS1115", "Package_SO:TSSOP-10_3x3mm_P0.5mm",
     {"1": "GND", "2": "ADS_RDY", "3": "GND", "4": "TGS_OUT", "5": "V5_HALF", "6": "AIN2", "7": "AIN3", "8": "+3V3",
      "9": "SDA1", "10": "SCL1"}, mpn="ADS1115IDGSR", mfr="Texas Instruments",
     desc="16-bit ADC, I2C address 0x48 (reads the Figaro sensor)", group=g)
C("C40", "100n", "+3V3", "GND", g, **C100N)
R("R52", "10k", "+3V3", "ADS_RDY", g)
part("U10", "sniffi:TGS26xx", "TGS2620", "Package_TO_SOT_THT:TO-39-4",
     {"1": "+5V", "4": "GND", "3": "+5V", "2": "TGS_S"}, mpn="TGS2620-C00", mfr="Figaro", dnp=True,
     desc="solvent-vapour sensor, TO-5 can; fitted by Sniffi after assembly, not by the assembler", group=g)
R("R53", "4.7k", "TGS_S", "TGS_OUT", g)        # Figaro load, upper half
R("R54", "4.7k", "TGS_OUT", "GND", g)          # Figaro load, lower half: the ADC sees at most 2.5 V
C("C41", "100n", "TGS_OUT", "GND", g, **C100N)
R("R55", "10k", "+5V", "V5_HALF", g)           # lets the ADC measure the sensor's 5 V supply
R("R56", "10k", "V5_HALF", "GND", g)
C("C42", "100n", "V5_HALF", "GND", g, **C100N)
part("TP7", "Connector:TestPoint", "AIN2", "TestPoint:TestPoint_Pad_D1.5mm", {"1": "AIN2"}, group=g)
part("TP8", "Connector:TestPoint", "AIN3", "TestPoint:TestPoint_Pad_D1.5mm", {"1": "AIN3"}, group=g)
part("U11", "Sensor:BME680", "BME680", "Package_LGA:Bosch_LGA-8_3x3mm_P0.8mm_ClockwisePinNumbering",
     {"1": "GND", "2": "+3V3", "3": "SDA1", "4": "SCL1", "5": "+3V3", "6": "+3V3", "7": "GND", "8": "+3V3"},
     mpn="BME680", mfr="Bosch Sensortec", desc="gas / humidity / temperature sensor, I2C address 0x77", group=g)
C("C43", "100n", "+3V3", "GND", g, **C100N)
C("C44", "100n", "+3V3", "GND", g, **C100N)
part("U12", "sniffi:SGP41", "SGP41", "sniffi:Sensirion_SGP4x_DFN-6-1EP_2.44x2.44mm_P0.8mm",
     {"1": "SGP_VDD", "2": "GND", "3": "SDA1", "4": "GND", "5": "+3V3", "6": "SCL1", "7": "GND"},
     mpn="SGP41-D-R4", mfr="Sensirion", desc="VOC + NOx sensor, I2C address 0x59", group=g)
R("R57", "4.7", "+3V3", "SGP_VDD", g)          # SGP41 supply filter, per its datasheet
C("C45", "1u", "SGP_VDD", "GND", g, **C1U)
C("C46", "1u", "+3V3", "GND", g, **C1U)

# ------------------------------------------------------------------ expansion plugs
g = "9b plugs"
part("J9", "Connector_Generic_MountingPin:Conn_01x04_MountingPin", "QWIIC", "Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal",
     {"1": "GND", "2": "+3V3", "3": "SDA1", "4": "SCL1", "MP": "GND"}, mpn="SM04B-SRSS-TB", mfr="JST",
     desc="JST SH 4-pin, Qwiic/STEMMA QT expansion", group=g)
part("J10", "Connector_Generic_MountingPin:Conn_01x03_MountingPin", "WAND HALL", "Connector_JST:JST_SH_SM03B-SRSS-TB_1x03-1MP_P1.00mm_Horizontal",
     {"1": "+3V3", "2": "GND", "3": "HALL_IN", "MP": "GND"}, mpn="SM03B-SRSS-TB", mfr="JST",
     desc="JST SH 3-pin, wand Hall sensor", group=g)
R("R44", "1k", "HALL_IN", "HALL", g)
C("C28", "100n", "HALL", "GND", g, **C100N)

# ------------------------------------------------------------------ mechanical
for i in range(1, 5):        # board to case standoffs; button-head (ISO 7380, 4.5 mm head) M2.5 screws
    part(f"H{i}", "Mechanical:MountingHole", "M2.5", "MountingHole:MountingHole_2.7mm_M2.5_ISO7380", {}, group="mechanical")
for i in (5, 6):             # sensor-chamber lid screws
    part(f"H{i}", "Mechanical:MountingHole", "M2", "sniffi:LidScrewHole_2.2mm_M2", {}, group="mechanical")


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


# 2026-12-01 audit: the 1M/1M divider cannot hold the charger's MID pin (up to 15 uA input current), so the real cell
# mid-point is wired to J2 pin 2 by hand and R58/R59 are left unfitted (fit 10k/10k there only as a last-resort fallback).
for _p in PARTS:
    if _p["ref"] in ("R58", "R59"):
        _p["dnp"] = True
