# Shared Klemmenplan (terminal-strip) form for sheets p24/p25/p26.
# V2 copy (schematic/sheets_v2): adds an optional Bemerkung per row and extra set_folio ops.
# Drawn directly in folio coordinates (1200 x 750 drawing area). The layout follows the
# scan (p26 measured), with the empty cable grids slightly narrowed so the 9 pt
# Querverweis texts fit their column.
import json

TX, TY = -4, -2.5   # add_text x,y = top-left of text box; glyphs start ~4 px in
CH = 5.6            # avg char width at 9 pt (measured on export)
LH = 14             # line height at 9 pt
THICK = "2"

# ---- geometry (folio px) ----
TOP, BOT = 23, 736
HDR = 142                         # bottom of the header rows (all blocks)
NROWS = 40
RH = (BOT - HDR) / NROWS          # 14.85
# left cable block
L0, LG, LNR, LAD = 8, 128, 158, 230         # grid 8..128 (10 cells), Nr.Typ 128..158, Aderbez 158..230
# centre: Anschlussleiste
C0, CQ, CC, CK, CN, C1 = 242, 392, 476, 502, 562, 716
CT, CVN = 67, 98                  # title row bottom, von/nach row bottom
# right cable block
R0, RNR, RG, R1 = 728, 800, 830, 950        # Aderbez 728..800, Nr.Typ 800..830, grid 830..950
# Bemerkung
B0, B1, BT = 962, 1180, 51


