import os as _os, pathlib as _pl
ROOT_DIR = str(next(p for p in _pl.Path(__file__).resolve().parents if (p / "schematic" / "tools" / "assemble.py").exists()))
"""Tiny helper to write QElectroTech .elmt files and qet_edit ops (used by p10/p11 gen.py)."""
import json, math, shutil, uuid
from pathlib import Path
from xml.sax.saxutils import quoteattr

ROOT = Path(ROOT_DIR)
LOCAL_DIR = ROOT / "schematic/qet_elements/emco_pc_turn_50"
APP_DIR = Path(_os.path.expanduser("~/Library/Application Support/QElectroTech/QElectroTech/elements/emco_pc_turn_50"))
NS = uuid.UUID("6f1c2b1e-9a51-4d1e-8c0e-0b6a3e5d2f11")


def uid(*parts):
    return "{" + str(uuid.uuid5(NS, "/".join(str(p) for p in parts))).upper() + "}"


def font(size=8, bold=False):
    return f"Liberation Sans,{size},-1,5,{75 if bold else 50},0,0,0,0,0,{'Bold' if bold else 'Regular'}"


def st(style="normal", weight="normal", fill="none"):
    return f"line-style:{style};line-weight:{weight};filling:{fill};color:black"


class Elmt:
    def __init__(self, name, title):
        self.name, self.title = name, title
        self.parts, self.terms = [], []
        self.pts = []
        self.n = 0

    def _u(self):
        self.n += 1
        return uid(self.name, "part", self.n)

    def line(self, x1, y1, x2, y2, style="normal", weight="normal"):
        self.pts += [(x1, y1), (x2, y2)]
        self.parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" end1="none" end2="none" '
                          f'length1="1.5" length2="1.5" style="{st(style, weight)}" antialias="false"/>')

    def rect(self, x, y, w, h, style="normal", fill="none"):
        self.pts += [(x, y), (x + w, y + h)]
        self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" style="{st(style, fill=fill)}" antialias="false"/>')

    def ellipse(self, x, y, w, h, fill="none"):
        self.pts += [(x, y), (x + w, y + h)]
        self.parts.append(f'<ellipse x="{x}" y="{y}" width="{w}" height="{h}" style="{st(fill=fill)}" antialias="true"/>')

    def dot(self, x, y, r=2.5):
        self.ellipse(x - r, y - r, 2 * r, 2 * r, fill="black")

    def arc(self, x, y, w, h, start, angle):
        self.pts += [(x, y), (x + w, y + h)]
        self.parts.append(f'<arc x="{x}" y="{y}" width="{w}" height="{h}" start="{start}" angle="{angle}" '
                          f'style="{st()}" antialias="true"/>')

    def poly(self, pts, fill="none", closed=True):
        self.pts += pts
        a = " ".join(f'x{i+1}="{x}" y{i+1}="{y}"' for i, (x, y) in enumerate(pts))
        self.parts.append(f'<polygon {a} closed="{"true" if closed else "false"}" style="{st(fill=fill)}" antialias="true"/>')

    def text(self, x, y, s, size=7, bold=False):
        # static text, (x, y) = baseline left
        self.pts += [(x, y - size), (x + 0.6 * size * len(s), y)]
        self.parts.append(f'<text x="{x}" y="{y}" text={quoteattr(s)} font="{font(size, bold)}" color="#000000"/>')

    def dyn(self, x, y, s="", info=None, size=8, rot=0, bold=False, align="AlignLeft"):
        # dynamic text, (x, y) = top-left of its box; info=None -> fixed user text
        self.n += 1
        src = f'text_from="ElementInfo"' if info else 'text_from="UserText"'
        tail = f"<text></text><info_name>{info}</info_name>" if info else f"<text>{s}</text>"
        self.pts += [(x, y)]
        self.parts.append(
            f'<dynamic_text x="{x}" y="{y}" z="5" text_width="-1" Halignment="{align}" Valignment="AlignTop" '
            f'frame="false" rotation="{rot}" keep_visual_rotation="false" {src} uuid="{uid(self.name, "dyn", self.n)}" '
            f'font="{font(size, bold)}">{tail}</dynamic_text>')

    def label(self, x, y, size=9, bold=False, align="AlignLeft"):
        self.dyn(x, y, info="label", size=size, bold=bold, align=align)

    def term(self, key, x, y, orient):
        u = uid(self.name, "term", key)
        self.pts.append((x, y))
        self.terms.append((key, x, y, orient, u))
        return u

    def t(self, key):
        for k, *_rest, u in self.terms:
            if k == key:
                return u
        raise KeyError(key)

    def xml(self):
        xs = [p[0] for p in self.pts]; ys = [p[1] for p in self.pts]
        x0 = math.floor(min(xs)) - 2; y0 = math.floor(min(ys)) - 2
        x1 = math.ceil(max(xs)) + 2; y1 = math.ceil(max(ys)) + 2
        body = "\n".join(self.parts)
        terms = "\n".join(f'<terminal uuid="{u}" name="{k}" x="{x}" y="{y}" orientation="{o}" type="Generic"/>'
                          for k, x, y, o, u in self.terms)
        return (f'<definition version="0.100.0" type="element" link_type="simple" width="{x1-x0}" height="{y1-y0}" '
                f'hotspot_x="{-x0}" hotspot_y="{-y0}"><uuid uuid="{uid(self.name, "def")}"/><names>'
                f'<name lang="en">{self.title}</name><name lang="de">{self.title}</name><name lang="fr">{self.title}</name></names>'
                f'<kindInformations><kindInformation name="type">generic</kindInformation></kindInformations>'
                f'<informations>EMCO PC Turn 50 recreation</informations><description>\n{body}\n{terms}</description></definition>\n')

    def write(self):
        data = self.xml()
        for d in (LOCAL_DIR, APP_DIR):
            d.mkdir(parents=True, exist_ok=True)
            (d / f"{self.name}.elmt").write_text(data, encoding="utf-8")
        return f"custom://emco_pc_turn_50/{self.name}.elmt"


