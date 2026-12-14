# Version 2 — Mesa 7I76EU replaces PC card, axis controller and SPS

Source for every 7I76EU pin: `reference/mesa/7i76euman.pdf` (Mesa 7I76EU manual V1.14, pages 8–21).
EMCO side pins: the original EMCO documentation, page pNN (not included in the repository).

## What changes

| Removed (V1) | Replaced by (V2) |
|---|---|
| `+1DP1 -A1` PC slot card RS485 Y4A 013 000 | PC Ethernet NIC → CAT5e → 7I76EU RJ45 (host interface) |
| `=1DA0.M1 -A2` axis controller Y4A 012 000 / Y4A 015 000 | `=1DA0.M1 -A10` Mesa 7I76EU |
| `=1DA0.M1 -A3` SPS 2000 Y4A 011 000 / Y4A 016 000 | 7I76EU field I/O (TB5/TB6) |
| `=1DA0.M1 -A5` DC/DC converter Y4A 014 000 (fed only -A2/-A3) | 7I76EU on-card logic regulator, fed 24 VDC on TB3 |
| RS485 cables K1000/K1010/K1020 | Ethernet cable `-W1` (CAT5e) |

Unchanged: transformer, 24 V rectifier, stepper boards `=1DC0.M1 -A1` (Y4A 018 000), stepper motors,
main drive FRC `=1DB1.U1 -A1` (Y4A 400 000), turret board `=1DD1.U1 -A1`, encoders, sensors, fans,
the hardwired E-stop chain (S1/S2/S3 → K1/K2). The control system only *monitors* the E-stop chain,
exactly as the original axis controller did.

New designations: `=1DA0.M1 -A10` = Mesa 7I76EU; `+1DP1 -PC1` = LinuxCNC PC; `-W1` = Ethernet cable;
`-R10…-R16` = 2.2 kΩ pull-up resistors (see "5 V logic outputs"); `-R20/-R21` = 2.2 kΩ ½ W Bero pull-ups;
`-A11` = 4-channel optocoupler level converter 5 V → 24 V (see field inputs).

## Power (sheet p12 V2)

| 7I76EU | Signal | From |
|---|---|---|
| TB1:1–4 VFIELD | +24 VDC field power | `=.M1 -X2` 24VDC bus via `-F1` 2,5AT (old F1 feed of -A3). Manual: **no switch/relay contact in VFIELD**, fuse only |
| TB1:6–8 GND | field GND | `=.M1 -X2` GND bus |
| TB1:5 VIN | — | not wired, W1 left (VIN = VFIELD) |
| TB3:21/22 UNREG LOGIC PWR+ | +24 VDC logic | 24VDC bus via `-F3` 2,5AT (old feed of -A2) |
| TB3:23/24 GND | logic GND | GND bus (common with field GND: one 24 V supply, isolation not required — allowed per manual p.2) |
| frame ground blade | PE | PE rail |
| `-F2` 2,5AT | spare (old -A3 second feed) | |

Jumpers: W1 left (VIN=VFIELD), W5 up (operate), W6 left (termination on), W7 up (primary flash),
W13/W14 down (IP 192.168.1.121), W11/W12/W16 **left = single-ended encoder** (EMCO encoder is TTL).

## Host link (sheet p13 V2)

`+1DP1 -PC1` LinuxCNC PC, dedicated NIC 192.168.1.100/24 → `-W1` CAT5e → `-A10` RJ45. Driver `hm2_eth`,
board IP 192.168.1.121. RS-422 TB3:15–20 free (spare for sserial expansion, e.g. 7I84).

## Step/dir (5 V differential, RS-422 compatible — drives EMCO's differential receivers directly)

