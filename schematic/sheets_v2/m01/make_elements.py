import os as _os, pathlib as _pl
ROOT_DIR = str(next(p for p in _pl.Path(__file__).resolve().parents if (p / "schematic" / "tools" / "assemble.py").exists()))
"""Writes the custom elements of V2 sheet m01 and installs them.
v2m01_row.elmt : one table row (pin | Mesa signal | machine signal | sheet ref) with four
                 dynamic texts fed from element info: label, function, comment, description."""
import os, shutil, uuid
ROOT = ROOT_DIR
SRC = os.path.join(ROOT, "schematic/qet_elements/emco_pc_turn_50")
DST = _os.path.expanduser("~/Library/Application Support/QElectroTech/QElectroTech/elements/emco_pc_turn_50")
H = 12                       # row height
C = [0, 28, 128, 318, 380]   # cell borders: pin | mesa | machine | ref
FONT = "Liberation Sans,7,-1,5,50,0,0,0,0,0,Regular"
TY = -3                      # dynamic text box top (QGraphicsTextItem margin)
ST = "line-style:normal;line-weight:thin;filling:none;color:black"

def u(): return "{%s}" % str(uuid.uuid4()).upper()
def line(x1, y1, x2, y2):
    return ('<line x1="%g" y1="%g" x2="%g" y2="%g" end1="none" end2="none" length1="1.5" '
            'length2="1.5" style="%s" antialias="false"/>' % (x1, y1, x2, y2, ST))
def dyn(x, info):
    return ('<dynamic_text x="%g" y="%g" z="5" text_width="-1" Halignment="AlignLeft" '
            'Valignment="AlignTop" frame="false" rotation="0" keep_visual_rotation="false" '
            'text_from="ElementInfo" uuid="%s" font="%s"><text></text><info_name>%s</info_name>'
            '</dynamic_text>' % (x, TY, u(), FONT, info))

def element(name_en, name_de, w, h, body, fixed_uuid):
    return ('<definition version="0.100.0" type="element" link_type="simple" width="%d" height="%d" '
            'hotspot_x="0" hotspot_y="0"><uuid uuid="%s"/><names><name lang="en">%s</name>'
            '<name lang="de">%s</name></names><kindInformations><kindInformation name="type">generic'
            '</kindInformation></kindInformations><informations>EMCO PC Turn 50 recreation, V2 retrofit'
            '</informations><description>\n%s\n</description></definition>\n'
            % (w, h, fixed_uuid, name_en, name_de, "\n".join(body)))

row = [line(C[0], 0, C[-1], 0), line(C[0], H, C[-1], H)]
row += [line(x, 0, x, H) for x in C]
row += [dyn(C[0] + 1, "label"), dyn(C[1] + 1, "function"), dyn(C[2] + 1, "comment"), dyn(C[3] + 1, "description")]
files = {"v2m01_row.elmt": element("7I76EU terminal table row", "7I76EU Klemmen-Tabellenzeile",
                                   C[-1], H, row, "{6B1F7C2E-2A54-4E0B-9D7E-76E0A1000001}")}
os.makedirs(DST, exist_ok=True)
for fn, xml in files.items():
    p = os.path.join(SRC, fn)
    open(p, "w", encoding="utf-8").write(xml)
    shutil.copy(p, os.path.join(DST, fn))
    print("wrote", p)
