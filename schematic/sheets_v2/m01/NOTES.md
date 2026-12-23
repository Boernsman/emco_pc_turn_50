# m01 — MESA 7I76EU ANSCHLUSSBELEGUNG / TERMINAL ASSIGNMENT (V2, =1DA0.M1 +1DL1, Blatt 4, Index B)

- `make_elements.py` writes/installs `v2m01_row.elmt` (one table row, 380×12, four 7-pt dynamic texts:
  label = pin, function = Mesa signal, comment = machine signal, description = sheet ref).
  `gen.py` writes ops.json (656 ops); `run.sh` = gen + qet_edit + PNG export.
- Every row is an element, so the texts stay editable (Element properties → info). Tables: TB2, TB3 (col 1),
  TB6, TB5 (col 2), TB1, TB4, host/other connectors, jumpers, verify notes (col 3), inside a dash-dot box.
- Sheet references are sheet level (`=1DC1.M1/1` etc.), no column, because the V2 sheets were drawn in parallel.
- Machine side: X201 = =1DC0.M1 -A1, X1 = =1DB1.U1 -A1 (FRC), X3 = =1DD1.U1 -A1, X20 = +1DU1 -B1 (legend on sheet).
- Verify markers V1–V5 in the rows, explained in the note block (V1 5 V outputs, V2 NI/IA MD direction,
  V3 diff. polarity, V4 NPN Beros with -R20/-R21, V5 -A11 optocoupler / strobe rate).
- +5VP pull-up pins follow the parallel V2 sheets (p18: TB2:18 -R13/-R14, TB2:24 -R15/-R16;
  p20/p22: TB2:6 -R11, TB2:12 -R12, TB2:24 -R10). The map only says "TB2:6/12/18/24 or TB3:6/12/20".
  TB2:6 thus also carries the turret encoder +5V, and TB2:24 three pull-ups (two wires per 3.5 mm screw terminal
  at most is advisable — check).
- Jumper W2/W10 position not given in the map (P1/P3 unused) → "beliebig / any".
- Spindle encoder pins per updated map: X20:1 GND (+ shield), X20:2 5VDC.
- Update: TB1 VFIELD / TB3:21-22 fed from 24VDC-F (regulated -G10) via -F1/-F3; TB3:10 ENCB+ jumper from TB2:17;
  TB6:13/14 = X/Z end-of-travel; legend lists -G10 and breakouts -X104 (IDC16, K1040) / -X107 (IDC14, K1030);
  note V6 (E-stop inputs from unregulated X2 bus, <= 28 V).
