# V2 sheet m01: MESA 7I76EU ANSCHLUSSBELEGUNG / TERMINAL ASSIGNMENT  (=1DA0.M1 +1DL1, Blatt 4)
# Source of truth: schematic/MESA_7I76EU_SIGNALMAP.md + reference/mesa/7i76euman.pdf (V1.14, p.8-21).
# Each table row is one custom element (v2m01_row.elmt, made by make_elements.py) whose four
# dynamic texts show label | function | comment | description  =  pin | Mesa signal | machine | sheet.
import json, os
D = os.path.dirname(os.path.abspath(__file__))
F = "$F"
ROW = "custom://emco_pc_turn_50/v2m01_row.elmt"
RH = 12                                   # row height (element height)
ops = [{"op": "add_folio", "id": "F"}]
def o(**k):
    k.setdefault("folio", F); ops.append(k)
for p, v in [("columns", "8"), ("column-width", "150"), ("rows", "5"), ("row-height", "150"),
             ("display-rows", "false")]:
    o(op="set_folio_border", property=p, value=v)
o(op="set_conductor_default", property="displaytext", value="false")
for p, v in [("title", "MESA 7I76EU ANSCHLUSSBELEGUNG / MESA 7I76EU TERMINAL ASSIGNMENT"),
             ("author", "Retrofit V2"), ("plant", "=1DA0.M1"), ("locmach", "+1DL1"), ("folio", "4"),
             ("filename", "A6./PC/ST/D"), ("indexrev", "B")]:
    o(op="set_folio", property=p, value=v)

TX, TY, LH = -4, -2.5, 14                 # 9 pt free text: box offset, line height
nt = [0]
def text(s, x, y):                        # x = left edge of glyphs, y = top of line
    nt[0] += 1
    o(op="add_text", id="t%d" % nt[0], text=s, x=round(x + TX, 1), y=round(y + TY, 1))
ns = [0]
def rect(x1, y1, x2, y2, style=None, width=None):
    ns[0] += 1; sid = "s%d" % ns[0]
    o(op="add_shape", id=sid, shape="rectangle", x1=x1, y1=y1, x2=x2, y2=y2)
    if style: o(op="set_shape", index="$" + sid, property="line-style", value=style)
    if width: o(op="set_shape", index="$" + sid, property="width", value=width)
nr = [0]
def row(x, y, pin, mesa, mach="", ref=""):
    nr[0] += 1; rid = "r%d" % nr[0]
    o(op="add_element", id=rid, path=ROW, x=x, y=y)
    if pin: o(op="set_label", element="$" + rid, label=pin)
    for k, v in (("function", mesa), ("comment", mach), ("description", ref)):
        if v: o(op="set_info", element="$" + rid, key=k, value=v)

SPARE = "frei / spare"
PWR, LINK, IO, ESTOP = "=1DA0.M1/1", "=1DA0.M1/2", "=1DA0.M1/3", "=1DA0.R1/1"
MD, XA, ZA, WZW = "=1DB1.M1/1", "=1DC1.M1/1", "=1DC2.M1/1", "=1DD1.H1/1"
CONS = "=1DA0.E1/1"

def block(x, y, title, rows):
    """Title line, header row and the pin rows; returns the y below the block."""
    text(title, x + 2, y)
    y += 16
    row(x, y, "Pin", "Signal (Mesa)", "Maschine / machine", "Blatt / sheet")
    rect(x, y, x + 380, y + RH * (len(rows) + 1), width="2")
    for i, r in enumerate(rows):
        row(x, y + RH * (i + 1), *r)
    return y + RH * (len(rows) + 1) + 10

