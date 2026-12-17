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
`-A11` = 4-channel optocoupler level converter 5 V → 24 V (see field inputs);
`-G10` = regulated 24 VDC DIN-rail power supply (e.g. Mean Well HDR-60-24), `-F10` its 230 VAC input fuse;
`-X104` = IDC16 ribbon breakout (DIN rail) for cable K1040 to the stepper board X201;
`-X107` = IDC14 ribbon breakout (DIN rail) for cable K1030 to the main drive X1 (connector type: VERIFY);
`=1DA0.E1 -K10/-F11/-M3` = coolant pump relay, protection and pump (see Coolant pump);
`=1DA0.E1 -E1` = 24 V LED strip, interior lighting (see Interior lighting);
`+1DU1 -S10/-S11` = new X end-of-travel switches, `+1DU1 -S12/-S13` = new Z end-of-travel switches (NC).

## Power (sheet p12 V2)

**Why a separate supply:** the machine's "24 VDC" bus (`=.M1 -X2`) is the 18 VAC secondary of -T1, rectified
(-A2) and smoothed (-C1, 15000 µF), unregulated. Unloaded, with high mains, it can reach ≈ 26–31 V, above the
7I76EU maximum of 28 V on VFIELD and on the logic input. The 7I76EU, -A11 and all sensors that feed 7I76EU inputs
are therefore powered from a regulated 24 V supply `-G10`.

| Item | Connection |
|---|---|
| `-F10` 1 AT | 230 VAC (L after key switch -S2, cross-ref `230VAC/=1DA0.C1/1.5`) → -G10 L |
| `-G10` N / PE | `N/=1DA0.C1/1.5`, PE rail |
| `-G10` V+ | net **`24VDC-F`** (field 24 V, regulated) |
| `-G10` V− | machine GND (`=.M1 -X2` GND bus, X2:6) – common GND is required for the 5 V pull-up outputs |
| TB1:1–4 VFIELD | `24VDC-F` via `-F1` 2,5AT (no switch/relay contact, manual p.13) |
| TB3:21/22 UNREG LOGIC PWR+ | `24VDC-F` via `-F3` 2,5AT |
| TB1:6–8, TB3:23/24 GND | GND bus |
| TB1:5 VIN | not wired, W1 left (VIN = VFIELD) |
| frame ground blade | PE rail |
| `-F2` 2,5AT | spare |
| -A11 supply, reference switches, sync Beros + pull-ups, limit switches | `24VDC-F` / GND (cross-ref `24VDC-F/=1DA0.M1/1`) |

-F1/-F3 are no longer fed from the X2 24 V bus. The rest of the machine (stepper boards, turret motor, E-stop chain)
stays on the original X2 bus.

**VERIFY:** the E-stop chain signals on INPUT4–7 (sheet E-stop) come from the unregulated X2 bus. Measure the
bus at idle with high mains; if it exceeds 28 V, feed the chain's 24VDC1 from `24VDC-F` instead (one wire at X2:1).

## Host link (sheet p13 V2)

`+1DP1 -PC1` LinuxCNC PC, dedicated NIC 10.10.10.100/24 → `-W1` CAT5e → `-A10` RJ45. Driver `hm2_eth`,
board IP 10.10.10.10 (W13 down, W14 up = IP from EEPROM, as shipped; own subnet so that it cannot collide
with a 192.168.1.x shop network). RS-422 TB3:15–20 free (spare for sserial expansion, e.g. 7I84).

## Ribbon breakouts

The stepper board receives K1040 on its 16-pin ribbon header X201 and the main drive receives K1030 on X1. The
7I76EU has screw terminals, so each cable ends on a DIN-rail IDC breakout (`-X104`, `-X107`) wired 1:1 to the
original pin numbers; the 7I76EU wires land on the breakout's screw terminals. Pin lists: `docs/CABLES.md`.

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
| TB3:10 ENCB+ | jumper from TB2:17 DIR2+ – counter mode: B = count direction, so `spindle.0.revs` counts down in M4 (threading in reverse) |
| TB3:8/11/14 | not connected (single-ended) |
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
| TB6:13 | INPUT12 | X end-of-travel, -S10 + -S11 NC in series from 24VDC-F (high = OK) | new | p20 |
| TB6:14 | INPUT13 | Z end-of-travel, -S12 + -S13 NC in series from 24VDC-F (high = OK) | new | p22 |
| TB6:15–16, TB5:1–16 | INPUT14–31 | spare | | |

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
| TB5:17 | OUTPUT8 | sourcing 24 V | coolant pump relay `=1DA0.E1 -K10` coil A1 (A2 → GND); M8 on / M9 off | new | p15 |
| TB5:18 | OUTPUT9 | | spare, reserved for mist (M7) | | |
| TB5:19 | OUTPUT10 | sourcing 24 V | interior LED strip `=1DA0.E1 -E1` (24 V, ≤ 400 mA) via `=1DA0.M1-X2:12`, return X2:13 → GND; screen button "Light" | new | p15 |
| TB5:20–24 | OUTPUT11–15 | | spare | | |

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

## Coolant pump (sheet p15 V2, "Verbraucher 230V")

| Item | Connection |
|---|---|
| `=1DA0.E1 -K10` | interface relay, 24 VDC coil, NO contact ≥ 6 A / 250 VAC (e.g. Finder 38.51 type). Coil A1 ← 7I76EU OUTPUT8 (TB5:17, sourcing), A2 → GND |
| `=1DA0.E1 -F11` | motor protection switch (range to suit the pump's rated current) or fuse, in L |
| `=1DA0.E1 -M3` | coolant pump 230 VAC 1~ (user supplied) |
| L | 230 VAC bus of sheet p15 (after key switch -S2, `230VAC/=.C1/1.5`) → -F11 → -K10 13/14 → `=1DA0.C1-X1:7` → -M3 |
| N | N bus → `=1DA0.C1-X1:8` → -M3 |
| PE | `=1+1DL1-PE` new terminal 6 → -M3 PE |

E-stop: LinuxCNC switches coolant off on E-stop and the 7I76EU watchdog drops OUTPUT8 if the host stops; the
pump is not in the hardwired chain.

## Interior lighting (sheet p15 V2)

| Item | Connection |
|---|---|
| `=1DA0.E1 -E1` | 24 V LED strip, max. 400 mA (≈ 9.6 W, e.g. ≈ 1 m of a 9.6 W/m strip); with more current, switch it through a relay like -K10 |
| + | 7I76EU OUTPUT10 (TB5:19, sourcing, powered from VFIELD = 24VDC-F / -G10) → `=1DA0.M1-X2:12` (free terminal) → -E1 + |
| − | -E1 − → `=1DA0.M1-X2:13` (free terminal) → GND bus |

Switched by LinuxCNC (screen button "Light"); off when LinuxCNC is not running (watchdog).
