# V2 of sheet p14: "7I76EU E/A-BELEGUNG / 7I76EU I/O ASSIGNMENT" (replaces SPS - BELEGUNG).
# Style of the original p14: free texts + ruled tables (shapes), no symbols, no wires.
# Source of truth: schematic/MESA_7I76EU_SIGNALMAP.md, reference/mesa/7i76euman.pdf (V1.14).
import json, os
D = os.path.dirname(os.path.abspath(__file__))
F = "$F"
ops = [{"op": "add_folio", "id": "F"}]
def o(**k):
    k.setdefault("folio", F); ops.append(k)
for p, v in [("columns", "8"), ("column-width", "150"), ("rows", "5"), ("row-height", "150"),
             ("display-rows", "false")]:
    o(op="set_folio_border", property=p, value=v)
o(op="set_conductor_default", property="displaytext", value="false")
for p, v in [("title", "7I76EU E/A-BELEGUNG / 7I76EU I/O ASSIGNMENT (V2 Mesa 7I76EU)"),
             ("author", "Schörghofer"), ("plant", "=1DA0.M1"), ("locmach", "+1DL1"), ("folio", "3"),
             ("filename", "A6./PC/ST/D"), ("indexrev", "B")]:
    o(op="set_folio", property=p, value=v)

TX, TY, LH = -4, -2.5, 14       # 9 pt free text: text-box offset, line height (as V1 p14)
RP = 15.5                       # table row pitch
HH = 30                         # header height (2 lines)
nt = [0]
def text(s, x, yc):             # left edge x, vertical centre yc
    nt[0] += 1
    o(op="add_text", id="t%d" % nt[0], text=s, x=round(x + TX, 1), y=round(yc - LH / 2 + TY, 1))
ns = [0]
def shape(kind, x1, y1, x2, y2, width=None):
    ns[0] += 1; sid = "s%d" % ns[0]
    o(op="add_shape", id=sid, shape=kind, x1=x1, y1=y1, x2=x2, y2=y2)
    if width: o(op="set_shape", index="$" + sid, property="width", value=width)

def table(x, y, title, widths, heads, rows):
    """title line at y, header (2 lines) + rows below; returns bottom y."""
    text(title, x + 2, y + 7)
    y += 16
    xs = [x]
    for w in widths: xs.append(xs[-1] + w)
    bot = y + HH + RP * len(rows)
    shape("rectangle", xs[0], y, xs[-1], bot, "2")
    for xx in xs[1:-1]:
        shape("line", xx, y, xx, bot)
    shape("line", xs[0], y + HH, xs[-1], y + HH, "2")
    for i in range(1, len(rows)):
        shape("line", xs[0], y + HH + RP * i, xs[-1], y + HH + RP * i)
    for c, (de, en) in enumerate(heads):
        text(de, xs[c] + 4, y + 8)
        text(en, xs[c] + 4, y + 22)
    for i, r in enumerate(rows):
        for c, s in enumerate(r):
            if s: text(s, xs[c] + 4, y + HH + RP * i + RP / 2)
    return bot

SP = "frei / spare"
ESTOP, MD, XA, ZA, WZW = "=1DA0.R1/1", "=1DB1.M1/1", "=1DC1.M1/1", "=1DC2.M1/1", "=1DD1.H1/1"
CONS = "=1DA0.E1/1"

# ------------------------------------------------------------------ inputs (right)
IN_FN = {0: ("Referenzschalter X / X reference -S1", XA),
         1: ("Sync-Bero X (NPN), -R20 / X sync Bero", XA),
         2: ("Referenzschalter Z / Z reference", ZA),
         3: ("Sync-Bero Z (NPN), -R21 / Z sync Bero", ZA),
         4: ("Not-Aus-Kette OK (-K1/-K2) / E-stop OK", ESTOP),
         5: ("Türschalter -S3 / door switch", ESTOP),
         6: ("Abdeckung (nach -S2) / gear cover", ESTOP),
         7: ("Not-Aus -S1 11/12 / E-stop button aux", ESTOP),
         8: ("WZW Strobe -A11 K1 / turret strobe (V5)", WZW),
         9: ("WZW Sync -A11 K2 / turret sync (V5)", WZW),
         10: ("Hauptantr. NI -A11 K3 / drive NI (V2)", MD),
         11: ("Hauptantr. IA MD -A11 K4 / IA MD (V2)", MD),
         12: ("Endschalter X -S10/-S11 Öffner / X limit", XA),
         13: ("Endschalter Z -S12/-S13 Öffner / Z limit", ZA)}