| 7I76EU | LinuxCNC | EMCO pin | EMCO signal | Sheet |
|---|---|---|---|---|
| TB2:3 STEP0+ / TB2:2 STEP0- | stepgen 0 = X | `=1DC0.M1 -A1-X201`:4 / :5 | CK X / CK X/NEG | p20 |
| TB2:5 DIR0+ / TB2:4 DIR0- | stepgen 0 dir | X201:2 / :3 | DIR X / DIR X/NEG | p20 |
| TB2:1 GND | | X201 signal GND (via ribbon GND) | GND | p20 |
| TB2:9 STEP1+ / TB2:8 STEP1- | stepgen 1 = Z | X201:9 / :10 | CK Z / CK Z/NEG | p22 |
| TB2:11 DIR1+ / TB2:10 DIR1- | stepgen 1 dir | X201:7 / :8 | DIR Z / DIR Z/NEG | p22 |
| TB2:15 STEP2+ / TB2:14 STEP2- | stepgen 2 = spindle (velocity mode) | `=1DB1.U1 -A1-X1`:7 / :8 | CLK MD / CLK MD-NEG | p18 |
| TB2:17 DIR2+ / TB2:16 DIR2- | stepgen 2 dir | X1:3 / :4 | DIR MD / DIR MD-NEG | p18 |
| TB2:13 GND | | X1:12 | GND | p18 |
| TB2:19–24, TB3:1–6 | stepgen 3/4 | — | spare | |

The main drive (FRC, Y4A 400 000) is clock/direction controlled, not 0–10 V, so the isolated
analog spindle output **TB4 stays unused** (note it on the drawings).

## Spindle encoder (TB3, single-ended, counter + index mode)

| 7I76EU | EMCO `+1DU1 -B1-X20` (was `-A2-X109`) |
|---|---|
| TB3:12 +5VP | pin 2 5VDC (br) |
| TB3:9 GND | pin 1 GND (+ shield) |
| TB3:7 ENCA+ | pin 4 STROBE (ws) |
| TB3:13 IDX+ | pin 5 SYNC (gn) |
| TB3:8/10/11/14 | not connected (single-ended) |
Cable K3040 and its shield (cy) as in V1, shield to GND at the 7I76EU end.

## Field inputs (sinking; TB6)

**Threshold (manual p.19): high above 60 % of VFIELD, low below 40 %. With 24 V field power that is
14.4 V / 9.6 V — 5 V TTL signals are NOT recognised.** Therefore:
- The four 5 V signals (turret STROBE, turret SYNC, main drive NI, main drive IA MD) go through a new
  level converter `=1DA0.M1 -A11`: 4-channel optocoupler module, 5 V input / 24 V sourcing (PNP) output,
  DIN rail, switching frequency ≥ 1 kHz (PRÜFEN / VERIFY the strobe pulse rate). Input side: signal → IN+,
  5 V logic GND → IN−; output side: +24 V field (behind -F1) and field GND supply, OUTn → 7I76EU input.
  Channels: -A11 K1 = turret STROBE → INPUT8, K2 = turret SYNC → INPUT9, K3 = NI → INPUT10, K4 = IA MD → INPUT11.
- The sync Beros (Balluff BES 516-343-E0-X, NPN per "E0" — PRÜFEN / VERIFY) need a pull-up to +24 V:
  `-R20` (X) and `-R21` (Z), 2.2 kΩ ½ W, between the Bero signal (SYXS) and +24VDC, as Mesa recommends.
- Reference switches and the E-stop chain signals are 24 V contacts: direct, no change.


