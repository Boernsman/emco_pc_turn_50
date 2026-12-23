#!/usr/bin/env python3
"""Generates ops.json (stdout) for sheet p15 V2 (Verbraucher 230V, Mesa 7I76EU retrofit).

Derived from schematic/sheets/p15/gen.py (V1): the two fans are unchanged. Added per
schematic/MESA_7I76EU_SIGNALMAP.md, sections "Coolant pump" and "Interior lighting":
-F11 / -K10 / -M3 coolant pump on the 230 V buses, the -K10 coil on OUTPUT8, and the 24 V LED strip -E1
on OUTPUT10.
"""
import json
import pathlib as _pl
ROOT_DIR = str(next(p for p in _pl.Path(__file__).resolve().parents if (p / "schematic").is_dir() and (p / "linuxcnc").is_dir()))

F = "$F"
ops = [{"op": "add_folio", "id": "F"}]
DX = 20   # V1 coordinates were written without the 20 px row-header margin


def o(**k):
    k.setdefault("folio", F)
    if "x" in k and k.get("op") in ("add_element", "add_text"):
        k["x"] += DX
    ops.append(k)


for p, v in [("columns", "8"), ("column-width", "150"), ("rows", "5"), ("row-height", "150"), ("display-rows", "false")]:
    o(op="set_folio_border", property=p, value=v)
o(op="set_conductor_default", property="displaytext", value="false")
for p, v in [("title", "VERBRAUCHER 230V / CONSUMER 230V (V2 Mesa 7I76EU)"), ("author", "Schörghofer"),
             ("plant", "=1DA0.E1"), ("locmach", "+1DL1"), ("folio", "1"), ("filename", "A6./PC/ST/D"),
             ("indexrev", "B")]:
    o(op="set_folio", property=p, value=v)
C = "custom://emco_pc_turn_50/"
COMMON = "common://10_electric/"


def el(id, path, x, y, label=None, rot=0):
    o(op="add_element", id=id, path=(path if "://" in path else C + path), x=x, y=y)
    if rot:
        o(op="rotate_element", element="$" + id, angle=rot)
    if label is not None:
        o(op="set_label", element="$" + id, label=label)


def w(a, ta, b, tb):
    o(op="add_conductor", **{"from": "$" + a, "from_terminal": ta, "to": "$" + b, "to_terminal": tb})


def t(x, y, s):
    o(op="add_text", text=s, x=x, y=y)


# ======================= V1: fans (unchanged) =======================
L, N = 180, 210
el("xl", "p15_xref_left.elmt", 240, L, "230VAC/=.C1/1.5")
el("xn", "p15_xref_left.elmt", 240, N, "N/=.C1/1.5")
el("xl1", "xref.elmt", 730, L, "230VAC1/=1DB1.D1/1.3")
el("xn1", "xref.elmt", 730, N, "N1/=1DB1.D1/1.3")
el("t2", "p15_xtap.elmt", 400, L, "2")
el("t5", "p15_xtap.elmt", 430, N, "5")
el("m1", "p15_fan_motor.elmt", 400, 600, "-M1")
o(op="set_info", element="$m1", key="comment", value="Lüfter 230VAC\n50/60Hz\n0.125A")
el("m2", "p15_fan_motor.elmt", 540, 600, "-M2")
o(op="set_info", element="$m2", key="comment", value="Lüfter 230VAC\n50/60Hz\n0.125A")
el("pe", "p15_pe_rail_down.elmt", 460, 490, "PE")
# V2: L and N buses get a branch for the coolant pump (junction nodes at x 680 / 710)
el("nl", "v2p15_node.elmt", 660, L)
el("nn", "v2p15_node.elmt", 690, N)
w("xl", 0, "t2", 0); w("t2", 1, "nl", 0); w("nl", 1, "xl1", 0)
w("xn", 0, "t5", 0); w("t5", 1, "nn", 0); w("nn", 1, "xn1", 0)
w("t2", 2, "m1", 0); w("t5", 2, "m1", 1)
w("pe", 0, "m1", 2)
w("m2", 0, "m1", 0); w("m2", 1, "m1", 1); w("m2", 2, "m1", 2)
for term, dy in [(0, 5), (1, -10), (2, -25)]:
    o(op="move_conductor_segment", element="$m2", terminal=term, segment=2, dx=0, dy=dy)
t(362, 140, "=.C1"); t(366, 158, "-X1")
t(505, 162, "230V 1/N/PE~50/60Hz")
t(408, 637, "<1>"); t(548, 637, "<2>")

