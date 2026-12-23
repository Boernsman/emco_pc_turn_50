#!/usr/bin/env python3
"""Vector drawing of the serial EMCO X9A000 keyboard (Sinumerik-style machine panel and NC keypad) with the
key number of every key, as reported on RS-485 (emco_keyboards/PROTOCOL.md, "RS-485 bus as observed").

    python3 emco_keyboards/drawings/gen_x9a000_svg.py      # writes emco_x9a000.svg next to it

Layout redrawn from photos of the two fields; pictograms are replaced by short text. Key numbers in hex,
the same codes as on the USB panel X9B000 (machine keys) and the pin names key.nc-* (NC keypad) of
emco_panel.py. Manufacturer badges are left out.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(HERE, "emco_x9a000.svg")

BODY = "#3a3e43"         # dark grey front
STRIP = "#2b2e32"
BLOCK = "#25282b"
KEY = "#e4e3de"
KEY_GREY = "#b8bcbf"
KEY_BLUE = "#c9dde3"
RED = "#d8442c"
GREEN = "#2f9a57"
YELLOW = "#f2b632"
INK = "#2a2c2e"
CODE = "#c0392b"
LIGHT = "#d9dbde"
FONT = "Helvetica, Arial, sans-serif"

out = []


def add(s):
    out.append(s)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, s, size=9.0, fill=INK, weight="600", anchor="middle"):
    add('<text x="%.1f" y="%.1f" font-family="%s" font-size="%g" font-weight="%s" fill="%s" '
        'text-anchor="%s">%s</text>' % (x, y, FONT, size, weight, fill, anchor, esc(s)))


def _color(attr, c):
    """#rrggbbaa -> separate opacity attribute (older SVG renderers ignore 8-digit colours)"""
    if len(c) == 9:
        return '%s="%s" %s-opacity="%.2f"' % (attr, c[:7], attr, int(c[7:], 16) / 255.0)
    return '%s="%s"' % (attr, c)


def rect(x, y, w, h, fill, rx=4.0, stroke=None, sw=1.0):
    st = ' %s stroke-width="%g"' % (_color("stroke", stroke), sw) if stroke else ""
    add('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%g" %s%s/>' % (x, y, w, h, rx, _color("fill", fill), st))


def key(x, y, label, code, w=44, h=44, fill=KEY, ink=INK, size=9.5, unsure=False):
    """key with its top-left corner at x, y; label may have two lines separated by |"""
    rect(x, y, w, h, fill, rx=4, stroke="#00000055", sw=1)
    lines = label.split("|") if label else []
    if len(lines) == 2:
        text(x + w / 2, y + h * 0.36, lines[0], size, ink)
        add('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="0.8"/>'
            % (x + w * 0.2, y + h * 0.45, x + w * 0.8, y + h * 0.45, ink))
        text(x + w / 2, y + h * 0.66, lines[1], size, ink)
    elif lines:
        text(x + w / 2, y + h * 0.52, lines[0], size, ink)
    if code is not None:
        c = "%02X" % code + ("?" if unsure else "")
        rect(x + w - 19, y + h - 12, 18, 11, "#ffffffd0", rx=2)
        text(x + w - 10, y + h - 3.5, c, 7.5, CODE, "700")


def block(x, y, cols, rows, pitch=50, pad=5):
    rect(x - pad, y - pad, cols * pitch - (pitch - 44) + 2 * pad, rows * pitch - (pitch - 44) + 2 * pad, BLOCK, rx=3)


def dial(cx, cy, r, ticks, title, codes, start=225, end=-45):
    import math
    add('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#1c1e21" stroke="#55595e" stroke-width="2"/>' % (cx, cy, r))
    add('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#2c2f33"/>' % (cx, cy, r * 0.62))
    for i in range(ticks):
        a = math.radians(start + (end - start) * i / (ticks - 1))
        x1, y1 = cx + math.cos(a) * (r + 6), cy - math.sin(a) * (r + 6)
        x2, y2 = cx + math.cos(a) * (r + 12), cy - math.sin(a) * (r + 12)
        add('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.6"/>' % (x1, y1, x2, y2, LIGHT))
    a = math.radians(start)
    add('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="5" stroke-linecap="round"/>'
        % (cx, cy, cx + math.cos(a) * r * 0.9, cy - math.sin(a) * r * 0.9, "#ff7a45"))
    text(cx, cy + r + 30, title, 10, LIGHT)
    text(cx, cy + r + 44, codes, 9, "#ff9b70", "700")