| 7I76EU | Input | Function | Was | Sheet |
|---|---|---|---|---|
| TB6:1 | INPUT0 | X reference switch `+1DU1 -S1` | -A2-X113 (I1) | p20 |
| TB6:2 | INPUT1 | X sync Bero `+1DU1 -B1` (SYXS), pull-up -R20 | -A2-X114:3 | p20 |
| TB6:3 | INPUT2 | Z reference switch | -A2-X117 (I3) | p22 |
| TB6:4 | INPUT3 | Z sync Bero, pull-up -R21 | -A2-X118:3 | p22 |
| TB6:5 | INPUT4 | E-stop chain OK (K1/K2 contacts) | -A2-X111:1 | p16 |
| TB6:6 | INPUT5 | door switch -S3 13/14 | -A2-X111:3 | p16 |
| TB6:7 | INPUT6 | gear cover chain after -S2 (X2:7) | -A2-X111:4 | p16 |
| TB6:8 | INPUT7 | E-stop -S1 aux 11/12 | -A2-X110:1 | p16 |
| TB6:9 | INPUT8 | turret STROBE via -A11 K1 | -A3 E0.0 X213:1 | p23 |
| TB6:10 | INPUT9 | turret SYNC via -A11 K2 | -A3 E0.1 X213:2 | p23 |
| TB6:11 | INPUT10 | main drive NI (X1:9) via -A11 K3 **— direction to verify** | -A2-X107:9 | p18 |
| TB6:12 | INPUT11 | main drive IA MD (X1:11) via -A11 K4 **— direction to verify** | -A2-X107:11 | p18 |
| TB6:13–16, TB5:1–16 | INPUT12–31 | spare | | |

Sensor supply (24VDC / GND for references and Beros, formerly from -A2 X113/X114/X117/X118): from the
24VDC field bus behind `-F1` and field GND. Turret encoder +5V/GND (formerly -A3 X260 +5VA/GNDA): from
7I76EU TB2:6 +5VP and TB2:7 GND.

## Field outputs (TB6 OUTPUT0–7, TB5 OUTPUT8–15; per-output mode sourcing/sinking/push-pull, 500 mA)

| 7I76EU | Output | Mode | Function | Was | Sheet |
|---|---|---|---|---|---|
| TB6:17 | OUTPUT0 | sourcing 24 V | turret motor forward → `=1DD1.U1 -A1-X3`:6 (relay A1) | -A3 A0.2 X241:3 | p23 |
| TB6:18 | OUTPUT1 | sinking + `-R10` 2k2 to +5VP | axis enable E-Achse → X201:16 **verify** | -A2-X104:16 | p22 |
| TB6:19 | OUTPUT2 | sinking + `-R11` 2k2 to +5VP | SR X → X201:1 **verify** | -A2-X104:1 | p20 |
| TB6:20 | OUTPUT3 | sinking + `-R12` 2k2 to +5VP | SR Z → X201:6 **verify** | -A2-X104:6 | p22 |
| TB6:21 | OUTPUT4 | sinking + `-R13` 2k2 to +5VP | E/AMD (main drive enable) → X1:1 **verify** | -A2-X107:1 | p18 |
| TB6:22 | OUTPUT5 | sinking + `-R14` 2k2 to +5VP | E/AMD-NEG → X1:2 (driven inverted in HAL) | -A2-X107:2 | p18 |
| TB6:23 | OUTPUT6 | sinking + `-R15` 2k2 to +5VP | SR M → X1:13 **verify** | -A2-X107:13 | p18 |
| TB6:24 | OUTPUT7 | sinking + `-R16` 2k2 to +5VP | SR M-NEG → X1:14 (inverted in HAL) **verify** | -A2-X107:14 | p18 |
| TB5:17–24 | OUTPUT8–15 | | spare | | |

### 5 V logic outputs
EMCO's SR/E-Achse/E-AMD lines are 5 V logic. A 7I76EU output in **sinking** mode with a 2.2 kΩ pull-up
to +5VP (TB2:6/12/18/24 or TB3:6/12/20) gives a 0/5 V signal; this needs field GND = logic GND (true here,
single 24 V supply). Never use sourcing/push-pull on these (it would put 24 V on 5 V logic).

## "Verify" items (draw a note on each affected sheet)
1. SR X / SR Z / E-Achse / SR M / E-AMD: signal direction and active level were never documented; the
   original board drove X104/X107 with 26LS31 line drivers (outputs), so they are treated as outputs.
   Meter against a running original controller before connecting.
2. NI and IA MD from the main drive: treated as drive → control status signals (inputs).
3. Polarity of every differential pair (+/−) to be checked with a scope.
