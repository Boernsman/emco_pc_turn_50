# p17 – HAUPTANTRIEB LEISTUNG / MAIN DRIVE POWER (=1DB1.D1 +1DL1)

ops.json: 172 ops, all succeed against schematic/empty.qet. qet_layout_check score 96, no fixes suggested
(2 crossings are in the original: N1 crosses the X1:3 drop).
Generator: ../p16/src/p17.py.

Custom elements: p17_pe_rail.elmt (PE rail, wire leaves at the bottom), p17_motor.elmt (3~ motor, terminals
U1 V1 W1 PE with housing-earth arc). Also uses p16_node.elmt, p16_socket.elmt (rotated 180 for -A1-X2), p16_contact_no.elmt.
Standard: pojistka1p.elmt for -F1 / -F2 (on-board fuses, not wired).

Uncertain readings:
- Author printed "Schorghofer" in this title block (umlaut probably lost in the scan); entered as "Schörghofer" like the other sheets.
- The dashed line inside -A1 from X3:1 (PE) to X2:1 is drawn as a dashed shape (board-internal PE connection), not as a conductor.
- Fuse ratings read as "100mAT" (-F1) and "4AFF" (-F2).
- Relay contacts =1DA0.R1-K1 / -K2: pins 3-4 (L path) and 5-6 (N path), cross-references /1.2 and /1.3.
- Cable 3030 drawn as slash line + text across the four motor wires.
- Motor data: 0,37kW, 220/380V, 1370U/min, Schutzart IP54 (also in -M1 comment).
