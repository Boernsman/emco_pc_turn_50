# LinuxCNC configuration – EMCO PC Turn 50 with Mesa 7I76EU

Matches the wiring in `EMCO_PC_Turn_50_V2_Mesa7I76EU.qet` and `build/MESA_7I76EU_SIGNALMAP.md`.
LinuxCNC **2.9.1 or newer** (first version with 7I76EU support). The card shows up as board
`7i76e`, so every HAL name starts with `hm2_7i76e.0.` — checked against a real 7I76EU
`halcmd show all hm2` dump, including the 7I76EU-only parameters `output_source`, `output_sink`, `spinmode`.

| File | Content |
|---|---|
| `emco_pc_turn50_7i76eu.ini` | machine: X radius 0..48 mm, Z −228..0 mm, lathe display, 7I76EU at 192.168.1.121 |
| `emco_pc_turn50_7i76eu.hal` | hostmot2/hm2_eth, stepgens X/Z/spindle, encoder, E-stop monitoring, output modes |
| `turret.hal` + `emco_turret.comp` | tool turret sequencing (realtime component) |
| `panel.xml` + `postgui.hal` | pyVCP status panel: E-stop chain, door, limits, references, turret, spindle; spindle belt selector |
| `sim.ini`, `sim.hal`, `sim_turret.hal`, `emco_turret_sim.comp` | simulation without the card: same machine values, simulated turret decoder and spindle |
| `tool.tbl` | 6 turret stations |
| `setup.sh` | PC setup: packages, network port, card check, config install |

## Install

On the LinuxCNC PC (LinuxCNC 2.9.1+ ISO, Debian 12), with the 7I76EU powered and cabled to its own network port:

```sh
git clone https://github.com/Boernsman/emco_pc_turn_50.git
cd emco_pc_turn_50/linuxcnc/emco_pc_turn50_7i76eu
ip -br link                      # find the port the 7I76EU is plugged into
./setup.sh --iface enp3s0        # your interface name; --dry-run shows what it would do
```

`setup.sh` checks the LinuxCNC version, installs `mesaflash` and `linuxcnc-uspace-dev`, gives the port
192.168.1.100/24 (NetworkManager connection `mesa-7i76eu`, no gateway, interrupt coalescing off), pings the card
and reads its firmware, copies this config to `~/linuxcnc/configs/emco_pc_turn50_7i76eu` and compiles the turret
component. It asks before touching an existing connection or config. Then:

```sh
latency-histogram --nobase --sbinterval 25000      # 10 min; worst case far below the 1 ms servo period
linuxcnc ~/linuxcnc/configs/emco_pc_turn50_7i76eu/emco_pc_turn50_7i76eu.ini   # bench start, machine NOT connected
```

The firmware check should show 5 step generators, 1 encoder and 1 smart-serial channel; otherwise flash the
standard image from Mesa's `7i76eu.zip` (`mesaflash --device 7i76eu --addr 192.168.1.121 --write <file>.bin`).

## Simulation

`linuxcnc ~/linuxcnc/configs/emco_pc_turn50_7i76eu/sim.ini` runs the same machine configuration without the
7I76EU: axes and spindle are simulated, homing happens in place, all safety inputs read "OK", and the real
turret component drives a simulated decoder (one STROBE per station, SYNC at station 1). Use it to try the GUI,
the status panel, the belt selector and `T`/`M6` tool changes before the card arrives.

## Spindle belt steps

The FRC main drive is speed-controlled by its CLK frequency, so the pulses per spindle revolution depend on the
belt step. Select the fitted belt on the status panel (belt 1 after start-up); `[SPINDLE_0]BELT1/2/3_SCALE`
hold the CLK pulses per spindle revolution for each step (placeholders, measure with a tachometer).

## Limit switches

New NC end-of-travel switches, both ends of an axis in series: X on INPUT12, Z on INPUT13 (high = OK). LinuxCNC
stops the axis when the chain opens; a broken wire looks like a tripped switch.

## Signal summary (7I76EU → machine)

