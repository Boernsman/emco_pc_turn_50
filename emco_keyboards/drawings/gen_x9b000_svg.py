#!/usr/bin/env python3
"""Vector drawing of the EMCO X9B000 machine keyboard (the Sinumerik 840D/810D-style machine panel),
redrawn from a photo, with the bitcrush logo in place of the Siemens badge.

    python3 emco_keyboards/drawings/gen_x9b000_svg.py   # writes emco_x9b000.svg and
                                                        # emco_x9b000_codes.svg (USB key codes) next to it

Layout traced from the photo (1 unit = 1.6 photo px); the pictograms of the machine-function keys are
simplified. The codes variant prints each key's code of the USB protocol (report 64 <code> 11/10)
and the LED position (command 02 <code> <state>), see emco_keyboards/PROTOCOL.md.
"""
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
BRANDING = os.path.join(REPO, "linuxcnc", "emco_pc_turn50_7i76eu", "branding")
LOGO = os.path.join(BRANDING, "bitcrush_logo.svg")

W, H = 1200, 400
F = 0.625                                   # photo px -> svg units


def P(x, y):
    """photo coordinates (IMG_1388, 2000 px wide) -> svg"""
    return (x - 60) * F, (y - 490) * F


BODY = "#e8e7e2"
BAND = "#8d9092"
STRIP = "#2e3236"
BLOCK = "#33373b"
KEY = "#dcdcd8"
KEY_EDGE = "#9b9b97"
SOFT = "#c9b968"                            # olive-yellow softkeys
GREY_KEY = "#b9bdbf"
RED = "#d8442c"
GREEN = "#2f9a57"
INK = "#2a2c2e"
ORANGE = "#ff5f1f"

out = []


def add(s):
    out.append(s)


def rect(x, y, w, h, fill, rx=3.0, stroke=None, sw=1.0, extra="", opacity=None, stroke_opacity=None):
    st = ' stroke="%s" stroke-width="%g"' % (stroke, sw) if stroke else ""
    if opacity is not None:
        st += ' fill-opacity="%g"' % opacity
    if stroke_opacity is not None:
        st += ' stroke-opacity="%g"' % stroke_opacity
    add('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%g" fill="%s"%s%s/>'
        % (x, y, w, h, rx, fill, st, extra))


def text(x, y, s, size=8.0, fill=INK, weight="600", anchor="middle", family="Helvetica, Arial, sans-serif",
         extra=""):
    add('<text x="%.1f" y="%.1f" font-family="%s" font-size="%g" font-weight="%s" fill="%s" '
        'text-anchor="%s"%s>%s</text>' % (x, y, family, size, weight, fill, anchor, extra, s))


