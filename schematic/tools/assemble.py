#!/usr/bin/env python3
"""Assemble the per-sheet op lists (schematic/sheets/pNN/ops.json) into one QElectroTech project.

Each sheet's ops start with add_folio id "F" and address the folio as "$F", so the sheets are
applied one qet_edit run at a time, in page order, onto the growing project.

    python3 schematic/tools/assemble.py [output.qet]       # complete machine schematic with the Mesa 7I76EU retrofit
    python3 schematic/tools/assemble.py --retrofit [out]   # only the folios the retrofit changes or adds
    python3 schematic/tools/assemble.py --v1 [out]         # original documentation; needs all schematic/sheets/pNN
                                                 # (not part of the published repository)
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # repository root (this file: schematic/tools/)
QET = ROOT / "schematic" / "tools" / "qet"
ELEMENTS = "/Applications/qelectrotech.app/Contents/Resources/elements"
PAGES = [f"p{n:02d}" for n in range(8, 27)]
TITLE = "EMCO PC TURN 50 - Elektrische Dokumentation / Electrical documentation (Edition 93-5, VS 4301)"
# Version 2: Mesa 7I76EU retrofit. "v2/pNN" = schematic/sheets_v2/pNN, plain "pNN" = original sheet.
PAGES_V2 = ["v2/p08", "p09", "p10", "p11", "v2/p12", "v2/m01", "v2/p13", "v2/p14", "v2/p15", "v2/p16",
            "p17", "v2/p18", "p19", "v2/p20", "p21", "v2/p22", "v2/p23", "v2/p24", "v2/p25", "v2/p26"]
# Title-block date of each original sheet (from the scans); V2-changed/new folios get V2_DATE.
DATES = {"p08": "19930128", "p09": "19921127", "p10": "19930122", "p11": "19921130", "p12": "19921130",
         "p13": "19921130", "p14": "19921214", "p15": "19921130", "p16": "19930601", "p17": "19930601",
         "p18": "19921203", "p19": "19921203", "p20": "19921211", "p21": "19921203", "p22": "19921214",
         "p23": "19921203", "p24": "19930120", "p25": "19930120", "p26": "19930120"}
V2_DATE = "20261214"
TITLE_V2 = "EMCO PC TURN 50 - Retrofit Mesa 7I76EU / LinuxCNC (Version 2, based on Edition 93-5)"
# Retrofit only: the folios the Mesa 7I76EU retrofit changed or added.
PAGES_RETRO = [p for p in PAGES_V2 if p.startswith("v2/")]
TITLE_RETRO = "EMCO PC TURN 50 - Retrofit Mesa 7I76EU / LinuxCNC (changed and new folios)"


def call(tool, args):
    r = subprocess.run([str(QET), tool, "-"], input=json.dumps(args), text=True,
                       capture_output=True, cwd=ROOT)
    try:
        return json.loads(r.stdout)
    except json.JSONDecodeError:
        sys.exit(f"{tool} failed:\n{r.stdout}\n{r.stderr}")


def main():
    mode = "v1" if "--v1" in sys.argv else "retrofit" if "--retrofit" in sys.argv else "v2"
    args = [a for a in sys.argv[1:] if a not in ("--v1", "--v2", "--retrofit")]
    pages, title, default = {
        "v1": (PAGES, TITLE, "schematic/EMCO_PC_Turn_50.qet"),
        "v2": (PAGES_V2, TITLE_V2, "schematic/EMCO_PC_Turn_50_V2_Mesa7I76EU.qet"),
        "retrofit": (PAGES_RETRO, TITLE_RETRO, "schematic/EMCO_PC_Turn_50_Retrofit_Mesa7I76EU.qet"),
    }[mode]
    out = Path(args[0]) if args else Path(default)
    work = ROOT / "schematic" / "assembly"
    work.mkdir(parents=True, exist_ok=True)
    cur = work / "step00.qet"
    res = call("qet_project_new", {"output": str(cur.relative_to(ROOT)), "title": title,
                                   "folios": 0, "overwrite": True})
    assert res.get("ok"), res
    for i, page in enumerate(pages, 1):
        sub = ("sheets_v2", page[3:]) if page.startswith("v2/") else ("sheets", page)
        ops_file = ROOT / "schematic" / sub[0] / sub[1] / "ops.json"
        if not ops_file.exists():
            sys.exit(f"{page}: missing {ops_file}")
        ops = json.loads(ops_file.read_text())
        nxt = work / f"step{i:02d}.qet"
        res = call("qet_edit", {"project": str(cur.relative_to(ROOT)),
                                "output": str(nxt.relative_to(ROOT)), "overwrite": True,
                                "elements_dir": ELEMENTS, "operations": ops})
        failed = [o for o in res.get("operations", []) if not o.get("succeeded")]
        if not res.get("saved") or failed:
            print(f"{page}: FAILED ({res.get('error')}) {failed[:3]}")
            sys.exit(1)
        print(f"{page}: {len(ops)} ops ok")
        cur = nxt
    # Title block: no author, date per folio (QElectroTech stores it as yyyyMMdd).
    xml = cur.read_text(encoding="utf-8")
    dates = iter([V2_DATE if pg.startswith("v2/") else DATES[pg] for pg in pages])

    def fix(m):
        tag = re.sub(r'\sauthor="[^"]*"', ' author=""', m.group(0))
        return re.sub(r'\sdate="[^"]*"', f' date="{next(dates)}"', tag)
    xml, n = re.subn(r"<diagram\s[^>]*>", fix, xml)
    assert n == len(pages), (n, len(pages))
    final = ROOT / out
    final.write_text(xml, encoding="utf-8")
    print(f"wrote {final}")


if __name__ == "__main__":
    main()