# ---------------------------------------------------------------- data
TB2 = [("1", "GND", "X201 Signal-GND", XA), ("2", "STEP0-", "X201:5 CK X/NEG", XA),
       ("3", "STEP0+", "X201:4 CK X", XA), ("4", "DIR0-", "X201:3 DIR X/NEG", XA),
       ("5", "DIR0+", "X201:2 DIR X", XA), ("6", "+5VP", "+5V Drehgeber WZW + Pull-up -R11 *", WZW),
       ("7", "GND", "GND Drehgeberplatine WZW", WZW), ("8", "STEP1-", "X201:10 CK Z/NEG", ZA),
       ("9", "STEP1+", "X201:9 CK Z", ZA), ("10", "DIR1-", "X201:8 DIR Z/NEG", ZA),
       ("11", "DIR1+", "X201:7 DIR Z", ZA), ("12", "+5VP", "Pull-up -R12 (SR Z) *", ZA),
       ("13", "GND", "X1:12 GND", MD), ("14", "STEP2-", "X1:8 CLK MD-NEG", MD),
       ("15", "STEP2+", "X1:7 CLK MD", MD), ("16", "DIR2-", "X1:4 DIR MD-NEG", MD),
       ("17", "DIR2+", "X1:3 DIR MD + Brücke -> TB3:10", MD), ("18", "+5VP", "Pull-up -R13, -R14 (X1) *", MD),
       ("19", "GND", SPARE), ("20", "STEP3-", SPARE), ("21", "STEP3+", SPARE),
       ("22", "DIR3-", SPARE), ("23", "DIR3+", SPARE), ("24", "+5VP", "Pull-up -R10, -R15, -R16 *", MD)]
TB3 = [("1", "GND", SPARE), ("2", "STEP4-", SPARE), ("3", "STEP4+", SPARE), ("4", "DIR4-", SPARE),
       ("5", "DIR4+", SPARE), ("6", "+5VP", SPARE),
       ("7", "ENCA+", "X20:4 STROBE (ws) Spindelgeber", MD),
       ("8", "ENCA-", "n.c. (single-ended)"), ("9", "GND", "X20:1 GND + Schirm K3040 (cy)", MD),
       ("10", "ENCB+", "Brücke v. TB2:17 DIR2+ (Zählricht.)", MD), ("11", "ENCB-", "n.c. (single-ended)"),
       ("12", "+5VP", "X20:2 5VDC (br) Spindelgeber", MD), ("13", "IDX+", "X20:5 SYNC (gn)", MD),
       ("14", "IDX-", "n.c. (single-ended)"), ("15", "GND", "frei (Reserve sserial, z.B. 7I84)"),
       ("16", "RS-422 RX+", "frei (Reserve sserial)"), ("17", "RS-422 RX-", "frei (Reserve sserial)"),
       ("18", "RS-422 TX+", "frei (Reserve sserial)"), ("19", "RS-422 TX-", "frei (Reserve sserial)"),
       ("20", "+5VP", SPARE),
       ("21", "UNREG PWR+ IN", "24VDC-F (-G10) über -F3 2,5AT", PWR),
       ("22", "UNREG PWR+ IN", "24VDC-F (-G10) über -F3 2,5AT", PWR),
       ("23", "GND", "GND (Logik / logic)", PWR), ("24", "GND", "GND (Logik / logic)", PWR)]
