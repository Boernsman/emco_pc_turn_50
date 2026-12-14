#!/usr/bin/env python3
"""Generates ops.json for sheet p12 V2 (Spannungsversorgung 24VDC Steuerung, Mesa 7I76EU retrofit).

Derived from build/sheets/p12/gen.py (V1). -A2 axis controller, -A3 SPS and -A5 DC/DC converter are
removed; =1DA0.M1 -A10 Mesa 7I76EU is fed per build/MESA_7I76EU_SIGNALMAP.md (section "Power").
"""
import json

OPS = []
F = "$F"
PIN = "custom://emco_pc_turn_50/pin.elmt"
XREF = "custom://emco_pc_turn_50/xref.elmt"
PE = "custom://emco_pc_turn_50/pe_rail.elmt"
TAP = "custom://emco_pc_turn_50/p12_tap.elmt"
DOT = "custom://emco_pc_turn_50/p12_dot.elmt"
FUSE = "common://10_electric/11_singlepole/200_fuses_protective_gears/10_fuses/fusible.elmt"

# terminal uuids
PIN_A, PIN_B = "{62ADAFEA-3161-458E-AA34-AEA7632F5BBA}", "{6BCD9EB4-402E-446D-909C-CAD9332E61C8}"
XR = "{5ADA90CA-3B86-444B-AAB0-67117076E310}"
PE_T = "{9058E1FE-05F3-4F20-B8E0-F24B07BD5CC7}"
TAP_W, TAP_E, TAP_S = ("{7ADB61A3-3184-4572-B134-459C2C236575}",
                       "{4551DCA9-B89E-4CB9-87D9-B50914D84F39}",
                       "{CC9EA765-D242-404C-8A97-33DCE6DD643B}")
DOT_N, DOT_S, DOT_E, DOT_W = ("{B5B62829-DDAA-4F53-BD0D-617593B104A0}",
                              "{F4CAD78B-8221-456F-867A-3EB5142823EB}",
                              "{C1E9AC60-2CEF-4212-8542-1A555B2C7A63}",
                              "{91C8D597-F03D-4CD9-862A-E56B7A3A0E24}")
FU_T, FU_B = "{108e9800-cbc2-4a46-af6f-f0e74436e319}", "{655cd47e-bd82-45ac-bd14-0341377404af}"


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


NSHAPE = [0]


def box(x1, y1, x2, y2, style="dashed"):
    i = "box%d" % NSHAPE[0]
    NSHAPE[0] += 1
    op(op="add_shape", id=i, folio=F, shape="rectangle", x1=x1, y1=y1, x2=x2, y2=y2)
    op(op="set_shape", folio=F, index="$" + i, property="line-style", value=style)


# ---------------- folio header ----------------
op(op="add_folio", id="F")
for p, v in [("columns", "8"), ("column-width", "150"), ("rows", "5"), ("row-height", "150"),
             ("display-rows", "false")]:
    op(op="set_folio_border", folio=F, property=p, value=v)
op(op="set_conductor_default", folio=F, property="displaytext", value="false")
for p, v in [("title", "SPANNUNGSVERSORGUNG 24VDC STEUERUNG / POWER SUPPLY 24VDC CONTROL UNIT (V2 Mesa 7I76EU)"),
             ("author", "Schörghofer"), ("plant", "=1DA0.M1"), ("locmach", "+1DL1"),
             ("folio", "1"), ("filename", "A6./PC/ST/D"), ("indexrev", "B")]:
    op(op="set_folio", folio=F, property=p, value=v)

Y24, YG = 80, 110
PY = 280                      # pin row (top edge of the boards)
BX1, BY1, BX2, BY2 = 330, 290, 910, 660   # -A10 board outline

# TB3 (logic power) and TB1 (field power) pin x positions
TB3X = {21: 370, 22: 410, 23: 450, 24: 490}
TB1X = {n: 590 + 40 * (n - 1) for n in range(1, 9)}   # 590 .. 870
XF2 = 510                     # spare fuse -F2