# ======================= V2: coolant pump =======================
el("f11", COMMON + "10_allpole/200_fuses_protective_gears/11_circuit_breakers/disjonct_m_1f.elmt", 660, 280, "-F11")
o(op="set_element_text", element="$f11", index=2, property="text", value="")
for p_, v_ in (("x", "-52"), ("y", "-14")): o(op="set_element_text", element="$f11", index=0, property=p_, value=v_)  # label left of the wire
# drop the library's "C, 16A"
t(560, 300, "Motorschutz\nmotor protection")
el("k10c", "v2p15_no.elmt", 660, 360, "-K10")
t(622, 372, "/1.7")                                        # contact -> coil location
el("x17", "pin.elmt", 660, 440, "7")
el("x18", "pin.elmt", 690, 440, "8")
t(580, 418, "=1DA0.C1\n-X1")
el("m3", "p15_fan_motor.elmt", 660, 600, "-M3")
o(op="set_info", element="$m3", key="comment", value="Kühlmittelpumpe\n230VAC\ncoolant pump")
el("pe6", "p15_pe_rail_down.elmt", 720, 500, "PE 6")
w("nl", 2, "f11", 0); w("f11", 1, "k10c", 0); w("k10c", 1, "x17", 0); w("x17", 1, "m3", 0)
w("nn", 2, "x18", 0); w("x18", 1, "m3", 1)
w("pe6", 0, "m3", 2)
t(668, 637, "<3>")

# -K10 coil (24 VDC, 7I76EU OUTPUT8 sourcing)
el("xo8", "p15_xref_left.elmt", 890, 300, "OUTPUT8 TB5:17/=1DA0.M1/4")
el("k10", COMMON + "10_allpole/310_relays_contactors_contacts/01_coils/bobine3.elmt", 920, 360, "-K10")
el("xg8", "xref.elmt", 940, 420, "GND/=1DA0.M1/1")
w("xo8", 0, "k10", 0); w("k10", 1, "xg8", 0)
t(890, 330, "A1"); t(890, 372, "A2")
t(900, 515, "Koppelrelais 24VDC\ninterface relay")
# contact cross-reference under the coil: NO 13/14 drawn in column 5
o(op="add_shape", id="kx1", shape="line", x1=968, y1=455, x2=968, y2=485)
t(927, 450, "13"); t(927, 468, "14"); t(955, 459, "/1.5")
t(928, 548, "<4>")
t(40, 680, "M8 = Pumpe ein, M9 = aus; LinuxCNC schaltet bei Not-Aus ab, "
            "7I76EU-Watchdog schaltet OUTPUT8 bei Verbindungsverlust ab")
t(40, 695, "M8 on, M9 off; switched off on E-stop and by the 7I76EU watchdog")

# ======================= V2: interior lighting (24 V area) =======================
o(op="add_shape", id="fr24", shape="rectangle", x1=40, y1=300, x2=405, y2=660)
o(op="set_shape", index="$fr24", property="line-style", value="dashed")
t(30, 302, "24 VDC")
el("xo10", "xref.elmt", 200, 350, "OUTPUT10 TB5:19/=1DA0.M1/4")
el("x212", "pin.elmt", 180, 410, "12")
el("e1", COMMON + "10_allpole/395_electronics_semiconductors/11_diodes/diode_led.elmt", 180, 480, "-E1")
el("x213", "pin.elmt", 180, 550, "13")
el("xg10", "xref.elmt", 200, 610, "GND/=1DA0.M1/1")
w("x212", 0, "xo10", 0); w("x212", 1, "e1", 0); w("e1", 1, "x213", 0); w("x213", 1, "xg10", 0)
t(90, 470, "=1DA0.M1\n-X2")
t(186, 448, "+"); t(186, 494, "−")
t(222, 462, "Innenbeleuchtung\nLED 24V max. 400 mA\ninterior LED strip")
t(30, 622, "Schalter auf dem LinuxCNC-Statuspanel\nswitch on the status panel")
t(130, 500, "<5>")

# legend
for i, (de, en) in enumerate([("Lüfter", "fan"), ("Lüfter", "fan"), ("Kühlmittelpumpe", "coolant pump"),
                              ("Koppelrelais", "interface relay"), ("LED-Beleuchtung", "LED lighting")]):
    t(1053, 47 + 30 * i, str(i + 1)); t(1078, 47 + 30 * i, de)
    t(1053, 355 + 30 * i, str(i + 1)); t(1078, 355 + 30 * i, en)

print(json.dumps(ops, ensure_ascii=False, indent=0))
