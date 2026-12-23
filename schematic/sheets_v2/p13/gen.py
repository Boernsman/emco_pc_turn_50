#!/usr/bin/env python3
"""Generates ops.json for sheet p13 V2 (host link LinuxCNC PC -> Ethernet -> Mesa 7I76EU).

Derived from schematic/sheets/p13/gen.py (V1, Kommunikation RS485). The RS485 PC card, -X300, the axis
controller and SPS connections are replaced per schematic/MESA_7I76EU_SIGNALMAP.md ("Host link", jumpers).
"""
import json

OPS = []
F = "$F"
HPIN = "custom://emco_pc_turn_50/p13_hpin.elmt"
HP_W, HP_E = "{7456FFCB-7426-4C51-8115-EA44B5FF296C}", "{6491B588-9CCA-467B-BFED-EB44AA06D360}"


def op(**kw):
    OPS.append(kw)


def el(i, path, x, y, label=None, rot=0):
    op(op="add_element", id=i, folio=F, path=path, x=x, y=y)
    if rot:
        op(op="rotate_element", folio=F, element="$" + i, angle=rot)
    if label is not None:
        op(op="set_label", folio=F, element="$" + i, label=label)


def mvlabel(i, x, y):
    op(op="set_element_text", folio=F, element="$" + i, index=0, property="x", value=str(x))
    op(op="set_element_text", folio=F, element="$" + i, index=0, property="y", value=str(y))


def w(a, ta, b, tb):
    op(op="add_conductor", folio=F, **{"from": "$" + a, "from_terminal": ta, "to": "$" + b, "to_terminal": tb})


def t(s, x, y):
    op(op="add_text", folio=F, text=s, x=x, y=y)


NS = [0]


def shape(kind, x1, y1, x2, y2, style=None):
    i = "s%d" % NS[0]
    NS[0] += 1
    op(op="add_shape", id=i, folio=F, shape=kind, x1=x1, y1=y1, x2=x2, y2=y2)
    if style:
        op(op="set_shape", folio=F, index="$" + i, property="line-style", value=style)


# ---------------- folio header ----------------
op(op="add_folio", id="F")
for p, v in [("columns", "8"), ("column-width", "150"), ("rows", "5"), ("row-height", "150"),
             ("display-rows", "false")]:
    op(op="set_folio_border", folio=F, property=p, value=v)
op(op="set_conductor_default", folio=F, property="displaytext", value="false")
for p, v in [("title", "KOMMUNIKATION ETHERNET / COMMUNICATION ETHERNET (V2 Mesa 7I76EU)"),
             ("author", "Schörghofer"), ("plant", "=1DA0.M1"), ("locmach", "+1DL1"),
             ("folio", "2"), ("filename", "A6./PC/ST/D"), ("indexrev", "B")]:
    op(op="set_folio", folio=F, property=p, value=v)


def row(n):
    """y of RJ45 pin n"""
    return 290 + 20 * (n - 1)


XPC, XA10L, XA10R = 250, 490, 900
PCY1, PCY2 = 190, 470
AY1, AY2 = 190, 730

# ---------------- boxes ----------------
shape("rectangle", 70, PCY1, XPC, PCY2, "dashed")       # +1DP1 -PC1 LinuxCNC PC <1>
shape("rectangle", XA10L, AY1, XA10R, AY2, "dashdot")  # =1DA0.M1 -A10 Mesa 7I76EU <2>
t("<1>", 150, 168)
t("<2>", 680, 168)

# PC
t("+1DP1", 20, 196)
t("-PC1", 28, 212)
t("LinuxCNC-PC", 92, 200)
t("NIC (dediziert / dedicated)", 78, 222)
t("IP 10.10.10.100/24", 92, 238)
t("RJ45", 200, 262)
t("Treiber / driver:", 78, 400)
t("hm2_eth", 92, 416)
t("board_ip=10.10.10.10", 78, 436)

# 7I76EU
t("=1DA0.M1", 420, 196)
t("-A10", 440, 212)
t("Mesa 7I76EU", 640, 206)
t("Ethernet STEP/DIR + I/O", 620, 222)
t("RJ45 Host", 502, 262)
t("IP 10.10.10.10 aus / from EEPROM", 502, 446)
t("(W13 unten / down, W14 oben / up)", 502, 462)
t("Spannungsversorgung / power: Blatt / sheet 1", 502, 482)