inrows = []
for n in range(32):
    term = "TB6:%d" % (n + 1) if n < 16 else "TB5:%d" % (n - 15)
    fn, ref = IN_FN.get(n, (SP, ""))
    inrows.append((term, "INPUT%d" % n, fn, ref, "input-%02d%s" % (n, "-not" if n in (12, 13) else "")))
IX = 612
in_bot = table(IX, 40, "EINGÄNGE / INPUTS   =1DA0.M1 -A10 (7I76EU)   24 V, sinkend / sinking",
               [52, 60, 268, 76, 120],
               [("Klemme", "terminal"), ("Eingang", "input"), ("Funktion", "function"),
                ("Blatt", "sheet"), ("HAL-Pin *", "(+ ...-not)")], inrows)

# ------------------------------------------------------------------ outputs (left)
OUT_FN = {0: ("WZW Motor vorwärts / turret forward", "source 24V", WZW),
          1: ("E-Achse X201:16 / axis enable (V1)", "sink -R10", ZA),
          2: ("SR X X201:1 / SR X (V1)", "sink -R11", XA),
          3: ("SR Z X201:6 / SR Z (V1)", "sink -R12", ZA),
          4: ("E/AMD X1:1 / main drive enable (V1)", "sink -R13", MD),
          5: ("E/AMD-NEG X1:2, invertiert / inv. (V1)", "sink -R14", MD),
          6: ("SR M X1:13 / SR M (V1)", "sink -R15", MD),
          7: ("SR M-NEG X1:14, invertiert / inv. (V1)", "sink -R16", MD),
          8: ("Kühlmittelpumpe -K10 / coolant pump (M8/M9)", "source 24V", CONS),
          9: ("reserviert Nebel / reserved mist (M7)", "", ""),
          10: ("LED-Licht -E1 / LED light (max. 0,4 A)", "source 24V", CONS)}
outrows = []
for n in range(16):
    term = "TB6:%d" % (n + 17) if n < 8 else "TB5:%d" % (n + 9)
    fn, mode, ref = OUT_FN.get(n, (SP, "", ""))
    outrows.append((term, "OUTPUT%d" % n, fn, mode, ref, "output-%02d" % n))
OX = 12
out_bot = table(OX, 40, "AUSGÄNGE / OUTPUTS   =1DA0.M1 -A10 (7I76EU)   max. 500 mA",
                [52, 70, 250, 68, 76, 64],
                [("Klemme", "terminal"), ("Ausgang", "output"), ("Funktion", "function"),
                 ("Modus", "mode"), ("Blatt", "sheet"), ("HAL *", "")], outrows)

