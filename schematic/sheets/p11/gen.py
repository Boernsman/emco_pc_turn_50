"""Generates p11 custom elements + ops.json (PDF page 11 = Blatt 1, EINSPEISUNG / POWER SUPPLY)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from elmtlib import Elmt, Sheet

HERE = Path(__file__).parent
X = "custom://emco_pc_turn_50/"

# ---------------------------------------------------------------- elements
def node():
    e = Elmt("p11_node", "Junction (filled dot)")
    e.dot(0, 0, 2.5)
    for k in "nesw":
        e.term(k, 0, 0, k)
    return e

def tpoint():
    e = Elmt("p11_tpoint", "Terminal point (open circle, T)")
    e.ellipse(-4, -4, 8, 8)
    e.term("n", 0, -4, "n"); e.term("s", 0, 4, "s"); e.term("e", 4, 0, "e"); e.term("w", -4, 0, "w")
    e.label(6, -24, size=8)
    return e

def sock_top(pe=False):
    e = Elmt("p11_sock_top_pe" if pe else "p11_sock_top", "Socket contact (top)")
    e.arc(-5, -5, 10, 10, 0, 180)          # cup opening downwards
    e.line(0, -2, 0, 10, weight="hight")    # plug blade
    e.term("s", 0, 10, "s")
    if pe:
        earth(e, 30, -15)
    else:
        e.label(12, -22, size=8)
    return e

def sock_bot(pe=False):
    e = Elmt("p11_sock_bot_pe" if pe else "p11_sock_bot", "Socket contact (bottom, through)")
    e.term("n", 0, -10, "n")
    e.line(0, -10, 0, 2, weight="hight")
    if pe:
        e.poly([(-4, 0), (4, 0), (0, 6)], fill="black")
        e.line(0, 6, 0, 10)
        earth(e, 30, 10)
    else:
        e.arc(-5, -4, 10, 10, 180, 180)     # cup opening upwards
        e.line(0, 6, 0, 10)
        e.label(6, 1, size=8)
    e.term("s", 0, 10, "s")
    return e

def earth(e, cx, cy):
    e.ellipse(cx - 7, cy - 7, 14, 14)
    e.line(cx, cy - 5, cx, cy)
    e.line(cx - 4, cy, cx + 4, cy)
    e.line(cx - 2.5, cy + 2, cx + 2.5, cy + 2)
    e.line(cx - 1, cy + 4, cx + 1, cy + 4)

def blade():
    e = Elmt("p11_blade", "Selector plug blade")
    e.line(0, 0, 0, 4)
    e.line(0, 4, 0, 20, weight="hight")
    for k in "new":
        e.term("t" + k, 0, 0, k)
    e.term("b", 0, 20, "s")
    e.dyn(-16, 26, info="comment", size=7, rot=270)   # 100V / 120V ... written upwards
    return e

def fuse_v():
    e = Elmt("p11_fuse_v", "Fuse in holder (vertical)")
    e.term("1", 0, -30, "n"); e.term("2", 0, 30, "s")
    e.line(0, -30, 0, -24); e.arc(-4, -26, 8, 8, 180, 180)
    e.line(0, -18, 0, -14)
    e.rect(-4, -14, 8, 28)
    e.line(0, 14, 0, 18); e.arc(-4, 18, 8, 8, 0, 180)
    e.line(0, 24, 0, 30)
    e.text(6, -10, "1"); e.text(6, 19, "2")
    e.label(-36, -14, size=10)
    e.dyn(-40, 0, info="comment", size=7)
    return e

def fuse_h():
    e = Elmt("p11_fuse_h", "Fuse (horizontal)")
    e.term("1", -20, 0, "w"); e.term("2", 20, 0, "e")
    e.line(-20, 0, -14, 0); e.rect(-14, -4, 28, 8); e.line(14, 0, 20, 0)
    e.text(-16, -5, "1"); e.text(12, -5, "2")
    e.label(-14, -48, size=10)
    e.dyn(-16, 7, info="comment", size=7)
    return e

def cap():
    e = Elmt("p11_cap", "Electrolytic capacitor (vertical)")
    e.term("p", 0, -20, "n"); e.term("m", 0, 20, "s")
    e.line(0, -20, 0, -3); e.rect(-6, -3, 12, 2.5, fill="none")
    e.rect(-6, 1.5, 12, 2.5, fill="black"); e.line(0, 4, 0, 20)
    e.text(2, -5, "+", size=7)
    e.label(-38, -8, size=10)
    e.dyn(12, -5, info="comment", size=6)
    return e

def keyswitch():
    e = Elmt("p11_keyswitch3", "Key main switch, 3 NO poles")
    for i, dx in enumerate((0, 40, 80)):
        e.term(f"3_{i}", dx, 0, "n"); e.term(f"4_{i}", dx, 40, "s")
        e.line(dx, 0, dx, 10); e.line(dx - 9, 11, dx, 30); e.line(dx, 30, dx, 40)
        e.text(dx + 4, 8, "3"); e.text(dx + 4, 40, "4")
    e.line(-40, 20, 75, 20, style="dashed")
    # key actuator: small open key ring + zig-zag
    e.arc(-62, 15, 8, 8, 45, 270)
    e.line(-54, 19, -50, 19)
    e.poly([(-50, 19), (-46, 24), (-42, 15), (-38, 24), (-35, 15)], closed=False)
    e.label(-110, 10, size=11)
    return e

def trafo():
    e = Elmt("p11_trafo", "Transformer, tapped primary")
    # taps (x): +5% -20, 0 0, -5% 10, 110V 40, 230V 80, PE 100 ; coil at y=24 (humps downward)
    e.term("p5", -20, 10, "n"); e.term("0", 0, 0, "n"); e.term("m5", 10, 10, "n")
    e.term("110", 40, 0, "n"); e.term("230", 80, 0, "n"); e.term("pe", 100, 0, "n")
    e.line(-20, 10, -20, 24); e.line(0, 0, 0, 24); e.line(10, 10, 10, 24)
    e.line(40, 0, 40, 24); e.line(80, 0, 80, 24); e.line(100, 0, 100, 40)
    for i in range(10):
        e.arc(-20 + 10 * i, 19, 10, 10, 180, 180)
    e.line(-30, 37, 110, 37); e.line(-30, 41, 110, 41)
    e.ellipse(96, 35, 8, 8); e.dot(100, 39, 2.5)
    # secondary: humps upward between x=10 and x=70 at y=55, leads down to y=80
    for i in range(4):
        e.arc(20 + 10 * i, 50, 10, 10, 0, 180)
    e.line(20, 55, 20, 100); e.line(60, 55, 60, 100)
    e.term("0V", 20, 100, "s"); e.term("18V", 60, 100, "s")
    for x, s in ((-34, "+5%"), (-14, "0"), (-4, "-5%"), (26, "110V"), (66, "230V"), (86, "PE"), (5, "0V"), (63, "18V")):
        y = 72 if s in ("0V", "18V") else 20
        e.dyn(x, y, s, size=7, rot=270)
    e.label(-60, 2, size=12)
    return e

def bridge():
    e = Elmt("p11_bridge", "Bridge rectifier in dash-dot box")
    e.term("1", 30, 0, "n"); e.term("2", 70, 0, "n"); e.term("3", 0, 70, "s"); e.term("4", 100, 70, "s")
    e.rect(-14, 6, 130, 60, style="dashdotted")
    for y in (20, 50):
        e.line(0, y, 100, y)
    e.line(0, 20, 0, 70); e.line(100, 20, 100, 70)
    e.line(30, 0, 30, 20); e.line(70, 0, 70, 50)
    for cx, cy in ((15, 20), (85, 20), (15, 50), (85, 50)):
        e.poly([(cx - 5, cy - 5), (cx - 5, cy + 5), (cx + 5, cy)], fill="none")
        e.line(cx + 5, cy - 5, cx + 5, cy + 5)
    for x, y in ((30, 20), (70, 50), (0, 50), (100, 50)):
        e.dot(x, y, 2)
    e.text(19, 5, "1~"); e.text(73, 5, "2")
    e.text(-8, 76, "-"); e.text(3, 76, "3"); e.text(93, 76, "+"); e.text(103, 76, "4")
    e.label(-50, 8, size=12)
    return e

def pe_rail_bot():
    e = Elmt("p11_pe_rail_bot", "PE rail, terminal at bottom")
    e.rect(-6, 0, 12, 24); e.ellipse(-3, 3, 6, 6); e.ellipse(-3, 14, 6, 6)
    e.label(12, -2, size=8)
    e.text(12, 21, "PE-SCHIENE"); e.text(12, 30, "protective earth"); e.text(12, 39, "terminal")
    e.term("b", 0, 24, "s")
    return e

def pe_rail_top():
    e = Elmt("p11_pe_rail_top", "PE rail, terminal at top")
    e.rect(-6, 0, 12, 24); e.ellipse(-3, 3, 6, 6); e.ellipse(-3, 14, 6, 6)
    e.label(12, -2, size=8)
    e.text(12, 21, "PE-SCHIENE"); e.text(12, 30, "protective earth"); e.text(12, 39, "terminal")
    e.term("t", 0, 0, "n")
    return e

E = {f.__name__ + ("_pe" if pe else ""): f(pe) if pe is not None else f()
     for f, pe in ((node, None), (tpoint, None), (sock_top, False), (sock_top, True), (sock_bot, False),
                   (sock_bot, True), (blade, None), (fuse_v, None), (fuse_h, None), (cap, None),
                   (keyswitch, None), (trafo, None), (bridge, None), (pe_rail_bot, None), (pe_rail_top, None))}
P = {k: e.write() for k, e in E.items()}
T = lambda k, t: E[k].t(t)

# ---------------------------------------------------------------- sheet
S = Sheet([("title", "EINSPEISUNG / POWER SUPPLY"), ("author", "Schörghofer"), ("plant", "=1DA0.C1"),
           ("locmach", "+1DL1"), ("folio", "1"), ("filename", "A6./PC/ST/D")])

XN, X1c, X2c, X3c, X4c, XPE = 280, 320, 350, 380, 410, 450

# -X20 top sockets (N, L, PE)
S.el("st_n", P["sock_top"], XN, 110, "N")
S.el("st_l", P["sock_top"], X2c, 110, "L")
S.el("st_pe", P["sock_top_pe"], XPE, 110)
S.text("=.M1", 222, 80); S.text("-X20", 216, 97)
# -A8 voltage selector box
S.rect(250, 120, 480, 270, "dashdot")
S.text("=.M1", 208, 180); S.text("-A8", 214, 197)
S.text("<2>", 200, 135)
S.el("n1", P["node"], X2c, 140); S.el("n2", P["node"], X3c, 140)
S.el("bu1", P["blade"], X1c, 140); S.el("bu2", P["blade"], X2c, 150); S.el("bu4", P["blade"], X4c, 140)
S.el("f1", P["fuse_v"], X3c, 190, "-F1", comment="6.3At")
S.el("bl1", P["blade"], X1c, 220, comment="100V"); S.el("bl2", P["blade"], X2c, 220, comment="120V")
S.el("bl3", P["blade"], X3c, 220, comment="220V"); S.el("bl4", P["blade"], X4c, 220, comment="240V")
S.wire("st_l", T("sock_top", "s"), "n1", T("node", "n"))
S.wire("n1", T("node", "w"), "bu1", T("blade", "te"))
S.wire("n1", T("node", "s"), "bu2", T("blade", "tn"))
S.wire("n1", T("node", "e"), "n2", T("node", "w"))
S.wire("n2", T("node", "e"), "bu4", T("blade", "tw"))
S.wire("n2", T("node", "s"), "f1", T("fuse_v", "1"))
S.wire("f1", T("fuse_v", "2"), "bl3", T("blade", "tn"))
# -X20 bottom sockets
S.el("sb_n", P["sock_bot"], XN, 270, "N")
S.el("sb_1", P["sock_bot"], X1c, 270, "1"); S.el("sb_2", P["sock_bot"], X2c, 270, "2")
S.el("sb_3", P["sock_bot"], X3c, 270, "3"); S.el("sb_4", P["sock_bot"], X4c, 270, "4")
S.el("sb_pe", P["sock_bot_pe"], XPE, 270)
S.text("=.M1", 222, 278); S.text("-X20", 216, 295)
S.wire("st_n", T("sock_top", "s"), "sb_n", T("sock_bot", "n"))
S.wire("st_pe", T("sock_top_pe", "s"), "sb_pe", T("sock_bot_pe", "n"))
for i, c in ((1, "bl1"), (2, "bl2"), (3, "bl3"), (4, "bl4")):
    S.wire(c, T("blade", "b"), f"sb_{i}", T("sock_bot", "n"))
S.el("pe1", P["pe_rail_bot"], 510, 280, "PE")
S.wire("sb_pe", T("sock_bot_pe", "s"), "pe1", T("pe_rail_bot", "b"), style="dashed")

# -S2 key main switch
S.el("s2", P["keyswitch"], XN, 320, "-S2")
S.text("<3>", 136, 335)
S.wire("sb_n", T("sock_bot", "s"), "s2", T("keyswitch", "3_0"))
S.wire("sb_1", T("sock_bot", "s"), "s2", T("keyswitch", "3_1"))
S.wire("sb_3", T("sock_bot", "s"), "s2", T("keyswitch", "3_2"))

# -X1 terminal points
S.el("x1_1", P["tpoint"], 360, 400, "1")
S.el("x1_4", P["tpoint"], XN, 420, "4")
S.text("-X1", 248, 410)
S.wire("s2", T("keyswitch", "4_2"), "x1_1", T("tpoint", "n"))
S.wire("s2", T("keyswitch", "4_0"), "x1_4", T("tpoint", "n"))
S.el("xr_230", X + "xref.elmt", 670, 400, "230VAC/=.E1/1.2")
S.el("xr_n", X + "xref.elmt", 670, 420, "N/=.E1/1.2")
S.wire("x1_1", T("tpoint", "e"), "xr_230", 0)
S.wire("x1_4", T("tpoint", "e"), "xr_n", 0)

# -T1 transformer
S.el("t1", P["trafo"], XN, 460, "-T1")
S.text("<4>", 136, 468)
S.text("Trafo 600VA", 170, 488); S.text("Primär:110V-230V", 140, 501); S.text("Sekundär:18V 7A", 143, 514)
S.wire("x1_4", T("tpoint", "s"), "t1", T("trafo", "0"))
S.wire("s2", T("keyswitch", "4_1"), "t1", T("trafo", "110"))
S.wire("x1_1", T("tpoint", "s"), "t1", T("trafo", "230"))
S.el("pe2", P["pe_rail_top"], 440, 490, "PE")
S.wire("t1", T("trafo", "pe"), "pe2", T("pe_rail_top", "t"), style="dashed")

# -A2 bridge rectifier
S.el("a2", P["bridge"], 270, 580, "-A2")
S.text("<5>", 186, 576)
S.wire("t1", T("trafo", "0V"), "a2", T("bridge", "1"))
S.wire("t1", T("trafo", "18V"), "a2", T("bridge", "2"))

# 24 VDC / GND outputs
S.el("f4", P["fuse_h"], 460, 660, "=.M1\n-F4", comment="6.3AT")
S.el("x2_2", P["tpoint"], 570, 660, "2")
S.el("c1", P["cap"], 570, 690, "-C1", comment="15000uF")
S.el("x2_5", P["tpoint"], 570, 720, "5")
S.el("x2_6", P["tpoint"], 680, 720, "6")
S.el("pe3", P["pe_rail_bot"], 680, 590, "PE")
S.el("xr_24", X + "xref.elmt", 760, 660, "24VDC/=.M1/1.1")
S.el("xr_gnd", X + "xref.elmt", 760, 720, "GND/=.M1/1.1")
S.wire("a2", T("bridge", "4"), "f4", T("fuse_h", "1"))
S.wire("f4", T("fuse_h", "2"), "x2_2", T("tpoint", "w"))
S.wire("x2_2", T("tpoint", "e"), "xr_24", 0)
S.wire("x2_2", T("tpoint", "s"), "c1", T("cap", "p"))
S.wire("c1", T("cap", "m"), "x2_5", T("tpoint", "n"))
S.wire("a2", T("bridge", "3"), "x2_5", T("tpoint", "w"))
S.wire("x2_5", T("tpoint", "e"), "x2_6", T("tpoint", "w"))
S.wire("x2_6", T("tpoint", "e"), "xr_gnd", 0)
S.wire("pe3", T("pe_rail_bot", "b"), "x2_6", T("tpoint", "n"))
S.text("24VDC", 388, 641); S.text("GND", 397, 705)
S.text("=.M1", 545, 618); S.text("-X2", 545, 635)
S.text("=.M1", 535, 727); S.text("-X2", 535, 744)
S.text("<6>", 495, 676)

# header texts
S.text("<1>", 360, 38); S.text("230/110V 1/N/PE~50/60Hz", 300, 60)

# legend (column 8)
de = ["Netzeinspeisung", "Gerätesteckdose", "Schlüsselhauptschalter", "Transformator",
      "24V-Netzteil Gleichrichter", "24V-Netzteil Kondensator"]
en = ["main supply", "device socket", "key main switch", "transformer", "24V supply rectifier", "24V supply condensator"]
for i in range(len(de)):
    S.text(str(i + 1), 1040, 55 + 30 * i)
    S.text(str(i + 1), 1040, 355 + 30 * i)
S.legend(de, en)

n = S.save(HERE / "ops.json")
print("ops:", n)