# ------------------------------------------------------------------ pictograms (centred at 0,0, ~±9)
def icon(name, color=INK):
    s = 'fill="none" stroke="%s" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"' % color
    f = 'fill="%s"' % color
    return {
        "rapid": '<path %s d="M-9,0 C-6,-8 -3,-8 0,0 S6,8 9,0"/>' % s,
        "ref": '<circle %s r="6"/><path %s d="M-9,0H9M0,-9V9"/><path %s d="M0,0V-6A6,6 0 0 1 6,0Z"/>'
               '<path %s d="M0,0V6A6,6 0 0 1 -6,0Z"/>' % (s, s, f, f),
        "left": '<path %s d="M9,0H-8M-3,-5L-8,0L-3,5"/><rect %s x="-10" y="-7" width="20" height="14" rx="1"/>' % (s, s),
        "right": '<path %s d="M-9,0H8M3,-5L8,0L3,5"/><rect %s x="-10" y="-7" width="20" height="14" rx="1"/>' % (s, s),
        "stop": '<circle fill="none" stroke="#fff" stroke-width="1.4" r="7"/><path fill="#fff" d="M-4,-2H4L0,4Z"/>',
        "start": '<path fill="none" stroke="#fff" stroke-width="1.4" d="M0,-8L8,0L0,8L-8,0Z"/><path fill="#fff" d="M-2,-3L3,0L-2,3Z"/>',
        "feedstop": '<path fill="none" stroke="#fff" stroke-width="1.2" d="M-10,2l2,-4l2,4l2,-4l2,4"/>'
                    '<circle fill="none" stroke="#fff" stroke-width="1.2" cx="5" r="5"/><path fill="#fff" d="M2,-1H8L5,3Z"/>',
        "feedstart": '<path fill="none" stroke="#fff" stroke-width="1.2" d="M-10,2l2,-4l2,4l2,-4l2,4"/>'
                     '<path fill="none" stroke="#fff" stroke-width="1.2" d="M5,-5L10,0L5,5L0,0Z"/><path fill="#fff" d="M4,-2L7,0L4,2Z"/>',
        "spstop": '<rect fill="none" stroke="#fff" stroke-width="1.2" x="-10" y="-3" width="7" height="6"/><path stroke="#fff" stroke-width="1.2" d="M-3,0H0"/>'
                  '<circle fill="none" stroke="#fff" stroke-width="1.2" cx="5" r="5"/><path fill="#fff" d="M2,-1H8L5,3Z"/>',
        "spstart": '<rect fill="none" stroke="#fff" stroke-width="1.2" x="-10" y="-3" width="7" height="6"/><path stroke="#fff" stroke-width="1.2" d="M-3,0H0"/>'
                   '<path fill="none" stroke="#fff" stroke-width="1.2" d="M5,-5L10,0L5,5L0,0Z"/><path fill="#fff" d="M4,-2L7,0L4,2Z"/>',
        "chuck_open": '<rect %s x="-8" y="-7" width="11" height="14"/><path %s d="M-8,4H3"/><rect %s x="5" y="-3" width="4" height="6"/>' % (s, s, f),
        "chuck_close": '<rect %s x="-8" y="-7" width="7" height="14"/><rect %s x="1" y="-7" width="7" height="14"/><rect %s x="-1" y="-2" width="2" height="4"/>' % (s, s, f),
        "conveyor": '<path %s d="M-9,6H-3L3,-4H9M-6,6V2M0,1V-3"/><path %s d="M5,-7L9,-4L5,-1"/>' % (s, s),
        "turret": '<rect %s x="-7" y="-8" width="14" height="16"/><path %s d="M-7,-2H2V8M2,-2L7,-6"/>' % (s, s),
        "tail_back": '<path %s d="M-1,-5H8V5H-1Z"/><path %s d="M-2,0L-9,-4V4Z"/><path %s d="M3,-2V2"/>' % (s, f, s),
        "tail_fwd": '<path %s d="M-8,-5H1V5H-8Z"/><path %s d="M2,0L9,-4V4Z"/><path %s d="M-3,-2V2"/>' % (s, f, s),
        "door": '<rect %s x="-7" y="-8" width="14" height="16"/><path %s d="M-3,-4L3,4M3,-4V-1M-3,4V1"/>' % (s, s),
        "coolant": '<path %s d="M-8,-4H2V2M-4,-4V-7H6V-4"/><path %s d="M2,5c0,2 3,2 3,0c0,-1 -1.5,-3 -1.5,-3S2,4 2,5Z"/><path %s d="M-2,8h8"/>' % (s, f, s),
        "reset": '<path stroke="#fff" stroke-width="3" d="M-9,9L9,-9"/>',
    }[name]


def key(cx, cy, w=24.0, h=24.0, fill=KEY, label=None, ic=None, code=None, led=True, size=7.5, icolor=INK,
        codes=False):
    x, y = cx - w / 2, cy - h / 2
    rect(x + 1, y + 1.5, w, h, "#000000", rx=3, opacity=0.25)
    dark = fill not in (KEY, GREY_KEY)
    rect(x, y, w, h, fill, rx=3, stroke="#000000" if dark else KEY_EDGE, sw=0.8,
         stroke_opacity=0.35 if dark else None)
    if led:
        add('<circle cx="%.1f" cy="%.1f" r="1.6" fill="#7d8a80" stroke="#5a645c" stroke-width="0.4"/>'
            % (x + 4, y + 4))
    if ic:
        add('<g transform="translate(%.1f %.1f) scale(%.2f)">%s</g>' % (cx, cy + 1, w / 26.0, icon(ic, icolor)))
    if label:
        lines = label.split("|")
        for i, ln in enumerate(lines):
            text(cx, cy + 3 + (i - (len(lines) - 1) / 2) * (size + 1), ln, size=size, fill=icolor)
    if codes and code is not None:
        text(cx, y + h + 8.5, "%02X" % code, size=7, fill=ORANGE, weight="700",
             family="Menlo, DejaVu Sans Mono, monospace")