# ------------------------------------------------------------------ step/dir, encoder, spindle
MROWS = [("TB2:3 / 2", "STEP0+ / -", "CK X  X201:4/5 / X step", XA, "stepgen.00"),
         ("TB2:5 / 4", "DIR0+ / -", "DIR X  X201:2/3 / X dir", XA, "stepgen.00"),
         ("TB2:9 / 8", "STEP1+ / -", "CK Z  X201:9/10 / Z step", ZA, "stepgen.01"),
         ("TB2:11 / 10", "DIR1+ / -", "DIR Z  X201:7/8 / Z dir", ZA, "stepgen.01"),
         ("TB2:15 / 14", "STEP2+ / -", "CLK MD  X1:7/8 Spindel / spindle", MD, "stepgen.02 (vel.)"),
         ("TB2:17 / 16", "DIR2+ / -", "DIR MD X1:3/4 + TB3:10 / dir", MD, "stepgen.02"),
         ("TB2:20-23", "STEP3 / DIR3", SP, "", "(stepgen.03)"),
         ("TB3:2-5", "STEP4 / DIR4", SP, "", "(stepgen.04)"),
         ("TB3:7", "ENCA+", "Strobe X20:4 / spindle enc. A", MD, "encoder.00 (A)"),
         ("TB3:13", "IDX+", "Sync X20:5 / spindle index", MD, "encoder.00 (Z)"),
         ("TB3:10", "ENCB+", "Brücke TB2:17 / count dir (B)", MD, "encoder.00 (B)"),
         ("TB3:8,11,14", "ENCA-/B-/IDX-", "n.c. (single-ended, TTL)", "", ""),
         ("TB3:16-19", "RS-422", "frei, Reserve sserial (7I84)", "", ""),
         ("TB4:1-8", "SPINDLE ana.", "unbenutzt (FRC: Takt/Richtung)", "", "7i76.0.0.spinout")]
m_bot = table(OX, out_bot + 8, "STEP/DIR, ENCODER, SPINDEL / SPINDLE   (TB2, TB3, TB4)",
              [100, 90, 196, 74, 120],
              [("Klemme", "terminal"), ("Signal", "signal"), ("Funktion", "function"),
               ("Blatt", "sheet"), ("HAL *", "")], MROWS)

# ------------------------------------------------------------------ notes
LN = ["* HAL (LinuxCNC 2.9.1+, hm2_eth; geprüft an 7I76EU-Pinliste / checked against 7I76EU pin dump):",
      "   E/A-Präfix  hm2_7i76e.0.7i76.0.0.   (input-NN, input-NN-not, output-NN)",
      "   Step/Enc-Präfix  hm2_7i76e.0.   (stepgen.NN.*, encoder.00.*)",
      "   loadrt hm2_eth board_ip=10.10.10.10 \\",
      "      config=\"num_encoders=1 num_stepgens=5 sserial_port_0=0XXXXX\"",
      "   input-12-not -> joint.0.pos/neg-lim-sw-in,  input-13-not -> joint.1.pos/neg-lim-sw-in",
      "   Ausgangsmodus: setp hm2_7i76e.0.7i76.0.0.output_source 0xFF01",
      "                          setp hm2_7i76e.0.7i76.0.0.output_sink   0x00FE   (Konfig: linuxcnc/)"]
for i, s in enumerate(LN):
    text(s, OX + 2, m_bot + 14 + i * LH)
RN = ["PRÜFEN / VERIFY:",
      "V1  OUTPUT1-7: Richtung/Pegel nie dokumentiert, als Ausgänge (26LS31)",
      "      angenommen - vor Anschluss an Originalsteuerung messen",
      "V2  INPUT10/11 NI, IA MD: Richtung Antrieb -> Steuerung angenommen",
      "V3  Polarität aller Diff.-Paare (+/-) mit Oszilloskop prüfen",
      "V4  (erledigt) Sync-Beros NPN lt. Stückliste: Pull-up -R20/-R21 nötig",
      "V5  -A11 Optokoppler 5V->24V (Schwelle 60% VFIELD = 14,4V):",
      "      Strobe-Frequenz prüfen (>= 1 kHz)",
      "V6  INPUT4-7 vom ungeregelten X2-Bus: Spannung <= 28 V messen",
      "5V-Ausgänge nur sinkend + 2k2 an +5VP, nie source/push-pull (24 V!)"]
for i, s in enumerate(RN):
    text(s, IX + 2, in_bot + 14 + i * LH)

json.dump(ops, open(os.path.join(D, "ops.json"), "w"), ensure_ascii=False, indent=0)
print(len(ops), "ops; bottoms in/out/motion", in_bot, out_bot, m_bot,
      "notes end", m_bot + 14 + len(LN) * LH, in_bot + 14 + len(RN) * LH)