TB6 = [("1", "INPUT0 / ANA0", "Referenzschalter X  +1DU1 -S1", XA),
       ("2", "INPUT1 / ANA1", "Sync-Bero X -B1 (NPN), Pull-up -R20", XA),
       ("3", "INPUT2 / ANA2", "Referenzschalter Z", ZA),
       ("4", "INPUT3 / ANA3", "Sync-Bero Z (NPN), Pull-up -R21", ZA),
       ("5", "INPUT4", "Not-Aus-Kette OK (-K1/-K2)", ESTOP),
       ("6", "INPUT5", "Türschalter -S3 13/14", ESTOP),
       ("7", "INPUT6", "Abdeckung, Kette nach -S2 (X2:7)", ESTOP),
       ("8", "INPUT7", "Not-Aus -S1 Hilfskontakt 11/12", ESTOP),
       ("9", "INPUT8", "WZW STROBE über -A11 K1  (V5)", WZW),
       ("10", "INPUT9", "WZW SYNC über -A11 K2  (V5)", WZW),
       ("11", "INPUT10", "X1:9 NI über -A11 K3  (V2)", MD),
       ("12", "INPUT11", "X1:11 IA MD über -A11 K4  (V2)", MD),
       ("13", "INPUT12", "Endschalter X -S10/-S11 (Öffner)", XA), ("14", "INPUT13", "Endschalter Z -S12/-S13 (Öffner)", ZA), ("15", "INPUT14", SPARE),
       ("16", "INPUT15", SPARE),
       ("17", "OUTPUT0", "X3:6 WZW Motor vorw. (source 24V)", WZW),
       ("18", "OUTPUT1", "X201:16 E-Achse (sink, -R10) (V1)", ZA),
       ("19", "OUTPUT2", "X201:1 SR X (sink, -R11)  (V1)", XA),
       ("20", "OUTPUT3", "X201:6 SR Z (sink, -R12)  (V1)", ZA),
       ("21", "OUTPUT4", "X1:1 E/AMD (sink, -R13)  (V1)", MD),
       ("22", "OUTPUT5", "X1:2 E/AMD-NEG (sink,-R14,inv.) (V1)", MD),
       ("23", "OUTPUT6", "X1:13 SR M (sink, -R15)  (V1)", MD),
       ("24", "OUTPUT7", "X1:14 SR M-NEG (sink,-R16,inv.) (V1)", MD)]
