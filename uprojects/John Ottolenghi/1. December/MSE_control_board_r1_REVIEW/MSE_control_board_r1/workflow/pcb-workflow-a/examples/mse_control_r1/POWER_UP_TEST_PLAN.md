# MSE4 control board r1 — first power-up test plan

Do the steps in order. Stop at the first step that does not match, and write down what you saw.
Tools: bench power supply with a current limit, multimeter, the board, USB cable. Battery comes LAST.

Test pads (TP) are marked on the board. "GND" = TP2 / TP10 or any GND pin.

| Pad | Signal | Expected when ON |
|---|---|---|
| TP1 | VBAT_F (battery after the 20 A fuse) | supply voltage |
| TP3 | VSYS (switched battery) | supply voltage |
| TP4 | switch command (LTC4368 /SHDN) | 3.3 V on, 0 V off |
| TP5 | always-on 3.3 V | 3.3 V (also when OFF) |
| TP7 | dock input after its fuse | dock voltage when docked |
| TP8 | +5V | 5.0 V |
| TP9 | +12V | 12.0 V |
| TP11 | +3V3 (from the Pico) | 3.3 V |
| TP12 | Pico VSYS | about 4.6 V |
| TP17 | SEN66 3.3 V | 3.3 V |

## Step 0 — look and measure, no power
1. Look at every chip under a light: no solder bridges, pin 1 marks match the silkscreen.
2. The XT60 on the board: check that the pin marked **+** on the silkscreen is the pin your battery lead's **+** goes to.
3. Encoder plug orientation (do this once, board unpowered): plug one motor's encoder cable into ENC1. Meter on resistance:
   the **black** wire (at the motor end of the cable) must read 0 Ω to TP2 (GND), and the **blue** wire must NOT.
   The pin next to the printed "G" is GND. If black does not read 0 Ω, the plug sits the other way round in this socket:
   lift the 4 crimp contacts out of the plug with a pin and put them back in reverse order (black at the "G" end) —
   on all four encoder cables — before any power is applied.
4. Meter on resistance, between GND and each of: TP1, TP3, TP5, TP8, TP9, TP11. None may read under 100 Ω.
   (Big capacitors make the reading climb slowly — that is fine.)

## Step 1 — always-on circuit only (Pololu modules NOT soldered yet)
1. Bench supply: **12.0 V, current limit 100 mA**. Connect to the XT60 (+ and −) with the 20 A fuse fitted in F1.
2. Expect: supply current **below 1 mA**.
3. TP5 = 3.3 V. TP4 = 0 V. TP3 = 0 V. (The board must start OFF.)

## Step 2 — reverse-battery check (optional but recommended)
1. Supply 12.0 V, limit **50 mA**, connect it the WRONG way round for 2 seconds.
2. Expect: current about 0 mA, TP3 = 0 V. Then turn the supply off and connect it the right way again.

## Step 3 — button and main switch
1. Connect the power button to the 5-way terminal J3 (green C, blue NO, yellow NC, red LED+, black LED−).
2. Press the button once. Expect: TP4 goes to 3.3 V, and **TP3 (VSYS) rises to 12 V** after about 0.03 s.
3. Supply current stays below 100 mA (the motor drivers are asleep, no modules fitted).
4. To turn it off without firmware: turn the supply off. Turn it back on: the board must start OFF again.
5. FORCE-ON jumper: fit a jumper on JP1. Expect VSYS on without pressing the button. Remove the jumper.

## Step 4 — under- and over-voltage cut-offs
1. Board ON (button). Lower the supply slowly. Expect VSYS to switch off at **about 9.0 V**.
2. Raise it slowly. Expect VSYS back on at **about 9.5 V**.
3. Raise to **16.8 V** (stay below 18 V). Expect VSYS off at **about 16.7 V**. Back to 12 V.

## Step 5 — 5 V module (D36V50F5)
1. Solder the D36V50F5 on its header pins — **all 12 pins**. Check the orientation against the silkscreen labels (VO, G, VI, RP, EN, PG).
2. Supply 12 V, limit **300 mA**. Press the button.
3. TP8 = 5.0 V. TP12 ≈ 4.6 V. TP11 = 3.3 V. The Pico's green LED does whatever its firmware does (a new Pico is blank).

## Step 6 — Pico, USB and I2C
1. Flash a test firmware through the Pico's own micro-USB (hold BOOTSEL while plugging in) — or through the USB-C.
2. I2C scan must find **0x20** (TCA9534) and **0x40** (INA226). With the SEN66 plugged in: also **0x6B**.
3. Firmware sets GP13 high → the board must switch itself **OFF**.
4. While on, pressing the button must show on GP22 (reads low while pressed).
5. TCA9534 input P0 (LTC4368 FAULT) reads high, P1 (5 V power-good) reads high.

## Step 7 — 12 V module (S13V25F12)
1. Solder the S13V25F12 on its 5-pin header (EN, VIN, G, G, VO).
2. Supply 12 V, limit 300 mA. Press the button. TP9 = 12.0 V.
3. Connect the LiDAR. Raise the limit to 1.5 A. The LiDAR must start.

## Step 8 — motors, one at a time
1. Supply limit **1.0 A**. Connect motor 1 (red M+, white M−) and its encoder plug.
2. Firmware: nSLEEP (GP9) high, small PWM duty on motor 1. The wheel must turn slowly; then reverse.
3. Encoder counts must go up in one direction and down in the other.
4. Repeat for motors 2, 3, 4. Then all four together with the limit at 3 A.

## Step 9 — outputs
Glow rings, IR board, fan (set JP2 first: 1-2 = battery, 2-3 = 5 V), button ring LED: switch each one on from firmware.

## Step 10 — dock input
1. Bench supply on the dock terminal J2: 14.6 V, limit 1 A, with the main battery input powered at 12 V.
2. TP7 = 14.6 V, and the current flows into the board (the battery input supply sees its current drop).
3. GP28 reads about 14.6 V × 20/120 = 2.4 V.

## Step 11 — battery (last)
1. Battery lead with its own 20 A fuse at the battery. Check polarity with the meter **before** plugging in.
2. Plug in. Board starts OFF. Press the button. INA226 reads battery voltage and current.
3. Run all motors, check nothing gets hot (touch test after 2 minutes: drivers, MOSFETs, fuses).
