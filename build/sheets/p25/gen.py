import os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from form import build, write
HDR = ("Klemmenplan / terminal-strip", "Schörghofer", "=KLEMME", "+1DL1", "2", "A6./PC/ST/D", "=1DA0.C1-X1")
DATA = [  # row, von, Querverweis, Klemmen-Nr., nach
    (0, "=1DA0.C1-T1:230V", "=1DA0.C1/1.3", "1", "=1DA0.C1-S2:6"),
    (1, "", "=1DA0.E1/1.3", "2", "=1DA0.E1-M1:1"),
    (2, "=1DA0.R1-K1:3", "=1DB1.D1/1.4", "3", "=1DB1.U1-A1-X3:2"),
    (3, "=1DA0.C1-T1:N", "=1DA0.C1/1.2", "4", "=1DA0.C1-S2:2"),
    (4, "", "=1DA0.E1/1.3", "5", "=1DA0.E1-M1:2"),
    (5, "=1DA0.R1-K1:5", "=1DB1.D1/1.4", "6", "=1DB1.U1-A1-X3:3"),
]
JUMPERS = [(0, 2), (3, 5)]
write(build(HDR, DATA, JUMPERS), os.path.join(D, "ops.json"))