def logo(x, y, height):
    svg = open(LOGO).read()
    m = re.search(r"<svg[^>]*>(.*)</svg>", svg, re.S)
    assert m, "no <svg> element in " + LOGO
    inner = m.group(1).replace("cls-1", "bc-logo")
    # the artwork does not fill the logo's viewBox (0 0 285.65 101.46): crop to the drawn area
    cx0, cy0, cw, ch = 30, 30, 226, 42
    k = height / ch
    width = cw * k
    add('<g transform="translate(%.2f %.2f) scale(%.4f) translate(%g %g)">%s</g>'
        % (x, y, k, -cx0, -cy0, inner))
    return width


def dial(cx, cy, r, labels, pointer, knob_r, angle0=215.0, angle1=-40.0, label_r=None, size=7.0,
         pointer_angle=None):
    label_r = label_r or r
    n = len(labels)
    angs = [angle0 + (angle1 - angle0) * i / (n - 1) for i in range(n)]
    for a, lab in zip(angs, labels):
        rad = math.radians(a)
        tx, ty = cx + (knob_r + 8) * math.cos(rad), cy - (knob_r + 8) * math.sin(rad)
        add('<circle cx="%.1f" cy="%.1f" r="1.1" fill="#d8d8d8"/>' % (tx, ty))
        if lab:
            lx, ly = cx + label_r * math.cos(rad), cy - label_r * math.sin(rad)
            if lab.startswith("@"):
                add('<g transform="translate(%.1f %.1f) scale(0.7)">%s</g>' % (lx, ly, icon(lab[1:], "#e6e6e6")))
            else:
                text(lx, ly + size / 3, lab, size=size, fill="#e6e6e6", weight="500")
    # knob
    add('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#1b1c1d"/>' % (cx + 1.5, cy + 2.5, knob_r))
    add('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="url(#knob)"/>' % (cx, cy, knob_r))
    for i in range(36):
        a = math.radians(i * 10)
        add('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#2c2d2f" stroke-width="1"/>'
            % (cx + (knob_r - 3) * math.cos(a), cy + (knob_r - 3) * math.sin(a),
               cx + knob_r * math.cos(a), cy + knob_r * math.sin(a)))
    pa = math.radians(pointer_angle if pointer_angle is not None else angs[0])
    px, py = cx + (knob_r * 0.62) * math.cos(pa), cy - (knob_r * 0.62) * math.sin(pa)
    add('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="#000000" stroke-opacity="0.4" stroke-width="0.8"/>'
        % (px, py, knob_r * 0.17, pointer))


