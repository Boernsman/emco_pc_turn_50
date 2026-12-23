# V2 (Mesa 7I76EU retrofit) copy of schematic/sheets/p25/gen.py
import os as _os, pathlib as _pl
ROOT_DIR = str(next(p for p in _pl.Path(__file__).resolve().parents if (p / "schematic" / "tools" / "assemble.py").exists()))
import sys
D = _os.path.join(ROOT_DIR, "build", "sheets_v2", "p25"); sys.path.insert(0, D)
from form import build, write
HDR = ("Klemmenplan / terminal-strip (V2 Mesa 7I76EU)", "Schörghofer", "=KLEMME", "+1DL1", "2", "A6./PC/ST/D", "=1DA0.C1-X1")
DATA = [  # row, von, Querverweis, Klemmen-Nr., nach
    (0, "=1DA0.C1-T1:230V", "=1DA0.C1/1.3", "1", "=1DA0.C1-S2:6"),
    (1, "", "=1DA0.E1/1.3", "2", "=1DA0.E1-M1:1"),
    (2, "=1DA0.R1-K1:3", "=1DB1.D1/1.4", "3", "=1DB1.U1-A1-X3:2"),
    (3, "=1DA0.C1-T1:N", "=1DA0.C1/1.2", "4", "=1DA0.C1-S2:2"),
    (4, "", "=1DA0.E1/1.3", "5", "=1DA0.E1-M1:2"),
    (5, "=1DA0.R1-K1:5", "=1DB1.D1/1.4", "6", "=1DB1.U1-A1-X3:3"),
    (6, "=1DA0.E1-K10:14", "=1DA0.E1/1.5", "7", "=1DA0.E1-M3:U1", "V2: Kühlmittelpumpe / coolant pump"),
    (7, "N", "=1DA0.E1/1.5", "8", "=1DA0.E1-M3:N", "V2: Kühlmittelpumpe / coolant pump"),
]
JUMPERS = [(0, 2), (3, 5)]
write(build(HDR, DATA, JUMPERS, [("indexrev", "B")]), _os.path.join(D, "ops.json"))
