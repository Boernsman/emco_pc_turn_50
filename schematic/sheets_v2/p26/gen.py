import os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import form
from form import build, write
HDR = ("Klemmenplan / terminal-strip (V2 Mesa 7I76EU)", "Schörghofer", "=KLEMME", "+1DL1", "3", "A6./PC/ST/D", "=1DA0.M1-X2")
DATA = [  # row, von, Querverweis, Klemmen-Nr., nach
    (0, "", "=1DA0.R1/1.2", "1", "=1DA0.R1+1DU1-S1:1"),
    (1, "", "=1DA0.R1/1.5", "1", "=1DA0.R1-S3:13"),
    (2, "", "=1DA0.R1/1.6", "1", "=1DA0.R1-K1:1"),
    (3, "24VDC2", "=1DA0.R1/1.6", "1", "=1DA0.R1+1DU1-S1:11"),
    (4, "=1DA0.C1-C1", "=1DA0.C1/1.4", "2", "=1DA0.C1-A2:4"),
    (5, "", "=1DA0.C1/1.4", "2", "=1DA0.M1-F4:2"),
    (6, "", "=1DA0.M1/1.3", "3", ""),  # V1: =1DA0.M1-F3:1, V2: -F3 fed from -G10 (24VDC-F)
    (7, "", "=1DA0.M1/1.6", "3", "=1DA0.M1-F2:1"),
    (8, "", "=1DA0.M1/1.6", "3", ""),  # V1: =1DA0.M1--F1:1, V2: -F1 fed from -G10 (24VDC-F)
    (9, "", "=1DA0.R1/1.2", "4", "=1DA0.R1-K1:A2"),
    (10, "", "=1DA0.R1/1.3", "4", "=1DA0.R1-K2:A2"),
    (11, "", "=1DA0.R1/1.5", "4", ""),  # V1: =1DA0.M1-A2-X111:2, no V2 equivalent
    (12, "", "=1DA0.M1/1.2", "5", "=1DC0.M1-A1-X101:3"),
    (13, "=1DA0.C1-A2:3", "=1DA0.C1/1.4", "5", "=1DA0.C1-C1"),
    (14, "GND2", "=1DA0.R1/1.6", "5", ""),  # V1: =1DA0.M1-A2-X118:2, no V2 equivalent
    (15, "GND4", "=1DD1.H1/1.2", "6", "=1DD1.U1-A1-X1:2"),
    (16, "", "=1DA0.M1/1.3", "6", "=1DA0.M1-A10-TB3:23"),  # V1: -A2-X100:2
    (17, "-PE:PE", "=1DA0.C1/1.4", "6", ""),
    (18, "", "=1DA0.M1/1.6", "6", "=1DA0.M1-A10-TB1:6"),  # V1: -A3-X225:4
    (19, "=1DA0.M1-A10-TB6:7",  # V1: -A2-X111:4
     "=1DA0.R1/1.2", "7", "=1DA0.R1+1DU1-S2:14"),
    (20, "=1DA0.R1-S3:21", "=1DA0.R1/1.2", "7", ""),
    (21, "=1DA0.R1-K1:A1", "=1DA0.R1/1.2", "8", "=1DA0.R1-S3:22"),
    (22, "=1DB1.U1-A1-X4:3", "=1DA0.R1/1.3", "8", "=1DA0.R1-K2:A1"),
    (23, "=1DD1.U1-A1-X1:1", "=1DA0.R1/1.2", "9", "=1DA0.R1+1DU1-S1:2"),
    (24, "=1DA0.R1+1DU1-S2:13", "=1DA0.R1/1.2", "9", ""),
    (25, "=1DA0.M1-A10-TB6:6",  # V1: -A2-X111:1 (door switch -S3:14, see NOTES)
     "=1DA0.R1/1.5", "10", "=1DA0.R1-S3:14"),
    (26, "=1DA0.M1-A10-TB6:8",  # V1: -A2-X110:1
     "=1DA0.R1/1.7", "11", "=1DA0.R1+1DU1-S1:12"),
    (27, "=1DA0.M1-A10-TB5:19", "=1DA0.E1/1.2", "12", "=1DA0.E1-E1:+"),  # V2: LED strip, OUTPUT10
    (28, "GND (=1DA0.M1/1)", "=1DA0.E1/1.2", "13", "=1DA0.E1-E1:-"),  # V2: LED strip GND
    (29, "", "", "14", ""),
]
JUMPERS = [(0, 8), (9, 18), (19, 20), (21, 22), (23, 24)]
# V2 remarks in the Bemerkung column (row -> text)
REMARKS = [
    (27, "V2: LED-Beleuchtung / LED lighting"),
    (28, "V2: LED-Beleuchtung / LED lighting"),
    (6, "V2: -F1/-F3 aus -G10 (24VDC-F)"),
    (7, "-F2: unverändert / unchanged (spare)"),
    (8, "V2: -F1/-F3 fed from -G10"),
    (11, "V2: frei / free (war -A2-X111:2)"),
    (14, "V2: frei / free (war -A2-X118:2)"),
    (16, "logic GND 7I76EU (war -A2-X100:2)"),
    (18, "field GND 7I76EU (war -A3-X225:4)"),
    (19, "INPUT6 (war -A2-X111:4)"),
    (25, "INPUT5 Tür/door (V1: -A2-X111:1)"),
    (26, "INPUT7 NOT-AUS/E-stop (war X110:1)"),
]
NOTE = ["V2: -F1/-F3 aus -G10 (24VDC-F) /",
        "fed from -G10, nicht mehr von X2:3",
        "-G10 V- -> X2:6 (GND)",
        "V2: -A2 Achssteuerung und -A3 SPS",
        "ersetzt durch / replaced by",
        "=1DA0.M1-A10 Mesa 7I76EU",
        "PRÜFEN / VERIFY: Klemme 10",
        "(-S3:14 Türschalter / door switch):",
        "V1 Klemmenplan nennt -A2-X111:1,",
        "Stromlaufplan NOT-AUS zeigt X111:3",
        "-> V2: -A10-TB6:6 (INPUT5)"]
ops = build(HDR, DATA, JUMPERS)
ops.insert(13, {"op": "set_folio", "folio": "$F", "property": "indexrev", "value": "B"})
nt = [0]
def btext(s, yc):
    nt[0] += 1
    ops.append({"op": "add_text", "folio": "$F", "id": "v2t%d" % nt[0], "text": s,
                "x": round(form.B0 + 4 + form.TX, 1), "y": round(yc - form.LH / 2 + form.TY, 1)})
rc = lambda i: form.HDR + (i + 0.5) * form.RH
for r, t in REMARKS:
    btext(t, rc(r))
for i, t in enumerate(NOTE):
    if t: btext(t, rc(29 + i))
write(ops, os.path.join(D, "ops.json"))