def build(codes=False):
    out.clear()
    add('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">' % (W, H, W * 2, H * 2))
    add('<defs><style>.bc-logo{fill:%s;stroke-width:0}</style>'
        '<radialGradient id="knob" cx="40%%" cy="35%%" r="70%%"><stop offset="0" stop-color="#3a3c3f"/>'
        '<stop offset="1" stop-color="#121314"/></radialGradient>'
        '<linearGradient id="body" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#efeeea"/>'
        '<stop offset="1" stop-color="#dcdbd5"/></linearGradient></defs>' % ORANGE)
    # body, grey band, softkey strip
    rect(0, 0, W, H, "url(#body)", rx=14, stroke="#bdbcb6", sw=1.5)
    rect(0, 19, W, 140, BAND, rx=0)
    x0, y0 = P(175, 555)
    x1, y1 = P(1095, 722)
    rect(x0, y0, x1 - x0, y1 - y0, STRIP, rx=6)
    # strip header: bitcrush logo instead of the Siemens badge, machine name instead of the series name
    logo(x0 + 18, y0 + 7, 17)
    text(x1 - 14, y0 + 24, "EMCO PC TURN 50", size=9.5, fill="#e6e6e6", weight="500", anchor="end",
         extra=' letter-spacing="0.6"')
    for sx, sy in ((405, 575), (875, 585)):                    # the two cover screws
        cx, cy = P(sx, sy)
        add('<circle cx="%.1f" cy="%.1f" r="7.5" fill="#1d1e20"/><circle cx="%.1f" cy="%.1f" r="5.5" fill="#3b3d40"/>'
            '<path d="M%.1f,%.1fl8,-3" stroke="#151617" stroke-width="1.6"/>' % (cx, cy, cx, cy, cx - 4, cy + 1.5))
    # top row: M, recall, F1..F8, etc, menu select
    ky = P(0, 645)[1]
    top = [(225, "M", None, GREY_KEY, 0x3A, 25), (280, None, "up", GREY_KEY, 0x39, 25)]
    fx = [350, 432, 514, 597, 680, 763, 846, 928]
    fcodes = [0x7F, 0x7E, 0x78, 0x7D, 0x79, 0x7A, 0x7B, 0x7C]
    for i, (x, c) in enumerate(zip(fx, fcodes)):
        top.append((x, None, None, SOFT, c, 33))
        text(P(x, 0)[0], ky - 19, "F%d" % (i + 1), size=6.5, fill="#d7d7d7", weight="500")
    top += [(997, None, "gt", "#d4d6d6", 0x38, 25), (1052, None, "menu", "#b8c6c9", 0x3C, 25)]
    for x, lab, ic, fill, code, w in top:
        cx = P(x, 0)[0]
        key(cx, ky, w=w, h=27, fill=fill, label=lab, code=code, led=False, codes=codes, size=10)
        if ic == "up":
            add('<path d="M%.1f,%.1fl6,-8l6,8" fill="none" stroke="%s" stroke-width="1.4"/>' % (cx - 6, ky + 4, INK))
        elif ic == "gt":
            add('<path d="M%.1f,%.1fl10,6l-10,6" fill="none" stroke="%s" stroke-width="1.4"/>' % (cx - 5, ky - 6, INK))
        elif ic == "menu":
            add('<rect x="%.1f" y="%.1f" width="14" height="12" rx="3" fill="none" stroke="%s" stroke-width="1.2"/>'
                '<path d="M%.1f,%.1fh8M%.1f,%.1fh8" stroke="%s" stroke-width="1.2"/>'
                % (cx - 7, ky - 6, INK, cx - 4, ky - 2, cx - 4, ky + 2, INK))

    # key blocks: (block rect in photo px, columns, rows, keys)
    rows = [755, 812, 870, 928]
    blocks = [
        ((198, 722, 352, 990), [237, 313], [
            [("SKIP", None, KEY, 0x80), ("DRY|RUN", None, KEY, 0x81)],
            [("1x", None, KEY, 0x88), ("OPT|STOP", None, KEY, 0x89)],
            [(None, "reset", RED, 0x90), ("SBL", None, KEY, 0x91)],
            [(None, None, KEY, 0x98), (None, None, KEY, 0x99)]],
         [(230, "stop", RED, 0xA0), (288, "start", GREEN, 0xA1)]),
        ((355, 728, 565, 990), [410, 467, 525], [
            [(None, None, KEY, 0x83), ("+X", None, KEY, 0x84), ("+C", None, KEY, 0x85)],
            [("−Z", None, KEY, 0x8B), (None, "rapid", KEY, 0x8C), ("+Z", None, KEY, 0x8D)],
            [("−C", None, KEY, 0x93), ("−X", None, KEY, 0x94), (None, None, KEY, 0x95)],
            [(None, None, KEY, 0x9B), (None, "ref", KEY, 0x9C), (None, None, KEY, 0x9D)]],
         [(390, "feedstop", RED, 0xA3), (505, "feedstart", GREEN, 0xA5)]),
        ((573, 733, 778, 990), [627, 685, 742], [
            [(None, None, KEY, 0x86), (None, None, KEY, 0x87), (None, None, KEY, 0xA8)],
            [(None, "left", KEY, 0x8E), ("100%", None, KEY, 0x8F), (None, "right", KEY, 0xAC)],
            None,
            [(None, None, KEY, 0x9E), (None, None, KEY, 0x9F), (None, None, KEY, 0xB4)]],
         [(608, "spstop", RED, 0xA6), (727, "spstart", GREEN, 0xB8)]),
        ((793, 738, 988, 990), [838, 893, 950], [
            [(None, "chuck_open", KEY, 0xA9), (None, "chuck_close", KEY, 0xAA), (None, "conveyor", KEY, 0xAB)],
            [(None, None, KEY, 0xAD), (None, "turret", KEY, 0xAE), (None, None, KEY, 0xAF)],
            [(None, "tail_back", KEY, 0xB1), (None, "tail_fwd", KEY, 0xB2), (None, "door", KEY, 0xB3)],
            [(None, "coolant", KEY, 0xB5), (None, None, KEY, 0xB6), (None, None, KEY, 0xB7)]],
         [(828, "AUX", RED, 0xB9), (945, "AUX", GREEN, 0xBB)]),
    ]
    for (bx0, by0, bx1, by1), cols, grid, bottom in blocks:
        ax, ay = P(bx0, by0)
        bx, byy = P(bx1, by1)
        rect(ax, ay, bx - ax, byy - ay, BLOCK, rx=5)
        for r, row in enumerate(grid):
            if row is None:
                continue
            for c, (lab, ic, fill, code) in enumerate(row):
                kx, kyy = P(cols[c], rows[r] + (8 if bx0 > 560 else 0))
                key(kx, kyy, label=lab, ic=ic, fill=fill, code=code, codes=codes,
                    icolor="#ffffff" if fill == RED else INK)
        for x, what, fill, code in bottom:
            kx, kyy = P(x, 995)
            if what == "AUX":
                key(kx, kyy, w=24, h=24, fill=fill, label="AUX", code=code, codes=codes, icolor="#ffffff", size=7)
            else:
                key(kx, kyy, w=24, h=24, fill=fill, ic=what, code=code, codes=codes, icolor="#ffffff")

    # mode selector (12 positions) and feed override (23 positions)
    for (x0p, y0p, x1p, y1p) in ((1090, 742, 1362, 1008), (1373, 748, 1662, 1015)):
        ax, ay = P(x0p, y0p)
        bx, byy = P(x1p, y1p)
        rect(ax, ay, bx - ax, byy - ay, BLOCK, rx=5)
    cx, cy = P(1236, 868)
    mode = ["@ref", "→", "EDIT", "AUTO", "MDA", "TEACH", "1", "10", "100", "1000", "10.000", "↻"]
    dial(cx, cy, 64, mode, "#c8a25a", 40, angle0=222, angle1=-38, label_r=66, size=7,
         pointer_angle=222)
    if codes:
        text(cx, cy + 66, "64 &lt;pos 00..0B&gt; 41", size=7, fill=ORANGE, weight="700",
             family="Menlo, DejaVu Sans Mono, monospace")
    cx, cy = P(1520, 872)
    ovr = ["0", "1", "2", "4", "6", "8", "10", "20", "", "40", "", "60", "70", "", "80", "", "90", "",
           "100", "", "110", "", "120"]
    dial(cx, cy, 64, ovr, "#d42a2a", 40, angle0=222, angle1=-38, label_r=64, size=7,
         pointer_angle=222 + (-38 - 222) * 18 / 22)
    text(cx, cy + 57, "% FEED", size=7.5, fill="#e6e6e6", weight="600")
    if codes:
        text(cx, cy + 66, "64 &lt;pos 00..16&gt; 81", size=7, fill=ORANGE, weight="700",
             family="Menlo, DejaVu Sans Mono, monospace")
    # maker's name plate
    ex, ey = P(1833, 1018)
    text(ex, ey, "emco", size=30, fill="#d71f26", weight="900", family="Arial Black, Helvetica, Arial, sans-serif",
         extra=' letter-spacing="-0.5"')
    if codes:
        text(16, H - 12, "USB 05bd:1379 · key: 64 &lt;code&gt; 11 pressed / 10 released · LED: 02 &lt;code&gt; 11 on / 10 off"
             " · frame [cmd a b (cmd+a+b) mod 253]", size=7.5, fill="#555", weight="500", anchor="start",
             family="Menlo, DejaVu Sans Mono, monospace")
    add("</svg>")
    return "\n".join(out)


def main():
    for codes, name in ((False, "emco_x9b000.svg"), (True, "emco_x9b000_codes.svg")):
        path = os.path.join(HERE, name)
        with open(path, "w") as f:
            f.write(build(codes))
        print(path)


if __name__ == "__main__":
    main()