| 7I76EU | HAL | Machine |
|---|---|---|
| TB2 STEP0/DIR0 | stepgen.00 | X stepper board X201 CK X / DIR X (differential) |
| TB2 STEP1/DIR1 | stepgen.01 | Z X201 CK Z / DIR Z |
| TB2 STEP2/DIR2 | stepgen.02 (velocity mode) × belt scale (mux-belt, mult-spindle-clk) | main drive FRC CLK MD / DIR MD |
| TB3 ENCA+/IDX+ | encoder.00 (counter mode) | spindle encoder STROBE / SYNC |
| INPUT0 / 2 | joint.0/1.home-sw-in | X / Z reference switch |
| INPUT1 / 3 | x/z-sync-bero (unused) | sync Beros (NPN, pull-ups -R20/-R21) |
| INPUT4 | iocontrol.0.emc-enable-in | E-stop chain OK (K1/K2) – monitored only |
| INPUT5/6/7 | door-closed, gearcover-closed, estop-s1-aux | status |
| INPUT8/9 | emco-turret.0.strobe/sync | turret decoder via optocoupler -A11 |
| INPUT10/11 | drive-ni, drive-ia-md | main drive status via -A11 |
| INPUT12/13 | joint.0/1 pos/neg-lim-sw-in (via input-NN-not) | X / Z end-of-travel switches (NC chains) |
| OUTPUT8 (sourcing) | iocontrol.0.coolant-flood (M8/M9) | coolant pump relay -K10 |
| OUTPUT10 (sourcing) | panel button "Licht / light" | 24 V LED strip -E1 (max. 400 mA) |
| TB3 ENCB+ | encoder.00 count direction | jumper from DIR2+ (spindle direction) |
| OUTPUT0 (sourcing) | emco-turret.0.fwd | turret relay (motor forward) |
| OUTPUT1 (sinking + pull-up) | drives-enable | E-Achse X201:16 |
| OUTPUT2/3 | fixed | SR X / SR Z |
| OUTPUT4/5 | spindle-on / inverted | E/AMD / E/AMD-NEG |
| OUTPUT6/7 | fixed | SR M / SR M-NEG |

## VERIFY before connecting anything

These came from 30-year-old drawings with undocumented signal semantics. Do them in order:

1. **Meter X201 (stepper board) and X1 (main drive) against a still-running original controller** if
   possible: direction and active level of SR X, SR Z, E-Achse, E/AMD, SR M, NI, IA MD; polarity of
   every CK/DIR/CLK pair; the X201 GND pin (not shown in the scans). Adjust `output-NN-invert` and the fixed
   `setp output-02/03/06/07` values in the HAL file.
2. **Bench test** the 7I76EU alone: ping, `--readhmid`, LinuxCNC starts, scope STEP/DIR pairs, toggle every
   output with `halcmd setp` and measure 0/5 V on the pull-up lines (sinking outputs only!).
3. **Inputs**: toggle every switch and Bero by hand and watch `halshow`. The Beros are NPN (original parts list:
   Balluff BES 516-343-E0-X NPN), so -R20/-R21 stay. Confirm the -A11 optocoupler is fast enough for STROBE.
4. **One axis at a time**, low speed, hand on E-stop: direction (`SCALE` sign), then `SCALE` (placeholder
   1000 steps/mm) with a dial indicator over ≥ 40 mm.
5. **Velocity/acceleration**: raise until a stall, back off 30 % — 5-phase steppers lose steps silently.
6. **Homing** direction and the soft limits (X −0.5..48, Z −228..0.5 are placeholders).
7. **Spindle**: `[SPINDLE_0]BELT1/2/3_SCALE` = CLK pulses per spindle revolution for each belt step (measure
   with a tachometer); encoder `ENCODER_SCALE` = STROBE pulses per revolution (negate if revs count down in M3);
   index once per rev; check that revs count down in M4.
8. **Turret**: scope STROBE/SYNC while indexing by hand to confirm the assumption in `emco_turret.comp`
   (one STROBE per station, SYNC at station 1), then `STATIONS`, `LOCK_TIME`, `TIMEOUT`.

The E-stop chain is hardwired (S1/S2/S3 → K1/K2) and must stay that way: LinuxCNC only reads it.
