#!/usr/bin/env python3
"""Generates the custom elements shared by p19 (X axis) and p21 (Z axis):
   p19_stepper_board.elmt  - stepper-motor board =..-A1 with SERVO READY LEDs, S301, -X202, X301 pins
   p19_stepper_motor.elmt  - 5-phase stepper motor, windings W1..W5, terminals 0..9 + housing
Writes to schematic/qet_elements/emco_pc_turn_50/ and the user element collection."""
import math, os, shutil, uuid

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
OUT = os.path.join(ROOT, "schematic/qet_elements/emco_pc_turn_50")
USER = os.path.expanduser("~/Library/Application Support/QElectroTech/QElectroTech/elements/emco_pc_turn_50")

ST = "line-style:normal;line-weight:normal;filling:none;color:black"
DD = "line-style:dashdotted;line-weight:normal;filling:none;color:black"
FILL = "line-style:normal;line-weight:normal;filling:black;color:black"
THICK = "line-style:normal;line-weight:hight;filling:none;color:black"


_N = [0]


def U():
    # deterministic, so terminal uuids stay the same when the file is regenerated
    _N[0] += 1
    return "{%s}" % str(uuid.uuid5(uuid.NAMESPACE_URL, "emco_p19_%d" % _N[0])).upper()


def font(sz):
    return "Liberation Sans,%d,-1,5,50,0,0,0,0,0,Regular" % sz


def line(x1, y1, x2, y2, st=ST):
    return ('<line x1="%g" y1="%g" x2="%g" y2="%g" end1="none" end2="none" length1="1.5" '
            'length2="1.5" style="%s" antialias="false"/>' % (x1, y1, x2, y2, st))


def rect(x, y, w, h, st=ST):
    return ('<rect x="%g" y="%g" width="%g" height="%g" rx="0" ry="0" style="%s" antialias="false"/>'
            % (x, y, w, h, st))


def ellipse(cx, cy, r, st=ST):
    return ('<ellipse x="%g" y="%g" width="%g" height="%g" style="%s" antialias="true"/>'
            % (cx - r, cy - r, 2 * r, 2 * r, st))


def arc(x, y, w, h, start, ang, st=ST):
    return ('<arc x="%g" y="%g" width="%g" height="%g" start="%g" angle="%g" style="%s" antialias="true"/>'
            % (x, y, w, h, start, ang, st))


def poly(pts, st=FILL):
    a = " ".join('x%d="%g" y%d="%g"' % (i + 1, x, i + 1, y) for i, (x, y) in enumerate(pts))
    return '<polygon %s antialias="true" style="%s"/>' % (a, st)


def text(t, x, y, sz=8, rot=0):
    return ('<text text="%s" x="%g" y="%g" rotation="%g" font="%s" color="#000000"/>'
            % (t, x, y, rot, font(sz)))


def term(name, x, y, o):
    return '<terminal uuid="%s" name="%s" x="%g" y="%g" orientation="%s" type="Generic"/>' % (U(), name, x, y, o)


def label(x, y, sz, halign="AlignLeft", width=-1):
    return ('<dynamic_text x="%g" y="%g" z="5" text_width="%g" Halignment="%s" Valignment="AlignTop" '
            'frame="false" rotation="0" keep_visual_rotation="true" text_from="ElementInfo" uuid="%s" '
            'font="%s"><text></text><info_name>label</info_name></dynamic_text>'
            % (x, y, width, halign, U(), font(sz)))


def element(name_en, name_de, w, h, hx, hy, body, uid):
    return ('<definition version="0.100.0" type="element" link_type="simple" width="%d" height="%d" '
            'hotspot_x="%d" hotspot_y="%d"><uuid uuid="%s"/><names><name lang="en">%s</name>'
            '<name lang="de">%s</name><name lang="fr">%s</name></names><kindInformations>'
            '<kindInformation name="type">generic</kindInformation></kindInformations>'
            '<informations>EMCO PC Turn 50 recreation (p19/p21)</informations><description>\n%s\n'
            '</description></definition>\n' % (w, h, hx, hy, uid, name_en, name_de, name_en, "\n".join(body)))


# ---------------------------------------------------------------- board
# origin = top-left corner of the dash-dot board outline (540 x 310)
B = []
B.append(rect(0, 0, 540, 310, DD))
B.append(label(-80, 140, 11, "AlignRight", 75))
B.append(text("SERVO READY", 50, 42, 10))
# SERVO READY LED block (the lit axis is crossed on the sheet itself)
B.append(rect(65, 55, 30, 76))
for i, ax in enumerate(("-X AXIS", "-Z AXIS", "-Y AXIS")):
    cy = 71 + 22.5 * i
    B.append(ellipse(80, cy, 7.5))
    B.append(text(ax, 110, cy + 4, 8))
# S301 DIP switch, 4 switches, settings as drawn: 1 ON, 2 OFF, 3 ON, 4 OFF
B.append(text("S301", 82, 156, 10))
for i in range(4):
    B.append(text(str(i + 1), 69 + 15 * i, 170, 7))