def machine_panel(ox, oy):
    W, H = 900, 560
    rect(ox, oy, W, H, BODY, rx=10)
    text(ox + 20, oy + 28, "X9A000 machine panel", 13, LIGHT, "700", "start")
    # softkey strip
    rect(ox + 20, oy + 44, 660, 84, STRIP, rx=4)
    key(ox + 34, oy + 66, "^", 0x3A, fill=KEY_GREY, size=14)
    for i, c in enumerate((0x3B, 0x78, 0x3F, 0x7A, 0x33)):
        key(ox + 110 + i * 100, oy + 62, "softkey %d" % (i + 1), c, w=84, h=40, size=8.5)
    key(ox + 622, oy + 58, ">", 0x3C, fill=KEY_GREY, size=14)
    # block 1
    bx, by = ox + 30, oy + 190
    block(bx, by, 2, 3)
    for (c, r, lab, code, fill, ink) in ((0, 0, "SKIP", 0x80, KEY, INK), (1, 0, "DRY|RUN", 0x81, KEY, INK),
                                         (0, 1, "Single|Piece", 0x88, KEY, INK), (1, 1, "OPT.|STOP", 0x89, KEY, INK),
                                         (0, 2, "//", 0x90, RED, "white"), (1, 2, "single|block", 0x91, KEY, INK)):
        key(bx + c * 50, by + r * 50, lab, code, fill=fill, ink=ink, size=8.5)
    text(bx + 47, by + 166, "RESET = //", 8, LIGHT, "400")
    # jog block
    jx, jy = ox + 165, oy + 190
    block(jx, jy, 3, 3)
    for (c, r, lab, code) in ((0, 0, "-4", 0x83), (1, 0, "↑", 0x84), (2, 0, "↗", 0x85),
                              (0, 1, "←", 0x8B), (1, 1, "rapid", 0x8C), (2, 1, "→", 0x8D),
                              (0, 2, "↙", 0x93), (1, 2, "↓", 0x94), (2, 2, "+4", 0x95)):
        key(jx + c * 50, jy + r * 50, lab, code, size=13 if len(lab) == 1 else 9.5)
    # spindle override
    sx, sy = ox + 340, oy + 240
    block(sx, sy, 3, 1)
    for i, (lab, code) in enumerate((("←", 0x8E), ("100%", 0x8F), ("→", 0xAC))):
        key(sx + i * 50, sy, lab, code, size=13 if len(lab) == 1 else 9.5)
    text(sx + 72, sy + 64, "spindle override", 8, LIGHT, "400")
    # icon block
    ix, iy = ox + 525, oy + 175
    block(ix, iy, 3, 4)
    icons = (("screen|→", 0xA9, True), ("screen|←", 0xAA, False), ("ramp", 0xAB, False),
             ("", 0xAD, False), ("tool", 0xAE, False), ("", 0xAF, False),
             ("clamp|←", 0xB1, False), ("clamp|→", 0xB2, False), ("$", 0xB3, False),
             ("coolant", 0xB5, False), ("", 0xB6, False), ("", 0xB7, False))
    for i, (lab, code, unsure) in enumerate(icons):
        key(ix + (i % 3) * 50, iy + (i // 3) * 50, lab, code, size=8, unsure=unsure)
    # bottom row
    bottom = ((30, "CYCLE|STOP", 0xA0, RED), (80, "CYCLE|START", 0xA1, GREEN), (165, "FEED|STOP", 0xA3, RED),
              (265, "FEED|START", 0xA5, GREEN), (370, "SPINDLE|STOP", 0xA6, RED), (470, "SPINDLE|START", 0xB8, GREEN),
              (575, "AUX|OFF", 0xB9, RED), (675, "AUX|ON", 0xBB, GREEN))
    for x, lab, code, fill in bottom:
        key(ox + x, oy + 430, lab, code, w=48, h=48, fill=fill, ink="white", size=7.5)
    # knobs
    dial(ox + 800, oy + 210, 58, 12, "mode selector", "FE 20 … FE 2B")
    dial(ox + 800, oy + 400, 52, 20, "feed override", "FE 01 … FE 17")
    return W, H


def keypad(ox, oy):
    W, H = 360, 560
    rect(ox, oy, W, H, BODY, rx=10)
    text(ox + 20, oy + 28, "X9A000 NC keypad", 13, LIGHT, "700", "start")
    grid = (("%", 0x22), ("/", 0x68), ("N", 0x6E), ("G", 0x67), ("⇧", 0x5F),
            ("7|X", 0x60), ("8|Y", 0x59), ("9|Z", 0x65), ("Q", 0x61), ("÷|@", 0x62),
            ("4|I", 0x5A), ("5|J", 0x1D), ("6|K", 0x1A), ("U", 0x5E), ("*|A", 0x21),
            ("1|F", 0x2B), ("2|D", 0x2C), ("3|L", 0x19), ("P", 0x6F), ("−|R", 0x29),
            ("+/−|M", 0x09), ("0|S", 0x10), (".|T", 0x0A), ("=|H", 0x0C), ("+|LF", 0x0E))
    gx, gy = ox + 60, oy + 50
    block(gx, gy, 5, 5)
    for i, (lab, code) in enumerate(grid):
        letters_only = "|" not in lab and lab.isalpha() and len(lab) == 1
        key(gx + (i % 5) * 50, gy + (i // 5) * 50, lab, code,
            fill=KEY_GREY if (letters_only or lab in ("%", "/")) else KEY, size=10)
    ex, ey = ox + 60, oy + 315
    for i, (lab, code, fill) in enumerate((("//", 0x56, KEY_GREY), ("delete", 0x14, KEY_GREY),
                                           ("alter", 0x50, KEY_GREY))):
        key(ex + i * 50, ey, lab, code, fill=fill, size=8.5)
    key(ex + 200, ey, "input", 0x13, fill=YELLOW, size=8.5)
    lx, ly = ox + 60, oy + 400
    block(lx, ly, 2, 3)
    for i, (lab, code) in enumerate((("←", 0x53), ("→", 0x15), ("↑", 0x6C), ("↓", 0x6B),
                                     ("page|back", 0x03), ("page|fwd", 0x05))):
        key(lx + (i % 2) * 50, ly + (i // 2) * 50, lab, code,
            fill=KEY_BLUE if i < 4 else KEY, size=13 if len(lab) == 1 else 8)
    rx_, ry = ox + 210, oy + 400
    block(rx_, ry, 2, 3)
    for i, (lab, code) in enumerate((("1…n", 0x37), ("", 0x6A), ("⊖", 0x25), ("▶|", 0x36),
                                     ("view", 0x41), ("◇|", 0x0B))):
        key(rx_ + (i % 2) * 50, ry + (i // 2) * 50, lab, code, size=11 if len(lab) <= 2 else 8.5)
    return W, H


def main():
    m_w, m_h = machine_panel(10, 10)
    k_w, k_h = keypad(10 + m_w + 20, 10)
    W, H = 10 + m_w + 20 + k_w + 10, 10 + max(m_h, k_h) + 40
    text(20, H - 16, "Red: key number (hex), see PROTOCOL.md. Machine keys have the same codes as the "
         "USB panel X9B000; NC keypad = pins key.nc-* in emco_panel.py. A9? = not confirmed.",
         9, "#55595e", "400", "start")
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">\n'
           '<rect width="%d" height="%d" fill="#f4f4f2"/>\n%s\n</svg>\n' % (W, H, W, H, W, H, "\n".join(out)))
    with open(OUT, "w") as f:
        f.write(svg)
    print(OUT)


if __name__ == "__main__":
    main()
