#!/usr/bin/env python3
import os as _os, pathlib as _pl
ROOT_DIR = str(next(p for p in _pl.Path(__file__).resolve().parents if (p / "schematic" / "tools" / "assemble.py").exists()))
"""V2 (Mesa 7I76EU retrofit): ops.json for p20 (X axis control) and p22 (Z axis control).

Usage: python3 gen_v2_p20_p22.py p20 p22
Writes schematic/sheets_v2/p20/ops.json and schematic/sheets_v2/p22/ops.json.
Signal/pin map: schematic/MESA_7I76EU_SIGNALMAP.md (binding).
"""
import json, sys

ROOT = ROOT_DIR
PIN = "custom://emco_pc_turn_50/pin.elmt"
XREF = "custom://emco_pc_turn_50/xref.elmt"
BERO = "custom://emco_pc_turn_50/p20_bero.elmt"
SW = "custom://emco_pc_turn_50/p20_refswitch.elmt"
DOT = "custom://emco_pc_turn_50/v2p20_dot.elmt"
LIM = "common://10_electric/10_allpole/390_sensors_instruments/41_limit_switches/fin_course_nc.elmt"
RES = "common://10_electric/10_allpole/395_electronics_semiconductors/01_resistors/resistance.elmt"

R_TOP, R_BOT = 0, 1   # resistance.elmt terminal indices as qet_edit orders them (A1 top, A2 bottom)
X24 = "24VDC-F/=1DA0.M1/1"   # regulated field supply -G10
XGND = "GND/=1DA0.M1/1"

# Each signal column: (X201 pin, EMCO signal, 7I76EU pin, 7I76EU signal, pull-up or None)
# pull-up = (resistor label, +5VP pin, side)  side -1 = resistor left of column, +1 = right
SHEETS = {
    "p20": dict(
        title="ACHSANTRIEB X-ACHSE STEUERUNG / AXISCONTROL X-AXIS (V2 Mesa 7I76EU)",
        plant="=1DC1.M1",
        a1_xref="=.G1/1.2\n=1DC2.G1/1.2",
        cols=[
            ("1", "SR X", "TB6:19", "OUTPUT2", ("-R11", "TB2:6", -1)),
            ("2", "DIR X", "TB2:5", "DIR0+", None),
            ("3", "DIR X/NEG", "TB2:4", "DIR0-", None),
            ("4", "CK X", "TB2:3", "STEP0+", None),
            ("5", "CK X/NEG", "TB2:2", "STEP0-", None),
            ("GND", "GND", "TB2:1", "GND", None),
        ],
        k_s="K3070", k_b="K3060", r_bero="-R20",
        limits=(("-S10", "-S11"), ("X-", "X+"), "TB6:13", "INPUT12"), lim_ax="X-/X+",
        lim_txt="Endschalter X-/X+ (neu) / limit switch (new)",
        s_top_pin="2", s_in=("TB6:1", "INPUT0"), b_in=("TB6:2", "INPUT1"),
        legend_en2="reference-switch",
        notes=[
            "PRÜFEN / VERIFY: SR X (X201:1) - Signalrichtung und aktiver Pegel nie dokumentiert, als Ausgang angenommen (orig. 26LS31)"
            "\n      / signal direction and active level undocumented, treated as output - vor Anschluss messen / meter before connecting",
            "PRÜFEN / VERIFY: Polarität der Differenzpaare STEP0+/- und DIR0+/- (Oszilloskop) / polarity of differential pairs (scope)",
            "PRÜFEN / VERIFY: GND-Pin von X201 im Flachbandkabel K1040 ermitteln / identify the GND pin number of X201 - X201 Pins 11-15 messen / meter pins 11-15",
            "Sync-Bero NPN (lt. Stückliste BES 516-343-E0-X): Pull-up -R20 2k2 ½W auf 24VDC-F / NPN per parts list: pull-up required",
        ],
    ),
    "p22": dict(
        title="ACHSANTRIEB Z-ACHSE STEUERUNG / AXISCONTROL Z-AXIS (V2 Mesa 7I76EU)",
        plant="=1DC2.M1",
        a1_xref="=.G1/1.2",
        cols=[
            ("6", "SR Z", "TB6:20", "OUTPUT3", ("-R12", "TB2:12", -1)),
            ("7", "DIR Z", "TB2:11", "DIR1+", None),
            ("8", "DIR Z/NEG", "TB2:10", "DIR1-", None),
            ("9", "CK Z", "TB2:9", "STEP1+", None),
            ("10", "CK Z/NEG", "TB2:8", "STEP1-", None),
            ("16", "E-Achse", "TB6:18", "OUTPUT1", ("-R10", "TB2:24", +1)),
        ],
        k_s="K3100", k_b="K3090", r_bero="-R21",
        limits=(("-S12", "-S13"), ("Z-", "Z+"), "TB6:14", "INPUT13"), lim_ax="Z-/Z+",
        lim_txt="Endschalter Z-/Z+ (neu) / limit switch (new)",
        s_top_pin="4", s_in=("TB6:3", "INPUT2"), b_in=("TB6:4", "INPUT3"),
        legend_en2="reference switch",
        notes=[
            "PRÜFEN / VERIFY: SR Z (X201:6) und E-Achse (X201:16) - Signalrichtung und aktiver Pegel nie dokumentiert, als Ausgang angenommen"
            "\n      (orig. 26LS31) / signal direction and active level undocumented, treated as outputs - vor Anschluss messen / meter before connecting",
            "PRÜFEN / VERIFY: Polarität der Differenzpaare STEP1+/- und DIR1+/- (Oszilloskop) / polarity of differential pairs (scope)",
            "Sync-Bero NPN (lt. Stückliste BES 516-343-E0-X): Pull-up -R21 2k2 ½W auf 24VDC-F / NPN per parts list: pull-up required",
            "PRÜFEN / VERIFY: X201 Pins 11-15 messen / meter pins 11-15",
            "Signal-GND X201 - 7I76EU TB2:1: siehe / see =1DC1.M1 (X-Achse / X axis)",
        ],
    ),
}


