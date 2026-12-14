"""Generates the SolidCraft batch files for the Mesa 7I76EU mounting plate and cover.
World origin = lower-left corner of the PCB outline, Z = 0 at the plate underside.
Mesa 7I76EU manual V1.14 p.82: PCB 6.500 x 4.000 in, M3 holes at x = 0.150/1.900/3.625/5.425/6.350 in,
y = 0.150/3.850 in; RJ45 centre y = 3.552 in; terminal columns TB2 2.725, TB3 3.650, TB1/TB4 4.525,
TB5 5.450, TB6 6.325 in."""
import json
C = lambda c, p: {"command": c, "params": p}

params = [("bw","6.5 in"),("bh","4 in"),("T","4 mm"),("hs","8 mm"),("tp","1.6 mm"),("hc","22 mm"),
          ("wall","2.4 mm"),("cxl","11.5 mm"),("cxr","16 mm"),("cy","3 mm"),("ear","10 mm"),
          ("ins","4.0 mm"),("so_d","7 mm"),("pil_d","9 mm"),("hin","hs + tp + hc"),("rr","6 mm")]
A = [C("parameters.add", {"name": n, "expression": e}) for n, e in params]
# ---- base plate
A += [
 C("solid.box", {"length": "bw + cxl + cxr + 2*wall + 2*ear", "width": "bh + 2*cy + 2*wall", "height": "T",
                 "corner": ["-(cxl + wall + ear)", "-(cy + wall)", "0"], "body_name": "Plate", "name": "PlateBlank"}),
]
# standoffs: 10 rings on the Mesa hole pattern (fixed by the board)
HX = [0.150, 1.900, 3.625, 5.425, 6.350]; HY = [0.150, 3.850]
S = [C("sketch.create", {"plane": "XY", "offset": "T", "name": "StandoffSketch"})]
k = 0
for x in HX:
    for y in HY:
        for d in ("so_d", "ins"):
            k += 1
            S.append(C("sketch.draw.dimensioned", {"command": "sketch.circle.center",
                     "params": {"center": [round(x*25.4, 3), round(y*25.4, 3)], "radius": 2},
                     "dimensions": {"diameter": d}}))
            if d == "so_d":   # the inner circle snaps to the same centre
                S.append(C("sketch.dimension", {"entities": ["origin", f"c{k}.center"], "type": "horizontal", "value": f"{x} in"}))
                S.append(C("sketch.dimension", {"entities": ["origin", f"c{k}.center"], "type": "vertical", "value": f"{y} in"}))
S += [C("sketch.finish", {}), C("solid.extrude", {"distance": "hs", "operation": "join", "name": "Standoffs"})]
# cover pillars: 4 rings, outside the PCB in x
PIL = [("-6 mm", "30 mm"), ("-6 mm", "65 mm"), ("bw + cxr - 5 mm", "12 mm"), ("bw + cxr - 5 mm", "bh - 12 mm")]
PILn = [(-6, 30), (-6, 65), (165.1 + 11, 12), (165.1 + 11, 101.6 - 12)]
P = [C("sketch.create", {"plane": "XY", "offset": "T", "name": "PillarSketch"})]
k = 0
for (xe, ye), (xn, yn) in zip(PIL, PILn):
    for d in ("pil_d", "ins"):
        k += 1
        P.append(C("sketch.draw.dimensioned", {"command": "sketch.circle.center",
                 "params": {"center": [xn, yn], "radius": 2}, "dimensions": {"diameter": d}}))
        if d == "pil_d":
            P.append(C("sketch.dimension", {"entities": ["origin", f"c{k}.center"], "type": "horizontal", "value": xe.replace("-6 mm", "6 mm")}))
            P.append(C("sketch.dimension", {"entities": ["origin", f"c{k}.center"], "type": "vertical", "value": ye}))
P += [C("sketch.finish", {}), C("solid.extrude", {"distance": "hin", "operation": "join", "name": "Pillars"})]
json.dump({"commands": A + S + P}, open("batch_plate.json", "w"), indent=1)
print(len(A + S + P), "steps")
