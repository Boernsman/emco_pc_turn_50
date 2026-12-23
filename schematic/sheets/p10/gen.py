"""Generates p10 custom elements + ops.json (PDF page 10 = Blatt 2, 24V VERSORGUNG / 24V SUPPLY)."""
import sys
from pathlib import Path
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "p11"))
from elmtlib import Elmt, Sheet

X = "custom://emco_pc_turn_50/"

# ---------------------------------------------------------------- elements
def node():
    e = Elmt("p10_node", "Junction (filled dot)")
    e.dot(0, 0, 2.5)
    for k in "nesw":
        e.term(k, 0, 0, k)
    return e

def port(direction):
    # invisible wire end on the edge of a dash-dot board outline
    e = Elmt(f"p10_port_{direction}", f"Board connection point ({direction})")
    e.line(0, 0, 0, 1 if direction == "s" else -1)
    e.term(direction, 0, 0, direction)
    return e

def rectifier():
    e = Elmt("p10_rectifier", "Rectifier AC/DC (box)")
    e.term("ac", -20, 0, "w"); e.term("dc", 20, 0, "e")
    e.line(-20, 0, -15, 0); e.line(15, 0, 20, 0)
    e.rect(-15, -15, 30, 30)
    e.line(-15, 15, 15, -15)
    e.arc(-11, -11, 5, 5, 0, 180); e.arc(-6, -11, 5, 5, 180, 180)   # ~
    e.line(4, 8, 12, 8); e.line(4, 11, 12, 11)                      # =
    e.dyn(-12, -64, info="label", size=11)
    return e

def fuse_h():
    e = Elmt("p10_fuse_h", "Fuse (horizontal)")
    e.term("1", -20, 0, "w"); e.term("2", 20, 0, "e")
    e.line(-20, 0, -14, 0); e.rect(-14, -4, 28, 8); e.line(14, 0, 20, 0)
    e.text(-16, -6, "1"); e.text(12, -6, "2")
    e.dyn(-34, -24, info="label", size=9)
    e.dyn(-18, 6, info="comment", size=7)
    return e

def fuse_v():
    e = Elmt("p10_fuse_v", "Fuse (vertical)")
    e.term("1", 0, -20, "n"); e.term("2", 0, 20, "s")
    e.line(0, -20, 0, -14); e.rect(-4, -14, 8, 28); e.line(0, 14, 0, 20)
    e.text(5, -9, "1"); e.text(5, 21, "2")
    e.dyn(-27, 19, info="comment", size=6)
    return e

def no_contact():
    e = Elmt("p10_no", "NO contact (vertical)")
    e.term("t", 0, -20, "n"); e.term("b", 0, 20, "s")
    e.line(0, -20, 0, -10); e.line(0, 10, 0, 20); e.line(0, 10, -8, -12)
    e.dyn(-62, -10, info="label", size=11)
    return e

def xref_w():
    # off-sheet cross-reference whose wire leaves to the right (mirror of the shared xref.elmt)
    e = Elmt("p10_xref_w", "Cross-reference (off-sheet, wire to the right)")
    e.line(0, 0, -5, 0); e.line(-5, -5, -5, 5)
    e.label(-12, -7, size=8, align="AlignRight")
    e.term("e", 0, 0, "e")
    return e

def motor():
    e = Elmt("p10_motor", "Motor (circle, M + kind)")
    e.term("t", 0, -20, "n")
    e.ellipse(-20, -20, 40, 40)
    e.text(-5, -2, "M", size=10)
    e.dyn(-9, 0, info="comment", size=10)
    e.label(-31, -14, size=10, align="AlignRight")
    return e

E = {"node": node(), "port_n": port("n"), "port_s": port("s"), "rectifier": rectifier(),
     "fuse_h": fuse_h(), "fuse_v": fuse_v(), "no": no_contact(), "motor": motor(), "xref_w": xref_w()}
P = {k: e.write() for k, e in E.items()}
T = lambda k, t: E[k].t(t)

# ---------------------------------------------------------------- sheet
S = Sheet([("title", "24V VERSORGUNG / 24V SUPPLY"), ("author", "Schörghofer"), ("plant", "=1DA0.B1"),
           ("locmach", "+1DL1"), ("folio", "2"), ("filename", "A6./PC/ST/D")])