TB5 = ([(str(n + 1), "INPUT%d / MPG%d%s" % (16 + n, n // 2, "AB"[n % 2]), SPARE) for n in range(4)]
       + [(str(n + 1), "INPUT%d" % (16 + n), SPARE) for n in range(4, 16)]
       + [("17", "OUTPUT8", "Kühlmittelpumpe Relais -K10 A1 (source 24V)", CONS),
          ("18", "OUTPUT9", "frei, reserviert Nebel / mist (M7)"),
          ("19", "OUTPUT10", "LED-Beleuchtung -E1 über X2:12 (source, max. 0,4A)", CONS)]
       + [(str(n + 17), "OUTPUT%d" % (8 + n), SPARE) for n in range(3, 8)])
TB1 = [(str(n), "VFIELD", "24VDC-F (-G10) über -F1 2,5AT", PWR) for n in (1, 2, 3, 4)]
TB1 += [("5", "VIN", "nicht belegt (W1 links: VIN = VFIELD)")]
TB1 += [(str(n), "GND", "GND (Feld / field)", PWR) for n in (6, 7, 8)]
TB4 = [("1", "SPINDLE-"), ("2", "SPINDLE OUT"), ("3", "SPINDLE+"), ("4", "NC"),
       ("5", "SPINDLE ENA- / FWD-"), ("6", "SPINDLE ENA+ / FWD+"), ("7", "SPINDLE DIR- / REV-"),
       ("8", "SPINDLE DIR+ / REV+")]
TB4 = [(p, m, "frei - FRC über Takt/Richtung TB2" if p == "1" else SPARE) for p, m in TB4]
HOST = [("RJ45", "ETHERNET (Host)", "-W1 CAT5e -> +1DP1 -PC1 (hm2_eth)", LINK),
        ("FG", "FRAME GND (6,3mm)", "PE-Schiene / PE rail", PWR),
        ("P1", "IO17-33 (26-pol.)", SPARE), ("P3", "IO34-50 (26-pol.)", SPARE),
        ("P4", "P4/P5 +5V IN", "frei (Logik über TB3:21/22)"), ("P2", "JTAG", SPARE)]
JMP = [("W1", "links / left", "VIN = VFIELD"),
       ("W2", "beliebig / any", "W2, W10 Pull-up/-down P1/P3: unbenutzt"),
       ("W3", "unten / down", "W3, W15: kein 5V an P1/P3 (default)"),
       ("W5", "oben / up", "Betrieb / operate 2,5 MBaud"),
       ("W6", "links / left", "RS-422 Abschluss ein / termination on"),
       ("W7", "oben / up", "Primär-Flash / primary flash"),
       ("W11", "links / left", "W11, W12, W16: Encoder single-ended"),
       ("W13", "unten / down", "W13 unten + W14 oben: IP aus EEPROM"),
       ("W14", "oben / up", "(IP from EEPROM: 10.10.10.10)")]

# ---------------------------------------------------------------- drawing
BX1, BY1, BX2, BY2 = 6, 28, 1194, 744
rect(BX1, BY1, BX2, BY2, style="dashdot")
text("=1DA0.M1 -A10   Mesa 7I76EU", 14, 34)
text("ersetzt -A1 (RS485), -A2, -A3", 230, 34)
text("X201 = =1DC0.M1 -A1 über -X104 (IDC16, K1040)   X1 = =1DB1.U1 -A1 (FRC) über -X107 (IDC14, K1030)   X3 = =1DD1.U1 -A1   X20 = +1DU1 -B1   "
     "WZW = Werkzeugwender", 14, 50)
text("-A11 = Pegelwandler 5V->24V (Optokoppler)   -G10 = Netzteil 24 V geregelt -> Netz 24VDC-F", 450, 34)
GX = [12, 406, 800]
Y0 = 70
y = block(GX[0], Y0, "TB2  STEP/DIR 5V diff. (RS-422)  - PRÜFEN V3", TB2)
block(GX[0], y, "TB3  STEP/DIR 4, ENCODER, RS-422, LOGIKVERSORGUNG", TB3)
y = block(GX[1], Y0, "TB6  EINGÄNGE 0-15 / AUSGÄNGE 0-7 (24V)", TB6)
block(GX[1], y, "TB5  EINGÄNGE 16-31 / AUSGÄNGE 8-15 (24V)", TB5)
y = block(GX[2], Y0, "TB1  FELDVERSORGUNG / FIELD POWER", TB1)
y = block(GX[2], y, "TB4  SPINDEL ANALOG (unbenutzt / unused)", TB4)
y = block(GX[2], y, "HOST / SONSTIGE ANSCHLÜSSE", HOST)
text("JUMPER (Karte aufrecht, RJ45 links)", GX[2] + 2, y)
y += 16
row(GX[2], y, "W", "Stellung / pos.", "Funktion / function", "")
rect(GX[2], y, GX[2] + 380, y + RH * (len(JMP) + 1), width="2")
for i, (w, pos, fn) in enumerate(JMP):
    row(GX[2], y + RH * (i + 1), w, pos, fn, "")
y += RH * (len(JMP) + 1) + 8
NOTES = ["PRÜFEN / VERIFY:",
         "V1  OUTPUT1-7 (SR X/Z, E-Achse, E/AMD, SR M): als",
         "      Ausgänge angenommen, Pegel vorher messen",
         "V2  INPUT10/11 (NI, IA MD): Antrieb->Steuerung?",
         "V3  Polarität aller Diff.-Paare (+/-) mit Oszi prüfen",
         "V4  (erledigt) Sync-Beros NPN lt. Stückliste: -R20/-R21 nötig",
         "V5  -A11 Optokoppler 5V->24V: Strobe-Frequenz prüfen",
         "V6  INPUT4-7 vom ungeregelten X2-Bus: <= 28 V?",
         "*   Pull-ups 2k2 an +5VP (siehe X-/Z-/HA-Blatt):",
         "      5V-Ausgänge nur sinkend, nie source/push-pull!"]
for i, s in enumerate(NOTES):
    text(s, GX[2] + 2, y + i * LH)
json.dump(ops, open(os.path.join(D, "ops.json"), "w"), ensure_ascii=False, indent=0)
print(len(ops), "ops, last y", y + len(NOTES) * LH)
