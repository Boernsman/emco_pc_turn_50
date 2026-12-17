# Bill of materials – Mesa 7I76EU retrofit

Parts the retrofit **adds** to the EMCO PC Turn 50. Everything else (transformer, rectifier, stepper boards,
main drive, turret board, motors, sensors, E-stop chain) stays. Designations as in
`EMCO_PC_Turn_50_V2_Mesa7I76EU.qet` and `build/MESA_7I76EU_SIGNALMAP.md`.

Where a part number is given it is an example that meets the requirement; check the current datasheet before
ordering. Requirements in the last column are the binding part.

## Control

| Qty | Designation | Part | Requirement / note |
|---|---|---|---|
| 1 | `=1DA0.M1 -A10` | Mesa 7I76EU | Ethernet step/dir + I/O card. LinuxCNC 2.9.1+ |
| 1 | `=1DA0.M1 -G10` | 24 V DC DIN-rail power supply, e.g. Mean Well HDR-60-24 | regulated 24 V, ≥ 1.5 A; 230 VAC input. Feeds 7I76EU field + logic power, -A11, sensors |
| 1 | `=1DA0.M1 -F10` | fuse 1 AT 5×20 mm + DIN-rail fuse terminal | 230 VAC input of -G10 |
| 1 | `=1DA0.M1 -A11` | 4-channel optocoupler interface, DIN rail | input 5 V DC (TTL, ≤ 10 mA per channel), output 24 V **PNP/sourcing**, switching frequency ≥ 1 kHz (check against the turret STROBE rate, VERIFY). Four single-channel modules work too |
| 7 | `-R10`…`-R16` | resistor 2.2 kΩ, 0.25 W | 5 V pull-ups of the sinking outputs OUTPUT1–7 (on a DIN-rail component terminal or a small strip board) |
| 2 | `-R20`, `-R21` | resistor 2.2 kΩ, 0.5 W | pull-ups of the sync Beros to 24VDC-F (Balluff BES 516-343-E0-X, NPN per the original parts list) |
| 1 | `=1DA0.M1 -X104` | IDC16 ribbon-to-screw-terminal DIN-rail module, e.g. Phoenix Contact FLKM 16 type | stepper-board ribbon K1040 (2 × 8, 2.54 mm) |
| 1 | `=1DA0.M1 -X107` | IDC14 ribbon-to-screw-terminal DIN-rail module, e.g. Phoenix Contact FLKM 14 type | main-drive ribbon K1030. **Check the connector on the main drive X1 first** (VERIFY) |
| 1 | `-W1` | CAT5e patch cable, shielded | PC ↔ 7I76EU, length as needed |

## Coolant and lighting

| Qty | Designation | Part | Requirement / note |
|---|---|---|---|
| 1 | `=1DA0.E1 -M3` | coolant pump 230 VAC 1~ | user supplied; tank, hose, nozzle |
| 1 | `=1DA0.E1 -K10` | interface relay, 24 VDC coil, NO contact ≥ 6 A / 250 VAC, DIN rail (e.g. Finder 38.51 type) | coil on 7I76EU OUTPUT8 (sourcing) |
| 1 | `=1DA0.E1 -F11` | motor protection switch, setting range around the pump's rated current (or a fuse sized for the pump) | in L ahead of -K10 |
| 2 | `=1DA0.C1-X1:7, :8` | feed-through terminals (L, N) | pump connection |
| 1 | `=1+1DL1-PE:6` | PE terminal | pump PE |
| 1 | `=1DA0.E1 -E1` | 24 V LED strip, max. 400 mA (≈ 9.6 W) | driven directly from OUTPUT10; more current → add a relay like -K10 |

## Machine (new)

| Qty | Designation | Part | Requirement / note |
|---|---|---|---|
| 2 | `+1DU1 -S10`, `-S11` | limit switch, NC contact, 24 V DC | X end-of-travel, wired in series to INPUT12. Position and brackets to be made on the machine |
| 2 | `+1DU1 -S12`, `-S13` | limit switch, NC contact, 24 V DC | Z end-of-travel, wired in series to INPUT13 |
| – | – | cable 2 × 0.25 mm², drag-chain suitable | limit switches → cabinet, two cables |

## PC

| Qty | Part | Requirement / note |
|---|---|---|
| 1 | x86-64 PC | runs the LinuxCNC 2.9.x ISO (Debian 13 Trixie, PREEMPT_RT; Debian 12 installs work too); good latency (test with `latency-histogram`) |
| 1 | network interface for the 7I76EU | dedicated port, Intel chipset preferred (i210 / i350 / e1000e). A PCIe Intel card if the onboard port is Realtek |

## Mounting plate and cover (3D printed, `cad/`)

| Qty | Part | Note |
|---|---|---|
| 1 | `mesa_7i76eu_plate.stl` | PETG or ABS/ASA (cabinet heat) |
| 1 | `mesa_7i76eu_cover.stl` | print upside down |
| 14 | heat-set insert M3, short (e.g. 5.7 mm), for Ø 4.0 mm holes | 10 board standoffs + 4 cover pillars |
| 10 | screw M3 × 6, button or pan head | board |
| 4 | screw M3 × 8 | cover |
| 4 | screw M5 + washer | plate → cabinet (Ø 5.5 mm holes) |

## Wiring sundries

Wire 0.5 mm² (signals) and 0.75 mm² (24 V), wire ferrules, labels, DIN rail, a few spare feed-through terminals,
16- and 14-way ribbon cable with IDC sockets if the original ribbons do not reach the breakouts.
