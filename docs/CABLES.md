# Cable and breakout lists – Mesa 7I76EU retrofit

Pin-by-pin wiring between the 7I76EU (`=1DA0.M1 -A10`) and the machine. Source of truth for the signal
assignment: `schematic/MESA_7I76EU_SIGNALMAP.md`; drawings: `schematic/EMCO_PC_Turn_50_V2_Mesa7I76EU.qet`.
Rows marked **VERIFY** must be metered before connecting.

## K1040 – stepper board X201 ↔ breakout -X104 (IDC16, ribbon 1:1)

The original ribbon from the axis controller X104 is plugged into the new breakout `-X104` instead. The 7I76EU
wires land on the breakout's screw terminals.

| X201 / -X104 pin | Signal (EMCO) | 7I76EU | Note |
|---|---|---|---|
| 1 | SR X | TB6:19 OUTPUT2 (sinking) + `-R11` 2.2 kΩ to TB2:6 +5VP | meaning/level VERIFY |
| 2 | DIR X | TB2:5 DIR0+ | polarity VERIFY |
| 3 | DIR X/NEG | TB2:4 DIR0− | |
| 4 | CK X | TB2:3 STEP0+ | polarity VERIFY |
| 5 | CK X/NEG | TB2:2 STEP0− | |
| 6 | SR Z | TB6:20 OUTPUT3 (sinking) + `-R12` 2.2 kΩ to TB2:12 +5VP | meaning/level VERIFY |
| 7 | DIR Z | TB2:11 DIR1+ | |
| 8 | DIR Z/NEG | TB2:10 DIR1− | |
| 9 | CK Z | TB2:9 STEP1+ | |
| 10 | CK Z/NEG | TB2:8 STEP1− | |
| 11–15 | not shown in the drawings | – | **meter**: the signal GND is expected here → TB2:1 / TB2:7 GND |
| 16 | E-Achse (axis enable) | TB6:18 OUTPUT1 (sinking) + `-R10` 2.2 kΩ to TB2:24 +5VP | meaning/level VERIFY |

## K1030 – main drive X1 ↔ breakout -X107 (IDC14, 1:1)

**VERIFY the connector type on the main drive X1 before buying -X107.**

| X1 / -X107 pin | Signal (EMCO) | 7I76EU | Note |
|---|---|---|---|
| 1 | E/AMD | TB6:21 OUTPUT4 (sinking) + `-R13` 2.2 kΩ to TB2:18 +5VP | enable main drive, level VERIFY |
| 2 | E/AMD-NEG | TB6:22 OUTPUT5 (sinking) + `-R14` 2.2 kΩ to TB2:18 +5VP | driven inverted in HAL |
| 3 | DIR MD | TB2:17 DIR2+ | also jumper to TB3:10 ENCB+ |
| 4 | DIR MD-NEG | TB2:16 DIR2− | |
| 5, 6 | not used in the drawings | – | |
| 7 | CLK MD | TB2:15 STEP2+ | |
| 8 | CLK MD-NEG | TB2:14 STEP2− | |
| 9 | NI | `-A11` K3 IN+ → OUT3 → TB6:11 INPUT10 | direction VERIFY |
| 10 | NI-NEG | – | not connected |
| 11 | IA MD | `-A11` K4 IN+ → OUT4 → TB6:12 INPUT11 | direction VERIFY |
| 12 | GND | TB2:13 GND, `-A11` IN− | |
| 13 | SR M | TB6:23 OUTPUT6 (sinking) + `-R15` 2.2 kΩ to TB2:24 +5VP | meaning VERIFY |
| 14 | SR M-NEG | TB6:24 OUTPUT7 (sinking) + `-R16` 2.2 kΩ to TB2:24 +5VP | inverted in HAL |

## K3040 – spindle encoder +1DU1 -B1-X20 ↔ TB3 (shielded)

| X20 pin | Colour | Signal | 7I76EU |
|---|---|---|---|
| 1 | – | GND + shield (cy) | TB3:9 GND (shield on the 7I76EU side only) |
| 2 | br | 5VDC | TB3:12 +5VP |
| 4 | ws | STROBE | TB3:7 ENCA+ |
| 5 | gn | SYNC | TB3:13 IDX+ |
| – | jumper | DIR2+ → ENCB+ | TB2:17 → TB3:10 (count direction) |