# ---------------- RJ45 pins and cable -W1 ----------------
colors = ["ws/or", "or", "ws/gn", "bl", "ws/bl", "gn", "ws/br", "br"]   # EIA/TIA-568B
for n in range(1, 9):
    el("pc_%d" % n, HPIN, XPC, row(n), str(n))
    el("a10_%d" % n, HPIN, XA10L, row(n), str(n))
    w("pc_%d" % n, HP_E, "a10_%d" % n, HP_W)
    t(colors[n - 1], 400, row(n) - 15)

XS = 360
shape("ellipse", XS - 8, row(1) - 10, XS + 8, row(8) + 10)   # cable bundle
t("-W1", XS - 12, 238)
t("CAT5e", XS - 18, 254)
t("Patchkabel 1:1 (T568B)", 300, 458)
t("patch cable 1:1 (T568B)", 300, 474)
shape("line", XS, 466 - 20, XS, row(8) + 10)

# ---------------- TB3:15-20 RS-422 (spare) ----------------
rs = [(15, "GND"), (16, "RS-422 RX+"), (17, "RS-422 RX-"), (18, "RS-422 TX+"), (19, "RS-422 TX-"),
      (20, "+5VP")]
for k, (n, s) in enumerate(rs):
    y = 290 + 20 * k
    el("tb3_%d" % n, HPIN, XA10R, y, "TB3:%d" % n)
    mvlabel("tb3_%d" % n, 12, -7)
    t(s, XA10R - 22 - int(6.6 * len(s)), y - 8)
t("TB3", XA10R - 40, 262)
t("frei / spare", 948, 290)
t("SSERIAL-", 948, 314)
t("Erweiterung /", 948, 328)
t("expansion,", 948, 342)
t("z.B. / e.g.", 948, 356)
t("7I84", 948, 370)

# ---------------- jumper table ----------------
TX1, TX2 = 510, 880
CX = [TX1, 610, 700, TX2]
TY0, RH = 540, 24
jrows = [("W1", "links / left", "VIN = VFIELD"),
         ("W5", "oben / up", "Betrieb / operate"),
         ("W6", "links / left", "RS-422 Abschl. ein / term. on"),
         ("W7", "oben / up", "Primär-Flash / primary flash"),
         ("W11/W12/W16", "links / left", "Geber single-ended (TTL)"),
         ("W13 / W14", "unten / oben", "IP EEPROM 10.10.10.10")]
nrows = len(jrows) + 1
TY1 = TY0 + RH * nrows
t("Jumper-Stellungen / jumper settings", TX1, TY0 - 22)
for k in range(nrows + 1):
    shape("line", TX1, TY0 + RH * k, TX2, TY0 + RH * k)
for x in CX:
    shape("line", x, TY0, x, TY1)
for k, cells in enumerate([("Jumper", "Stellung / pos.", "Funktion / function")] + jrows):
    for c, s in enumerate(cells):
        t(s, CX[c] + 4, TY0 + RH * k + 5)

# ---------------- notes ----------------
t("V2 entfallen / removed: RS485-PC-Karte +1DP1 -A1 (Y4A 013 000),", 20, 620)
t("+1DL1 -X300, Kabel K1000/K1010/K1020, -A2 Axiscontroller, -A3 SPS;", 20, 636)
t("ersetzt durch / replaced by -W1 (CAT5e) + -A10 Mesa 7I76EU", 20, 652)

# ---------------- legend (column 8) ----------------
legend_de = ["LinuxCNC-PC", "Mesa 7I76EU"]
legend_en = ["LinuxCNC PC", "Mesa 7I76EU"]
for n, s in enumerate(legend_de):
    t("%d" % (n + 1), 1050, 40 + 30 * n)
    t(s, 1070, 40 + 30 * n)
t("(Ethernet-I/O-Karte)", 1070, 84)
for n, s in enumerate(legend_en):
    t("%d" % (n + 1), 1050, 340 + 30 * n)
    t(s, 1070, 340 + 30 * n)
t("(Ethernet I/O card)", 1070, 384)

print(json.dumps(OPS, indent=1, ensure_ascii=False))