def build(name):
    s = SHEETS[name]
    F = "$F"
    ops = [
        {"op": "add_folio", "id": "F"},
        {"op": "set_folio_border", "folio": F, "property": "columns", "value": "8"},
        {"op": "set_folio_border", "folio": F, "property": "column-width", "value": "150"},
        {"op": "set_folio_border", "folio": F, "property": "rows", "value": "5"},
        {"op": "set_folio_border", "folio": F, "property": "row-height", "value": "150"},
        {"op": "set_folio_border", "folio": F, "property": "display-rows", "value": "false"},
        {"op": "set_conductor_default", "folio": F, "property": "displaytext", "value": "false"},
        {"op": "set_folio", "folio": F, "property": "title", "value": s["title"]},
        {"op": "set_folio", "folio": F, "property": "author", "value": "Schörghofer"},
        {"op": "set_folio", "folio": F, "property": "plant", "value": s["plant"]},
        {"op": "set_folio", "folio": F, "property": "locmach", "value": "+1DL1"},
        {"op": "set_folio", "folio": F, "property": "folio", "value": "1"},
        {"op": "set_folio", "folio": F, "property": "filename", "value": "A6./PC/ST/D"},
        {"op": "set_folio", "folio": F, "property": "indexrev", "value": "B"},
    ]

    def el(i, path, x, y, label=None, rot=None):
        ops.append({"op": "add_element", "id": i, "folio": F, "path": path, "x": x, "y": y})
        if rot:
            ops.append({"op": "rotate_element", "folio": F, "element": "$" + i, "angle": rot})
        if label is not None:
            ops.append({"op": "set_label", "folio": F, "element": "$" + i, "label": label})

    def wire(a, ta, b, tb):
        ops.append({"op": "add_conductor", "folio": F, "from": "$" + a, "from_terminal": ta,
                    "to": "$" + b, "to_terminal": tb})

    def text(t, x, y):
        ops.append({"op": "add_text", "folio": F, "text": t, "x": x, "y": y})

    shapes = []

    def rect(x1, y1, x2, y2, style):
        sid = "sh%d" % len(shapes)
        shapes.append(1)
        ops.append({"op": "add_shape", "id": sid, "folio": F, "shape": "rectangle",
                    "x1": x1, "y1": y1, "x2": x2, "y2": y2})
        ops.append({"op": "set_shape", "folio": F, "index": "$" + sid,
                    "property": "line-style", "value": style})

    def line(x1, y1, x2, y2):
        sid = "sh%d" % len(shapes)
        shapes.append(1)
        ops.append({"op": "add_shape", "id": sid, "folio": F, "shape": "line",
                    "x1": x1, "y1": y1, "x2": x2, "y2": y2})

    X0, PITCH = 280, 40          # first signal column, pitch
    Y_A1PIN = 190                # X201 pins (terminals 180/200)
    Y_XPIN = 290                 # -X104 breakout pins (terminals 280/300)
    Y_MPIN = 470                 # 7I76EU pins (terminals 460/480)
    MB = (150, 480, 1000, 620)   # 7I76EU box
    cols = s["cols"]
    xs = [X0 + k * PITCH for k in range(len(cols))]

    # ---------------- <3> stepper-motor board -A1 (Y4A 018 000), unchanged ----------------
    rect(240, 80, 520, 180, "dashed")
    text("Y4A 018 000", 340, 92)
    text("=1DC0.M1\n-A1", 175, 100)
    text(s["a1_xref"], 155, 130)
    text("=1DC0.M1\n-A1-X201", 195, 190)
    for k, c in enumerate(cols):
        text(c[1], xs[k] - 15, 130 if k % 2 == 0 else 150)

    # ---------------- <7> ribbon breakout =1DA0.M1 -X104 (IDC16, 1:1) ----------------
    rect(240, 272, 520, 308, "dashed")
    text("=1DA0.M1\n-X104", 175, 278)
    text("IDC16 1:1  <7>", 175, 310)

    # ---------------- <4> Mesa 7I76EU =1DA0.M1 -A10 ----------------
    rect(*MB, "dashdot")
    text("=1DA0.M1\n-A10", 85, 495)
    text("Mesa 7I76EU", 500, 575)
    text("Ethernet-Step/Dir-I/O-Karte / Ethernet step/dir I/O card", 420, 592)

    # K1040: new ribbon cable X201 -> -X104 (same name as V1)
    line(250, 262, 500, 242)
    line(500, 242, 560, 242)
    text("K1040 (neu / new)", 485, 225)

    # signal columns: X201 pin -> -X104 pin -> (dot + pull-up) -> 7I76EU pin
    for k, (p201, sig, mpin, msig, pu) in enumerate(cols):
        x = xs[k]
        el("ta%d" % k, PIN, x, Y_A1PIN, p201)
        el("tx%d" % k, PIN, x, Y_XPIN, p201)
        wire("ta%d" % k, 1, "tx%d" % k, 0)
        el("tm%d" % k, PIN, x, Y_MPIN, mpin)
        text(msig, x - 15, 490 if k % 2 == 0 else 505)
        if pu is None:
            wire("tx%d" % k, 1, "tm%d" % k, 0)
            continue
        rlabel, ppin, side = pu
        rx = x + side * 60
        el("d%d" % k, DOT, x, 380)
        el("r%d" % k, RES, rx, 410, rlabel)        # A1 top y 390, A2 bottom y 430
        el("tp%d" % k, PIN, rx, Y_MPIN, ppin)
        wire("tx%d" % k, 1, "d%d" % k, 0)
        wire("d%d" % k, 1, "tm%d" % k, 0)
        wire("d%d" % k, 3 if side < 0 else 2, "r%d" % k, R_TOP)
        wire("r%d" % k, R_BOT, "tp%d" % k, 0)
        text("2k2", rx + 6, 412)
        text("+5VP", rx - 15, 490 if k % 2 else 505)
        text("<5>", rx - 30, 400)
        text("Senke / sinking", x - 15, 520 if k % 2 == 0 else 535)

    # ---------------- <2> reference switch +1DU1 -S1 ----------------
    sx = 720
    el("s1", SW, sx, 330, "+1DU1 -S1")
    el("dl", DOT, sx, 180)          # 24VDC-F: xref / limit switches / -S1
    el("xs24", XREF, sx + 30, 180, X24)
    el("ts", PIN, sx, Y_MPIN, s["s_in"][0])
    el("ds", DOT, sx, 260)          # 24VDC-F branch for the Bero pull-up
    wire("dl", 2, "xs24", 0)
    wire("dl", 1, "ds", 0)
    wire("ds", 1, "s1", 0)
    wire("s1", 1, "ts", 0)
    text(s["s_top_pin"], sx + 3, 303)
    text("1", sx + 3, 335)
    text(s["s_in"][1], sx - 15, 490)
    line(sx - 30, 445, sx + 20, 430)
    line(sx + 20, 430, sx + 60, 430)
    text(s["k_s"], sx + 20, 413)

    # ---------------- <6> end-of-travel switches (new, NC, in series) ----------------
    lx = 610
    (la, lb), (sa, sb), lpin, lin = s["limits"]
    el("l1", LIM, lx, 220, "+1DU1 " + la)    # terminals y 199 / 241
    el("l2", LIM, lx, 300, "+1DU1 " + lb)    # terminals y 279 / 321
    el("tl", PIN, lx, Y_MPIN, lpin)
    wire("dl", 3, "l1", 0)
    wire("l1", 1, "l2", 0)
    wire("l2", 1, "tl", 0)
    text(sa, lx - 30, 213)
    text(sb, lx - 30, 293)
    text(s["lim_txt"], 560, 140)
    text(lin, lx - 15, 490)
    text(s["lim_ax"] + " NC", lx - 15, 505)

    # ---------------- <1> sync Bero +1DU1 -B1 ----------------
    bx = 870
    el("b1", BERO, bx, 330, "+1DU1 -B1")
    el("tb", PIN, bx - 10, Y_MPIN, s["b_in"][0])
    el("xb24", XREF, bx + 50, 400, X24)
    el("xbg", XREF, bx + 50, 430, XGND)
    # NPN pull-up on SYXS: -R20 / -R21 2k2 1/2 W to 24VDC-F (taken from the -S1 24VDC-F branch)
    el("db", DOT, bx - 10, 390)
    el("rb", RES, sx + 50, 330, s["r_bero"])   # A1 top y 310, A2 bottom y 350
    wire("b1", 0, "db", 0)      # sw -> dot
    wire("db", 1, "tb", 0)      # dot -> input
    wire("db", 3, "rb", R_BOT)
    wire("ds", 2, "rb", R_TOP)
    text("2k2 ½W", sx + 56, 332)
    text("<5>", sx + 15, 325)
    wire("b1", 2, "xb24", 0)    # br -> 24VDC-F
    wire("b1", 1, "xbg", 0)     # bl -> GND
    text(s["b_in"][1], bx - 30, 490)
    text("SYXS", bx - 30, 505)
    line(bx - 30, 370, bx + 20, 355)
    line(bx + 20, 355, bx + 60, 355)
    text(s["k_b"], bx + 20, 338)

    # inputs note inside the box
    text("Eingänge / inputs 5-28 V (TB6)", sx - 15, 535)

    # ---------------- item markers ----------------
    text("<3>", 370, 55)
    text("<6>", lx - 10, 100)
    text("<2>", sx - 10, 100)
    text("<1>", bx - 10, 100)
    text("<4>", 560, 625)

    # ---------------- verify notes / remarks below the 7I76EU ----------------
    for k, t in enumerate(s["notes"]):
        text(t, 150, 645 + 18 * k + (12 if k > 0 else 0))

    # ---------------- legend (column 8) ----------------
    de = ["Sync-Bero", "Referenzschalter", "Schrittmotorplatine", "Mesa 7I76EU", "Pull-up-Widerstand",
          "Endschalter (neu)", "Flachband-Übergabe -X104"]
    en = ["sync-bero", s["legend_en2"], "stepper-motor board", "Mesa 7I76EU", "pull-up resistor",
          "limit switch (new)", "ribbon breakout -X104"]
    for k, t in enumerate(de):
        text("%d  %s" % (k + 1, t), 1052, 45 + 30 * k)
    for k, t in enumerate(en):
        text("%d  %s" % (k + 1, t), 1052, 345 + 30 * k)
    return ops


if __name__ == "__main__":
    for name in sys.argv[1:] or ["p20", "p22"]:
        ops = build(name)
        with open(f"{ROOT}/schematic/sheets_v2/{name}/ops.json", "w") as f:
            f.write("[\n" + ",\n".join(json.dumps(o, ensure_ascii=False) for o in ops) + "\n]\n")
        print(name, len(ops))
