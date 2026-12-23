# p16 V2 – NOT-AUS KREIS / EMERGENCY OFF CIRCUIT (V2 Mesa 7I76EU), =1DA0.R1 +1DL1, indexrev B

Generator: `gen.py` (copy of schematic/sheets/p16/src/p16.py + `common.py`); `run.sh` → ops.json (244 ops, all succeed),
test.qet, png/. qet_layout_check score 89, no fixes (same label_on_wire / misaligned_branch infos as V1).
No new custom elements (uses p16_node/p16_socket/p16_contact_no/p16_diode_up/p16_ctable, pin.elmt, xref.elmt).

Changes vs V1:
- E-stop chain -S1/-S2/-S3 -> -K1/-K2 unchanged (all elements, wires, X2 terminals, K3000/K3010/K3020).
- Board =.M1 -A2 (Y4A 012 000, X111/X110) replaced by dash-dot box =1DA0.M1 -A10 "Mesa 7I76EU":
  X111:4 -> TB6:7 INPUT6 (after -S2, X2:7); X111:3 -> TB6:6 INPUT5 (-S3 13/14);
  X111:1 -> TB6:5 INPUT4 (-K1/-K2 contacts); X110:1 -> TB6:8 INPUT7 (-S1 11/12).
- TB1:6-8 field GND drawn as pin TB1:6 + cross-reference GND/=1DA0.M1/1.
- Board cross refs: =1DA0.M1/1 (power sheet) and =1DB1.M1/1.1 (main drive control, kept from V1).
- Note (DE/EN): chain hardwired, LinuxCNC only monitors it (estop input), never switches it.
- Legend item 5: Axiscontroller -> Mesa 7I76EU.
- No "verify" items of the signal map apply to this sheet.
- Follow-up: PRÜFEN / VERIFY note (DE/EN): INPUT4-7 see the unregulated X2 bus; measure at idle with high mains,
  above 28 V feed the chain (24VDC1) from 24VDC-F (-G10). ops.json now 246 ops, all succeed.
