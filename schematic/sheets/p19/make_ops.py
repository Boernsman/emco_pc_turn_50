#!/usr/bin/env python3
"""Writes schematic/sheets/p19/ops.json (X axis) and schematic/sheets/p21/ops.json (Z axis).
The two sheets are the same drawing; SHEETS lists everything that differs."""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SHEETS = {
    "p19": dict(title="ACHSENANTRIEB X-ACHSE LEISTUNG / AXISCONTROL X-AXIS POWER", plant="=1DC1.G1",
                xref1="=1DA0.M1/1.2", conn="-A1-X301", cable="K3050", led=0, legend2_en="stepper motor"),
    "p21": dict(title="ACHSENANTRIEB Z-ACHSE / AXIS CONTROL Z-AXIS", plant="=1DC2.G1",
                xref1="=1DC1.M1/1.2", conn="-A1-X501", cable="K3080", led=1, legend2_en="stepper-motor"),
}
BOARD = "custom://emco_pc_turn_50/p19_stepper_board.elmt"
MOTOR = "custom://emco_pc_turn_50/p19_stepper_motor.elmt"
BX, BY = 220, 170          # board outline top-left
MX, MY = 500, 630          # motor centre
# terminal indexes (sorted by position by QElectroTech) -> names
B_T = {"5": 0, "1": 1, "2": 2, "3": 3, "4": 4, "6": 5}
MOVES = [("4", 2, 10), ("6", 2, 40)]
M_T = {"2": 0, "3": 1, "1": 2, "4": 3, "0": 4, "5": 5, "9": 6, "6": 7, "PE": 8, "8": 9, "7": 10}


def ops_for(s):
    F = "$F"
    o = [{"op": "add_folio", "id": "F"}]
    for p, v in (("columns", "8"), ("column-width", "150"), ("rows", "5"), ("row-height", "150"),
                 ("display-rows", "false")):
        o.append({"op": "set_folio_border", "folio": F, "property": p, "value": v})
    o.append({"op": "set_conductor_default", "folio": F, "property": "displaytext", "value": "false"})
    for p, v in (("title", s["title"]), ("author", "Schörghofer"), ("plant", s["plant"]),
                 ("locmach", "+1DL1"), ("folio", "1"), ("filename", "A6./PC/ST/D")):
        o.append({"op": "set_folio", "folio": F, "property": p, "value": v})

    # <1> stepper-motor board
    o.append({"op": "add_element", "id": "A1", "folio": F, "path": BOARD, "x": BX, "y": BY})
    o.append({"op": "set_label", "folio": F, "element": "$A1", "label": "=1DC0.M1 -A1"})
    # <2> stepper motor
    o.append({"op": "add_element", "id": "M1", "folio": F, "path": MOTOR, "x": MX, "y": MY})
    o.append({"op": "set_label", "folio": F, "element": "$M1", "label": "+1DU1 -M1"})
    o.append({"op": "set_info", "folio": F, "element": "$M1", "key": "comment",
              "value": "VRDM 564/50LN, IN 0.95A, Schrittzahl 1000/500"})

    def wire(a, ta, b, tb):
        o.append({"op": "add_conductor", "folio": F, "from": a, "from_terminal": ta, "to": b, "to_terminal": tb})

    # board connector X301/X501 pin -> motor terminal
    for pin, mt in (("5", "9"), ("1", "1"), ("2", "3"), ("3", "5"), ("4", "7"), ("6", "PE")):
        wire("$A1", B_T[pin], "$M1", M_T[mt])
    # star point at the motor: 2 - 0 - 8 - 6 - 4
    for a, b in (("2", "0"), ("0", "8"), ("8", "6"), ("6", "4")):
        wire("$M1", M_T[a], "$M1", M_T[b])

    for t, seg, dy in MOVES:
        o.append({"op": "move_conductor_segment", "folio": F, "element": "$A1", "terminal": B_T[t],
                  "segment": seg, "dx": 0, "dy": dy})

    # lit SERVO READY LED (crossed circle): X on p19, Z on p21
    cx, cy = BX + 80, BY + 71 + 22.5 * s["led"]
    d = 5.3
    o.append({"op": "add_shape", "id": "led1", "folio": F, "shape": "line", "x1": cx - d, "y1": cy - d, "x2": cx + d, "y2": cy + d})
    o.append({"op": "add_shape", "id": "led2", "folio": F, "shape": "line", "x1": cx - d, "y1": cy + d, "x2": cx + d, "y2": cy - d})

    def text(t, x, y):
        o.append({"op": "add_text", "folio": F, "text": t, "x": x, "y": y})

    # cable crossing the motor leads (dash-dot), designation underlined
    o.append({"op": "add_shape", "id": "cab", "folio": F, "shape": "line", "x1": 370, "y1": 556, "x2": 730, "y2": 531})
    o.append({"op": "set_shape", "folio": F, "index": "$cab", "property": "line-style", "value": "dashdot"})
    o.append({"op": "add_shape", "id": "cabu", "folio": F, "shape": "line", "x1": 730, "y1": 531, "x2": 785, "y2": 531})
    text(s["cable"], 737, 512)

    text("<1>", 190, 175)
    text("<2>", 380, 608)
    text(s["xref1"], 139, 347)
    text("=.M1/1.2", 170, 360)
    text("=1DC0.M1", 312, 488)
    text(s["conn"], 312, 504)
    text("VRDM 564/50LN", 276, 668)
    text("IN 0.95A", 310, 682)
    text("Schrittzahl 1000/500", 247, 698)

    # legend, column 8
    text("No.", 1036, 22)
    text("< >", 1036, 34)
    for y, n, t in ((52, "1", "Schrittmotorplatine"), (82, "2", "Schrittmotor"),
                    (352, "1", "stepper-motor board"), (382, "2", s["legend2_en"])):
        text(n, 1036, y)
        text(t, 1057, y)
    return o


for name, s in SHEETS.items():
    if len(sys.argv) > 1 and name not in sys.argv[1:]:
        continue
    path = os.path.join(HERE, "..", name, "ops.json")
    with open(path, "w") as f:
        f.write("[\n" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in ops_for(s)) + "\n]\n")
    print(path, len(ops_for(s)), "ops")