B.append(text("ON", 48, 188, 7))
for i in range(4):
    for r in range(2):
        x, y = 65 + 15 * i, 175 + 15 * r
        B.append(rect(x, y, 15, 15))
        on = (i % 2 == 0)
        if (r == 0) == on:
            B.append(line(x, y, x + 15, y + 15))
            B.append(line(x, y + 15, x + 15, y))
for i, t in enumerate(("STROMEINST.", "STROMEINST.", "STROMEINST.", "VOLL/HALB")):
    B.append(text(t, 69 + 15 * i, 211, 7, 90))
# -X202 jumper block: 1-4 and 2-3 bridged, "R-LAUF"
B.append(text("-X202", 378, 182, 10))
for (x, y, n, dx) in ((375, 207, "1", -12), (405, 207, "2", 7), (375, 237, "4", -12), (405, 237, "3", 7)):
    B.append(ellipse(x, y, 6))
    B.append(text(n, x + dx, y + 4, 9))
for x in (375, 405):
    B.append(line(x - 3, 207, x - 3, 237))
    B.append(line(x + 3, 207, x + 3, 237))
B.append(text("R-LAUF", 425, 227, 10))
# connector X301/X501 on the lower edge: pins 5 1 2 3 4 6
for x, n in zip((160, 230, 300, 370, 440, 510), ("5", "1", "2", "3", "4", "6")):
    B.append(line(x, 302, x, 314, THICK))
    B.append(arc(x - 5, 305, 10, 10, 180, 180))
    B.append(line(x, 315, x, 320))
    B.append(text(n, x + 6, 333, 7))
    B.append(term(n, x, 320, "s"))
board = element("Stepper-motor board", "Schrittmotorplatine", 540, 340, 0, 0, B,
                "{5B0E19A1-7A41-4C2B-9D61-19F0A0B19001}")

# ---------------------------------------------------------------- motor
M = []
M.append(ellipse(0, 0, 60))
M.append(label(-216, -38, 11, "AlignRight", 60))
M.append(text("M", -5, -3, 9))
M.append(text("5~", -6, 10, 9))
# terminals (local), orientation, label offset
T = {"0": (-70, 0, "w", (5, -4)), "1": (-50, -50, "n", (-8, 6)), "2": (-20, -70, "n", (-8, 4)),
     "3": (20, -70, "n", (3, 4)), "4": (60, -40, "e", (-6, -3)), "5": (70, 0, "e", (-4, -3)),
     "6": (60, 40, "e", (-4, 13)), "7": (20, 70, "s", (3, -1)), "8": (-20, 70, "s", (-8, -1)),
     "9": (-60, 40, "w", (2, 12))}
# winding n: angle of its centre, (terminal at end -t, terminal at end +t), name
W = [(-126, ("2", "1"), "W2", (-12, -14)), (-54, ("4", "3"), "W1", (12, -14)),
     (18, ("6", "5"), "W5", (14, 12)), (90, ("8", "7"), "W4", (-6, 20)), (162, ("0", "9"), "W3", (-22, 12))]
for ang, (ta, tb), nm, (lx, ly) in W:
    th = math.radians(ang)
    c = (37 * math.cos(th), 37 * math.sin(th))
    t = (-math.sin(th), math.cos(th))
    r = (math.cos(th), math.sin(th))
    hl, hw = 14, 5
    pts = [(c[0] + sx * hl * t[0] + sy * hw * r[0], c[1] + sx * hl * t[1] + sy * hw * r[1])
           for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    M.append(poly(pts))
    for sx, tn in ((1, ta), (-1, tb)):
        e = (c[0] + sx * 17 * t[0], c[1] + sx * 17 * t[1])
        # bracket: from winding end outward (radially) beyond the winding, then to the terminal
        tx, ty = T[tn][0], T[tn][1]
        # point where the lead meets the circle: radial from winding end
        pe = e[0] * r[0] + e[1] * r[1]
        k = -pe + math.sqrt(pe * pe - (e[0] ** 2 + e[1] ** 2) + 3600)
        q = (e[0] + k * r[0], e[1] + k * r[1])
        M.append(line(e[0], e[1], q[0], q[1]))
        M.append(line(q[0], q[1], tx, ty))
    M.append(text(nm, c[0] + lx, c[1] + ly, 7))
for n, (x, y, o, (dx, dy)) in T.items():
    M.append(text(n, x + dx, y + dy, 7))
    M.append(term(n, x, y, o))
M.append(ellipse(0, 60, 2, FILL))
M.append(term("PE", 0, 60, "s"))
motor = element("5-phase stepper motor", "5-Phasen-Schrittmotor", 160, 160, 80, 80, M,
                "{5B0E19A1-7A41-4C2B-9D61-19F0A0B19002}")

for fn, data in (("p19_stepper_board.elmt", board), ("p19_stepper_motor.elmt", motor)):
    for d in (OUT, USER):
        with open(os.path.join(d, fn), "w") as f:
            f.write(data)
    print("wrote", fn)
