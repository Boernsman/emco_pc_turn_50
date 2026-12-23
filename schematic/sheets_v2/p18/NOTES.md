# p18 V2 – HAUPTANTRIEB STEUERUNG / MAIN DRIVE CONTROLLE (V2 Mesa 7I76EU), =1DB1.M1 +1DL1, indexrev B

Generator: `gen.py` (from schematic/sheets/p18/gen.py); `run.sh` → ops.json (322 ops, all succeed; see follow-up below), test.qet, png/.
qet_layout_check score 86, no fixes; 6 wire_through_symbol/2 overlaps are the 40 px pin.elmt bounding boxes of the closely spaced -A11 pins (visually clean) plus the shield ellipse; remaining: 3 wire_through_symbol = cable-shield ellipse across K3040
cores (on purpose, as V1), 7 label_on_wire = small TBx:nn pin labels next to the 40 px spaced wires.
No new custom elements: pin.elmt, p18_* (encoder, shield, dot, xref_left, pin_corner), p23_corner;
resistors: common://10_electric/10_allpole/395_electronics_semiconductors/01_resistors/resistance.elmt.

Unchanged: FRC =.U1 -A1 (Y4A 400 000, X4, X1), GND/HA references, encoder +1DU1 -B1-X20, cable K1030/K3040.
-A1 box widened to x=620 and X1 pins re-spaced to make room for the pull-ups; encoder moved right (x=850).

-A1-X1 -> =1DA0.M1 -A10 (replaces -A2-X107):
 X1:1 E/AMD      <- TB6:21 OUTPUT4 (sinking) + -R13 2k2 to +5VP TB2:18
 X1:2 E/AMD-NEG  <- TB6:22 OUTPUT5 (sinking) + -R14 2k2 to +5VP TB2:18
 X1:3/4 DIR MD/-NEG <- TB2:17 DIR2+ / TB2:16 DIR2-
 X1:7/8 CLK MD/-NEG <- TB2:15 STEP2+ / TB2:14 STEP2-
 X1:9 NI -> -A11 K3 IN+ ; -A11 OUT3 -> TB6:11 INPUT10
 X1:11 IA MD -> -A11 K4 IN+ ; -A11 OUT4 -> TB6:12 INPUT11;  X1:10 NI-NEG n.c.
 -A11 (=1DA0.M1, 4-ch optocoupler 5 V in / 24 V PNP out, dash-dot box): IN- to 5 V logic GND (dot on X1:12-TB2:13);
 output side +24V / 0V pins with cross-ref text =1DA0.M1/1; text "K1,K2: =1DD1.H1/1" (turret channels).
 (7I76EU inputs switch at 60 % of VFIELD = 14.4 V, manual p.19 -> 5 V signals need the converter.)
 X1:12 GND - TB2:13 GND
 X1:13 SR M      <- TB6:23 OUTPUT6 + -R15 2k2 to +5VP TB2:24
 X1:14 SR M-NEG  <- TB6:24 OUTPUT7 + -R16 2k2 to +5VP TB2:24
-B1-X20 -> TB3 (replaces -A2-X109): X20:1 GND -> TB3:9, X20:2 5VDC br -> TB3:12 +5VP,
 X20:4 STROBE ws -> TB3:7 ENCA+, X20:5 SYNC gn -> TB3:13 IDX+; shield cy tied to GND at the 7I76EU end;
 TB3:8/10/11/14 n.c.
Texts: TB4 spindle analog not used (FRC clock controlled); outputs sinking only; -NEG lines inverted in HAL;
PRÜFEN/VERIFY 1 (E/AMD, SR M direction/level), 2 (NI, IA MD direction/level), 3 (diff-pair polarity),
as a note block at the top plus tags at the affected X1 pins.

Assumptions / open points:
- Encoder: X20:1 = GND (with shield) -> TB3:9, X20:2 = 5VDC br -> TB3:12 (confirmed, map fixed).
- VERIFY 2 now: direction of NI / IA MD and the opto switching frequency.
- -A11 output supply pins (+24V, 0V) are not wired on this sheet; their source is given as text =1DA0.M1/1.
- -A10 cross refs on the board: =1DA0.M1/1 (power) and =1DA0.R1/1.4 (E-stop sheet, kept from V1 -A2).

Follow-up (map rev: power / encoder / ribbon breakouts) — ops.json now 322 ops, all succeed:
- Jumper TB2:17 DIR2+ -> new pin TB3:10 ENCB+ (dot on the DIR MD wire, wire at y=600 crossing the other
  signal wires to TB3:10 at x=860); text "Brücke/jumper ... Zählrichtung / count direction (counter mode)"; TB3:10
  removed from the n.c. list (now TB3:8/11/14).
- -X107 IDC14 breakout: no room for a strip between X1 and -A11/pull-ups, so drawn as designation on the K1030
  marker ("K1030 / =1DA0.M1 -X107") plus DE/EN note in the top block (1:1, 7I76EU wires land on -X107,
  connector type PRÜFEN / VERIFY).
- -A11 supply text now "24VDC-F/=1DA0.M1/1" (regulated -G10). Encoder supply unchanged (TB3:12 +5VP).
