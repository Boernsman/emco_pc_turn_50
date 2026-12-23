# p26 V2 – Klemmenplan / terminal-strip (V2 Mesa 7I76EU), Blatt 3  (=KLEMME +1DL1, indexrev B)

`gen.py` (V1 copy with V2 data) + `form.py` (unchanged copy of the shared V1 form) → `ops.json`
(412 ops, all succeed). `./run.sh` regenerates, runs qet_edit and exports png/.
Same form, layout, jumpers and Querverweis column as V1 (cross-refs kept as in V1).

Changed entries (V1 → V2):
| Row / Kl. | Column | V1                     | V2                                   |
|-----------|--------|------------------------|--------------------------------------|
| 16 / 6    | nach   | =1DA0.M1-A2-X100:2     | =1DA0.M1-A10-TB3:23 (logic GND)      |
| 18 / 6    | nach   | =1DA0.M1-A3-X225:4     | =1DA0.M1-A10-TB1:6 (field GND)       |
| 19 / 7    | von    | =1DA0.M1-A2-X111:4     | =1DA0.M1-A10-TB6:7 (INPUT6)          |
| 25 / 10   | von    | =1DA0.M1-A2-X111:1     | =1DA0.M1-A10-TB6:6 (INPUT5, door)    |
| 26 / 11   | von    | =1DA0.M1-A2-X110:1     | =1DA0.M1-A10-TB6:8 (INPUT7)          |
| 11 / 4    | nach   | =1DA0.M1-A2-X111:2     | (empty – no V2 equivalent)           |
| 14 / 5    | nach   | =1DA0.M1-A2-X118:2     | (empty – no V2 equivalent)           |
| 27 / 12   | von/nach | (free)               | =1DA0.M1-A10-TB5:19 (OUTPUT10) → =1DA0.E1-E1:+ , Querverweis =1DA0.E1/1 |
| 28 / 13   | von/nach | (free)               | GND (=1DA0.M1/1) → =1DA0.E1-E1:- , Querverweis =1DA0.E1/1 |
| 6 / 3     | nach   | =1DA0.M1-F3:1          | (empty – -F3 now fed from -G10)      |
| 8 / 3     | nach   | =1DA0.M1--F1:1         | (empty – -F1 now fed from -G10)      |

Power revision (map Power section): the X2 24 V bus is unregulated (up to ~31 V), so the regulated supply
=1DA0.M1 -G10 (net 24VDC-F) feeds -F1 (→ TB1 VFIELD) and -F3 (→ TB3 logic); their X2:3 feeds are cleared,
Bemerkung "V2: -F1/-F3 aus -G10 (24VDC-F) / fed from -G10". -G10 V- lands on X2:6 (GND); terminal 6 has no
free row, so this is stated in the Bemerkung block note only.
Unchanged on purpose: -F2:1 feed (spare), stepper board =1DC0.M1-A1-X101:3,
all =1DA0.R1 / =1DA0.C1 / =1DB1 / =1DD1 entries. There were no -A5 entries on this strip.
Remarks per changed row and a V2 note are written in the Bemerkung column.

Entries without V2 equivalent (left empty):
- Kl. 4 → -A2-X111:2: GND pin of the axis-controller E-stop monitor plug. 7I76EU field inputs are
  referenced internally to field GND (TB1), so no separate wire is needed. (Optionally a second field
  GND wire to -A10-TB1:7 – not drawn, not in the map.)
- Kl. 5 → -A2-X118:2: GND of the Z sync Bero connector on the axis controller. Per the map the sensor
  GND now comes from the field GND bus directly; the Bero target designation belongs on p22 V2.

Conflict (marked "PRÜFEN / VERIFY" on the sheet):
- Kl. 10 (-S3:14, door switch): the V1 terminal plan p26 says von =1DA0.M1-A2-X111:1, but the V1
  E-stop circuit p16 shows -S3:13/14 → X2:10 → -A2-X111:3, with -K1/-K2 on X111:1. The map assigns
  TB6:5 INPUT4 = E-stop chain OK (was X111:1) and TB6:6 INPUT5 = door switch -S3 13/14 (was X111:3).
  V2 follows the signal (door switch) → -A10-TB6:6, not the literal X111:1 → TB6:5 substitution.

Interior lighting (map "Interior lighting"): X2:12/13 feed the LED strip =1DA0.E1 -E1, Bemerkung
"V2: LED-Beleuchtung / LED lighting". The Bemerkung block note now starts at row 29 (blank lines removed).