# ---------------- cross references ----------------
el("xl24", XREF, 120, Y24, "24VDC/=.C1/1.6", 180)
el("xlg", XREF, 120, YG, "GND/=.C1/1.6", 180)
mvlabel("xl24", 98, 7)
mvlabel("xlg", 84, 7)
el("xr24", XREF, 940, Y24, "24VDC1/=.R1/1.1")
el("xrg", XREF, 940, YG, "GND1/=.R1/1.1")

# ---------------- -X2 terminals on the buses ----------------
taps = [("t1", 190, Y24, "3"), ("t2", 240, YG, "5"),
        ("t3", TB3X[21], Y24, "3"), ("t4", TB3X[23], YG, "6"),
        ("t6", XF2, Y24, "3"),
        ("t5", TB1X[1], Y24, "3"), ("t7", TB1X[8], YG, "6")]
for i, x, y, l in taps:
    el(i, TAP, x, y, l)
    mvlabel(i, 5, -20)
t("-X2", 160, 58)

chain24 = ["xl24", "t1", "t3", "t6", "t5", "xr24"]
chaing = ["xlg", "t2", "t4", "t7", "xrg"]
for ch in (chain24, chaing):
    for a, b in zip(ch, ch[1:]):
        w(a, XR if a.startswith("x") else TAP_E, b, XR if b.startswith("x") else TAP_W)

# ---------------- fuses ----------------
for i, x, lab in [("F3", TB3X[21], "-F3"), ("F2", XF2, "-F2"), ("F1", TB1X[1], "-F1")]:
    el(i, FUSE, x, 180, lab)
    op(op="set_info", folio=F, element="$" + i, key="comment", value="2,5AT")
    op(op="set_element_text", folio=F, element="$" + i, index=0, property="x", value="-27")
    op(op="set_element_text", folio=F, element="$" + i, index=0, property="y", value="-16")
    t("2,5AT", x - 40, 182)
    t("1", x + 4, 154)
    t("2", x + 4, 192)

w("t3", TAP_S, "F3", FU_T)
w("t6", TAP_S, "F2", FU_T)
w("t5", TAP_S, "F1", FU_T)
t("Reserve / spare", XF2 - 28, 206)
t("(V1: -A3 X225:3)", XF2 - 32, 220)

# ---------------- -A1 stepper motor board (unchanged from V1) ----------------
el("x101_1", PIN, 190, PY, "1")
el("x101_3", PIN, 240, PY, "3")
w("t1", TAP_S, "x101_1", PIN_A)
w("t2", TAP_S, "x101_3", PIN_A)
box(160, 290, 270, 660)
t("=1DC0.M1", 118, 240)
t("-A1-X101", 118, 256)
t("=1DC0.M1", 92, 292)
t("-A1", 128, 308)
t("=1DC1.G1/1.2", 80, 324)
t("Y4A 018 000", 168, 314)
t("<1>", 206, 470)

# ---------------- -A10 Mesa 7I76EU ----------------
box(BX1, BY1, BX2, BY2, "dashdot")
t("=1DA0.M1", 340, 404)
t("-A10", 340, 420)
t("<2>", 610, 380)
t("Mesa 7I76EU", 560, 404)
t("Ethernet STEP/DIR + I/O", 545, 420)

# pins
for n, x in TB3X.items():
    el("tb3_%d" % n, PIN, x, PY, "TB3:%d" % n)
    mvlabel("tb3_%d" % n, -12, 12)
for n, x in TB1X.items():
    el("tb1_%d" % n, PIN, x, PY, "TB1:%d" % n)
    mvlabel("tb1_%d" % n, -12, 12)

# TB3:21/22 UNREG LOGIC PWR+ via -F3 ; TB3:23/24 GND
el("d21", DOT, TB3X[21], 240)
w("F3", FU_B, "d21", DOT_N)
w("d21", DOT_S, "tb3_21", PIN_A)
w("d21", DOT_E, "tb3_22", PIN_A)
el("d23", DOT, TB3X[23], 250)
w("t4", TAP_S, "d23", DOT_N)
w("d23", DOT_S, "tb3_23", PIN_A)
w("d23", DOT_E, "tb3_24", PIN_A)