class Sheet:
    def __init__(self, header):
        self.ops = [{"op": "add_folio", "id": "F"}]
        b = [("columns", "8"), ("column-width", "150"), ("rows", "5"), ("row-height", "150"), ("display-rows", "false")]
        for p, v in b:
            self.ops.append({"op": "set_folio_border", "folio": "$F", "property": p, "value": v})
        self.ops.append({"op": "set_conductor_default", "folio": "$F", "property": "displaytext", "value": "false"})
        for p, v in header:
            self.ops.append({"op": "set_folio", "folio": "$F", "property": p, "value": v})

    def el(self, id, path, x, y, label=None, rot=0, comment=None):
        self.ops.append({"op": "add_element", "id": id, "folio": "$F", "path": path, "x": x, "y": y})
        if rot:
            self.ops.append({"op": "rotate_element", "folio": "$F", "element": "$" + id, "angle": rot})
        if label is not None:
            self.ops.append({"op": "set_label", "folio": "$F", "element": "$" + id, "label": label})
        if comment is not None:
            self.ops.append({"op": "set_info", "folio": "$F", "element": "$" + id, "key": "comment", "value": comment})

    def wire(self, a, ta, b, tb, style=None):
        self.ops.append({"op": "add_conductor", "folio": "$F", "from": "$" + a, "from_terminal": ta,
                         "to": "$" + b, "to_terminal": tb})
        if style:
            self.ops.append({"op": "set_conductor", "folio": "$F", "element": "$" + a, "terminal": ta,
                             "property": "style", "value": style})

    def text(self, s, x, y, rot=0):
        n = sum(1 for o in self.ops if o["op"] == "add_text")
        tid = f"txt{n}"
        self.ops.append({"op": "add_text", "id": tid, "folio": "$F", "text": s, "x": x, "y": y})
        if rot:
            self.ops.append({"op": "rotate_text", "folio": "$F", "index": "$" + tid, "angle": rot})

    def rect(self, x1, y1, x2, y2, style="dashed"):
        n = sum(1 for o in self.ops if o["op"] == "add_shape")
        sid = f"shp{n}"
        self.ops.append({"op": "add_shape", "id": sid, "folio": "$F", "shape": "rectangle", "x1": x1, "y1": y1, "x2": x2, "y2": y2})
        if style:
            self.ops.append({"op": "set_shape", "folio": "$F", "index": "$" + sid, "property": "line-style", "value": style})

    def legend(self, de, en, y_de=55, y_en=355, pitch=30):
        for i, s in enumerate(de):
            if s:
                self.text(s, 1062, y_de + i * pitch)
        for i, s in enumerate(en):
            if s:
                self.text(s, 1062, y_en + i * pitch)

    def save(self, path):
        Path(path).write_text("[\n" + ",\n".join(json.dumps(o, ensure_ascii=False) for o in self.ops) + "\n]\n", encoding="utf-8")
        return len(self.ops)
