# V2 (Mesa 7I76EU retrofit) copy of schematic/sheets/p24/gen.py
import os as _os, pathlib as _pl
ROOT_DIR = str(next(p for p in _pl.Path(__file__).resolve().parents if (p / "schematic" / "tools" / "assemble.py").exists()))
import sys
D = _os.path.join(ROOT_DIR, "build", "sheets_v2", "p24"); sys.path.insert(0, D)
from form import build, write
HDR = ("Klemmenplan / terminal-strip (V2 Mesa 7I76EU)", "Schörghofer", "=KLEMME", "+1DL1", "1", "A6./PC/ST/D", "=1+1DL1-PE")
DATA = [  # row, von, Querverweis, Klemmen-Nr., nach
    (0, "", "=1DA0.C1/1.3", "PE", "=1DA0.C1-T1:PE"),
    (1, "", "=1DB1.D1/1.3", "PE", "=1DB1.U1-A1-X3:1"),
    (2, "", "=1DA0.C1/1.4", "PE", "=1DA0.C1-X20:PE"),
    (3, "", "=1DA0.E1/1.4", "PE", "=1DA0.E1-M1:PE"),
    (4, "-X2:6", "=1DA0.C1/1.5", "PE", ""),
    (5, "", "=1DA0.E1/1.5", "PE", "=1DA0.E1-M3:PE", "V2: Kühlmittelpumpe / coolant pump"),
]
JUMPERS = [(0, 5)]
write(build(HDR, DATA, JUMPERS, [("indexrev", "B")]), _os.path.join(D, "ops.json"))