Encoder jumpers W11, W12, W16 **left** (single ended).

## Reference switches, sync Beros, limit switches (24VDC-F from -G10)

| Cable | Device | Wire | 7I76EU / supply |
|---|---|---|---|
| K3070 | X reference switch +1DU1 -S1 | contact | 24VDC-F → switch → TB6:1 INPUT0 |
| K3060 | X sync Bero +1DU1 -B1 | br / bl / sw | 24VDC-F / GND / SYXS → TB6:2 INPUT1, `-R20` 2.2 kΩ ½ W from SYXS to 24VDC-F |
| K3100 | Z reference switch | contact | 24VDC-F → switch → TB6:3 INPUT2 |
| K3090 | Z sync Bero | br / bl / sw | 24VDC-F / GND / SYXS → TB6:4 INPUT3, `-R21` to 24VDC-F |
| new | X limits -S10, -S11 (NC, series) | 2 wires | 24VDC-F → -S10 → -S11 → TB6:13 INPUT12 |
| new | Z limits -S12, -S13 (NC, series) | 2 wires | 24VDC-F → -S12 → -S13 → TB6:14 INPUT13 |

## E-stop chain monitoring (terminal strip =1DA0.M1-X2)

| X2 terminal | Signal | 7I76EU |
|---|---|---|
| 1 (via K1/K2 contacts) | chain OK | TB6:5 INPUT4 |
| 10 | door switch -S3 13/14 | TB6:6 INPUT5 |
| 7 | after gear-cover switch -S2 | TB6:7 INPUT6 |
| 11 | E-stop -S1 11/12 | TB6:8 INPUT7 |

The chain itself (S1/S2/S3 → K1/K2) is unchanged and hardwired. VERIFY the X2 bus voltage ≤ 28 V (see the signal
map, Power).

## Turret (=1DD1.U1 -A1)

| Board pin | Signal | 7I76EU |
|---|---|---|
| X3:6 | relay A1 (motor forward) | TB6:17 OUTPUT0 (sourcing 24 V) |
| X3:2 | +5 V decoder | TB2:6 +5VP |
| X3:1 | GND decoder | TB2:7 GND, `-A11` IN− |
| X3:4 | STROBE | `-A11` K1 IN+ → OUT1 → TB6:9 INPUT8 |
| X3:5 | SYNC | `-A11` K2 IN+ → OUT2 → TB6:10 INPUT9 |

## Coolant pump and LED lighting (=1DA0.E1)

| From | To | Note |
|---|---|---|
| 7I76EU TB5:17 OUTPUT8 (sourcing) | `-K10` A1 | coil; A2 → GND bus |
| 230 VAC L (p15 bus, after -S2) → `-F11` → `-K10` 13/14 | `=1DA0.C1-X1:7` → `-M3` | pump L |
| N bus | `=1DA0.C1-X1:8` → `-M3` | pump N |
| PE rail | `=1+1DL1-PE:6` → `-M3` PE | |
| 7I76EU TB5:19 OUTPUT10 (sourcing, ≤ 400 mA) | `=1DA0.M1-X2:12` → `-E1` + | LED strip |
| GND bus | `=1DA0.M1-X2:13` → `-E1` − | |

## Power

| From | To |
|---|---|
| 230 VAC (after -S2) → `-F10` 1 AT | `-G10` L; N, PE |
| `-G10` V+ (24VDC-F) → `-F1` 2,5AT | TB1:1–4 VFIELD |
| `-G10` V+ (24VDC-F) → `-F3` 2,5AT | TB3:21/22 UNREG LOGIC PWR+ |
| `-G10` V− | X2:6 GND bus, TB1:6–8, TB3:23/24 |
| 24VDC-F / GND | `-A11` output supply, sensors above |
| frame-ground blade | PE rail |

## Host

| Cable | From | To |
|---|---|---|
| `-W1` CAT5e | PC Mesa port (10.10.10.100/24) | 7I76EU RJ45 (10.10.10.10 from EEPROM: W13 down, W14 up) |