# TB1:1-4 VFIELD via -F1 ; TB1:5 VIN open ; TB1:6-8 GND
prev = ("F1", FU_B)
for n in (1, 2, 3):
    d = "dv%d" % n
    el(d, DOT, TB1X[n], 240)
    w(prev[0], prev[1], d, DOT_N if n == 1 else DOT_W)
    w(d, DOT_S, "tb1_%d" % n, PIN_A)
    prev = (d, DOT_E)
w(prev[0], prev[1], "tb1_4", PIN_A)
prev = ("t7", TAP_S)
for n in (8, 7):
    d = "dg%d" % n
    el(d, DOT, TB1X[n], 250)
    w(prev[0], prev[1], d, DOT_N if n == 8 else DOT_E)
    w(d, DOT_S, "tb1_%d" % n, PIN_A)
    prev = (d, DOT_W)
w(prev[0], prev[1], "tb1_6", PIN_A)

# signal names under the pins (inside the board)
t("UNREG LOGIC", 362, 318)
t("PWR+ IN", 372, 332)
t("GND", 456, 318)
t("VFIELD", 640, 318)
t("VIN", 746, 318)
t("n.c.", 746, 332)
t("GND", 820, 318)

# notes inside the board
notes = [
    (340, 450, "TB1 VFIELD: Feldspannung 24VDC nur über Sicherung -F1, kein Schalt-/Relaiskontakt"),
    (340, 464, "    field power 24 VDC via fuse -F1 only, no switch or relay contact in VFIELD"),
    (340, 486, "TB1:5 VIN nicht belegt, Jumper W1 links: VIN = VFIELD"),
    (340, 500, "    VIN not wired, jumper W1 left: VIN = VFIELD"),
    (340, 522, "TB3:21/22 Logikversorgung über On-Board-Regler (ersetzt -A5 DC/DC, Y4A 014 000)"),
    (340, 536, "    logic power via on-card regulator (replaces -A5 DC/DC converter)"),
    (340, 558, "Logik-GND = Feld-GND (ein gemeinsames 24V-Netzteil, Isolation nicht erforderlich)"),
    (340, 572, "    logic GND = field GND (one common 24 V supply, isolation not required)"),
    (340, 594, "Host-Anschluss RJ45 / Jumper: siehe Blatt 2 / host port and jumpers: see sheet 2"),
]
for x, y, s in notes:
    t(s, x, y)

# frame ground blade -> PE rail
el("fg", PIN, 870, 670, "FG")
mvlabel("fg", -24, -12)
el("pe", PE, 870, 700, "")
w("fg", PIN_B, "pe", PE_T)
t("Frame ground", 772, 630)
t("(Flachstecker / blade)", 750, 644)

t("V2: -A2 Axiscontroller (Y4A 012 000), -A3 SPS (Y4A 011 000), -A5 DC/DC (Y4A 014 000) entfallen / removed",
  20, 700)
t("    ersetzt durch / replaced by -A10 Mesa 7I76EU", 20, 714)

# ---------------- legend (column 8) ----------------
legend_de = ["Schrittmotorplatine", "Mesa 7I76EU"]
legend_en = ["stepper-motor board", "Mesa 7I76EU"]
for n, s in enumerate(legend_de):
    t("%d" % (n + 1), 1050, 40 + 30 * n)
    t(s, 1070, 40 + 30 * n)
t("(Ethernet-I/O-Karte)", 1070, 84)
for n, s in enumerate(legend_en):
    t("%d" % (n + 1), 1050, 340 + 30 * n)
    t(s, 1070, 340 + 30 * n)
t("(Ethernet I/O card)", 1070, 384)

print(json.dumps(OPS, indent=1, ensure_ascii=False))
