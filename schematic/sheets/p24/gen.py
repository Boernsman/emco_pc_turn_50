import os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from form import build, write
HDR = ("Klemmenplan / terminal-strip", "Schörghofer", "=KLEMME", "+1DL1", "1", "A6./PC/ST/D", "=1+1DL1-PE")
DATA = [  # row, von, Querverweis, Klemmen-Nr., nach
    (0, "", "=1DA0.C1/1.3", "PE", "=1DA0.C1-T1:PE"),
    (1, "", "=1DB1.D1/1.3", "PE", "=1DB1.U1-A1-X3:1"),
    (2, "", "=1DA0.C1/1.4", "PE", "=1DA0.C1-X20:PE"),
    (3, "", "=1DA0.E1/1.4", "PE", "=1DA0.E1-M1:PE"),
    (4, "-X2:6", "=1DA0.C1/1.5", "PE", ""),
]
JUMPERS = [(0, 4)]
write(build(HDR, DATA, JUMPERS), os.path.join(D, "ops.json"))