def build(header, data, jumpers, extra_folio=()):
    """header: (title, author, plant, locmach, folio, filename, strip_name)
    data: list of (row, von, quer, klnr, nach[, bemerkung])
    jumpers: list of (first_row, last_row) bridged with a jumper line"""
    title, author, plant, locmach, folio, filename, strip = header
    ops = [{"op": "add_folio", "id": "F"}]

    def o(**k):
        k.setdefault("folio", "$F"); ops.append(k)
    for p, v in [("columns", "8"), ("column-width", "150"), ("rows", "5"), ("row-height", "150"),
                 ("display-rows", "false")]:
        o(op="set_folio_border", property=p, value=v)
    o(op="set_conductor_default", property="displaytext", value="false")
    for p, v in [("title", title), ("author", author), ("plant", plant), ("locmach", locmach),
                 ("folio", folio), ("filename", filename)]:
        o(op="set_folio", property=p, value=v)

    nt = [0]
    def text(s, x, y, rot=0):
        nt[0] += 1; tid = "t%d" % nt[0]
        o(op="add_text", id=tid, text=s, x=round(x, 1), y=round(y, 1))
        if rot: o(op="rotate_text", index="$" + tid, angle=rot)
    def text_left(s, xl, yc):
        text(s, xl + TX, yc - LH / 2 + TY)
    def text_center(s, xc, yc):
        text(s, xc - CH * len(s) / 2 + TX, yc - LH / 2 + TY)
    def text_vert(s, xc, ybottom):     # reads bottom->top
        text(s, xc - LH / 2 + TY, ybottom - TX, 270)

    ns = [0]
    def shape(kind, x1, y1, x2, y2, width=None, fill=None):
        ns[0] += 1; sid = "s%d" % ns[0]
        o(op="add_shape", id=sid, shape=kind, x1=round(x1, 1), y1=round(y1, 1), x2=round(x2, 1), y2=round(y2, 1))
        if width: o(op="set_shape", index="$" + sid, property="width", value=width)
        if fill: o(op="set_shape", index="$" + sid, property="fill", value=fill)
    def line(x1, y1, x2, y2, width=None): shape("line", x1, y1, x2, y2, width)
    def rect(x1, y1, x2, y2, width=None): shape("rectangle", x1, y1, x2, y2, width)

    rows = [HDR + i * RH for i in range(NROWS + 1)]
    def rc(i): return HDR + (i + 0.5) * RH

    # ---------- left cable block ----------
    rect(L0, TOP, LAD, BOT, THICK)
    for i in range(1, 11):
        line(L0 + i * (LG - L0) / 10, TOP, L0 + i * (LG - L0) / 10, BOT)
    line(LNR, TOP, LNR, HDR)
    for y in rows[:-1]:
        line(L0, y, LAD, y)
    text_vert("Nr. Typ Querschn.", LG + 9, HDR - 6)
    text_vert("Kabel", LG + 23, HDR - 40)
    text_center("Aderbe-", (LNR + LAD) / 2, HDR - 26)
    text_center("zeichnung", (LNR + LAD) / 2, HDR - 11)

    # ---------- centre: Anschlussleiste ----------
    rect(C0, TOP, C1, BOT, THICK)
    line(C0, CT, C1, CT)
    line(C0, CVN, CQ, CVN)
    line(CN, CVN, C1, CVN)
    for x in (CQ, CC, CK, CN):
        line(x, CT, x, BOT)
    for y in rows[:-1]:
        line(C0, y, C1, y)
    text_left("Anschlußleiste", C0 + 70, (TOP + CT) / 2)
    text_left(strip, C0 + 230, (TOP + CT) / 2)
    text_center("von", (C0 + CQ) / 2, (CT + CVN) / 2)
    text_center("nach", (CN + C1) / 2, (CT + CVN) / 2)
    text_left("=Anlage+Ort-BMK:Anschl", C0 + 3, HDR - 11)
    text_left("=Anlage+Ort-BMK:Anschl", CN + 3, HDR - 11)
    text_center("Quer-", (CQ + CC) / 2, HDR - 24)
    text_center("verweis", (CQ + CC) / 2, HDR - 12)
    text_left("Klemmen-", CK + 2, HDR - 24)
    text_center("Nr.", (CK + CN) / 2, HDR - 12)
    # terminal circles in every row
    for i in range(NROWS):
        cx, cy = CC + 7, rc(i)
        shape("ellipse", cx - 3, cy - 3, cx + 3, cy + 3)
    # jumpers: vertical line with a dot on every bridged row
    JX = CC + 18
    for a, b in jumpers:
        line(JX, rc(a), JX, rc(b))
        for i in range(a, b + 1):
            shape("ellipse", JX - 2, rc(i) - 2, JX + 2, rc(i) + 2, fill="black")
    for row in data:
        r, von, quer, klnr, nach = row[:5]
        if len(row) > 5 and row[5]: text_left(row[5], B0 + 4, rc(r))
        if von: text_left(von, C0 + 5, rc(r))
        if quer: text_left(quer, CQ + 4, rc(r))
        if klnr: text_center(klnr, (CK + CN) / 2, rc(r))
        if nach: text_left(nach, CN + 5, rc(r))

    # ---------- right cable block ----------
    rect(R0, TOP, R1, BOT, THICK)
    line(RNR, TOP, RNR, HDR)
    line(RG, TOP, RG, BOT)
    for i in range(1, 10):
        line(RG + i * (R1 - RG) / 10, TOP, RG + i * (R1 - RG) / 10, BOT)
    for y in rows[:-1]:
        line(R0, y, R1, y)
    text_center("Aderbe-", (R0 + RNR) / 2, HDR - 26)
    text_center("zeichnung", (R0 + RNR) / 2, HDR - 11)
    text_vert("Nr. Typ Querschn.", RNR + 9, HDR - 6)
    text_vert("Kabel", RNR + 23, HDR - 40)

    # ---------- Bemerkung ----------
    rect(B0, TOP, B1, BOT, THICK)
    line(B0, BT, B1, BT)
    line(B0, HDR, B1, HDR)
    text_center("Bemerkung", (B0 + B1) / 2, (TOP + BT) / 2)
    text_center("Funktionstext", (B0 + B1) / 2, HDR - 14)
    for k, v in extra_folio: o(op="set_folio", property=k, value=v)
    return ops


def write(ops, path):
    json.dump(ops, open(path, "w"), ensure_ascii=False, indent=0)
    print(path, len(ops))
