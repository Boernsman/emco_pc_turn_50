# p13 V2: KOMMUNIKATION RS485 / COMMUNICATION RS485 (V2 Mesa 7I76EU), Blatt 2, index B

gen.py (derived from schematic/sheets/p13/gen.py) writes ops.json; run.sh regenerates ops.json, test.qet, png/.
175 ops, all succeed. qet_layout_check score 100, no findings above "info".

Content (per schematic/MESA_7I76EU_SIGNALMAP.md, "Host link" and jumpers):
- +1DP1 -PC1 LinuxCNC PC (dashed box), dedicated NIC 10.10.10.100/24, driver hm2_eth, board_ip=10.10.10.10.
- -W1 CAT5e between the PC RJ45 and the -A10 RJ45 host port, drawn as 8 straight wires 1:1 with
  EIA/TIA-568B colours (assumption: standard 1:1 patch cable; the map only says "CAT5e").
- =1DA0.M1 -A10 Mesa 7I76EU (dash-dot box): IP 10.10.10.10 from EEPROM (W13 down, W14 up; own subnet, no collision with a 192.168.1.x network).
- TB3:15 GND, 16 RX+, 17 RX-, 18 TX+, 19 TX-, 20 +5VP (RS-422) drawn as unwired pins, marked
  "frei / spare, SSERIAL expansion, e.g. 7I84".
- Jumper table: W1 left, W5 up, W6 left, W7 up, W11/W12/W16 left (single-ended), W13 down, W14 up.
- The V1 content (RS485 card, -X300, K1000/K1010/K1020, termination resistors) is removed; a note says so.

Title: kept as required ("KOMMUNIKATION RS485 / COMMUNICATION RS485" + " (V2 Mesa 7I76EU)"), although the
sheet no longer shows RS485.
Custom elements: none new. Reused: p13_hpin.elmt.
No "verify" item of the signal map concerns this sheet.