Y = 200
S.el("xr18", P["xref_w"], 90, Y, "18V/1.3")
S.el("a2r", P["rectifier"], 130, Y, ".C1\n-A2")
S.text("<8>", 124, 222)
S.el("f63", P["fuse_h"], 210, Y, comment="6,3AT")
S.el("n1", P["node"], 290, Y); S.el("n2", P["node"], 430, Y)
S.el("n3", P["node"], 580, Y); S.el("n4", P["node"], 610, Y)
S.text("+24V", 252, 176); S.text("24VDC", 340, 184)
S.wire("xr18", 0, "a2r", T("rectifier", "ac"))
S.wire("a2r", T("rectifier", "dc"), "f63", T("fuse_h", "1"))
S.wire("f63", T("fuse_h", "2"), "n1", T("node", "w"))
S.wire("n1", T("node", "e"), "n2", T("node", "w"))
S.wire("n2", T("node", "e"), "n3", T("node", "w"))
S.wire("n3", T("node", "e"), "n4", T("node", "w"))

# branch fuses 2,5AT and E-OFF
for i, x in ((2, 430), (3, 580), (4, 610)):
    S.el(f"fv{i}", P["fuse_v"], x, 280, comment="2,5AT")
    S.wire(f"n{i}", T("node", "s"), f"fv{i}", T("fuse_v", "1"))
S.el("eoff", P["no"], 700, 280, "E-OFF")
S.wire("n4", T("node", "e"), "eoff", T("no", "t"))

# board outlines (dash-dot) with designations
def board(x1, y1, x2, y2, lines, tx, ty, marker=None, mx=None, my=None):
    S.rect(x1, y1, x2, y2, "dashdot")
    for k, s in enumerate(lines):
        S.text(s, tx, ty + 17 * k)
    if marker:
        S.text(marker, mx, my)

board(200, 400, 370, 460, ["=1DC0.M1", "-A1"], 215, 412, "<1>", 208, 466)
board(410, 400, 510, 520, [], 0, 0, "<3>", 412, 526)
S.text("=1DA0.M1", 432, 478); S.text("-A2", 432, 495)
board(440, 400, 510, 460, ["=1DA0.M1", "-A5"], 444, 412, "<4>", 444, 466)
board(530, 400, 620, 460, ["=1DA0.M1", "-A3"], 542, 412, "<5>", 538, 466)
board(650, 400, 740, 460, ["=1DA0.M1", "-A7"], 660, 412, "<6>", 652, 466)

# wires into the boards
for pid, x in (("pa1", 290), ("pa2", 430), ("pa3a", 580), ("pa3b", 610), ("pa7", 700), ("pa5", 500), ("pa3c", 550)):
    S.el(pid, P["port_n"], x, 400)
S.wire("n1", T("node", "s"), "pa1", T("port_n", "n"))
S.wire("fv2", T("fuse_v", "2"), "pa2", T("port_n", "n"))
S.wire("fv3", T("fuse_v", "2"), "pa3a", T("port_n", "n"))
S.wire("fv4", T("fuse_v", "2"), "pa3b", T("port_n", "n"))
S.wire("eoff", T("no", "b"), "pa7", T("port_n", "n"))
S.wire("pa5", T("port_n", "n"), "pa3c", T("port_n", "n"))
S.text("+5V/+-12V", 488, 364)

# motors
for pid, x, lab, kind, mk in (("m1", 230, "+1DU1\n=1DC1.G1\n-M1", "5~", "<2>"),
                               ("m2", 340, "+1DU1\n=1DC2.G1\n-M1", "5~", "<2>"),
                               ("m3", 700, "+1DU1\n=1DD1.H1\n-M1", "1-", "<7>")):
    S.el("p" + pid, P["port_s"], x, 460 if pid != "m3" else 460)
    S.el(pid, P["motor"], x, 560, lab, comment=kind)
    S.wire("p" + pid, T("port_s", "s"), pid, T("motor", "t"))
    S.text(mk, x - 6, 594)

# legend (column 8)
de = ["Schrittmotorplatine", "Schrittmotor X/Z-Achse", "Axiscontroller", "+5V,+-12V Netzteil", "SPS",
      "Werkzeugwenderplatine", "Werkzeugwender-Motor", "24V-Netzteil Gleichrichter"]
en = ["stepper motor board", "stepper motor X/Z axis", "axiscontroller", "+5V,+-12V power supply", "SPS",
      "tool turret board", "tool turret motor", "24V supply rectifier"]
for i in range(len(de)):
    S.text(str(i + 1), 1040, 47 + 30 * i)
    S.text(str(i + 1), 1040, 345 + 30 * i)
S.legend(de, en, y_de=47, y_en=345)

n = S.save(HERE / "ops.json")
print("ops:", n)
