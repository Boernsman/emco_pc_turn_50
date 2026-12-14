"""Batch 2: plate finishing, cover, cover openings, reference PCB."""
import json, math
C = lambda c, p: {"command": c, "params": p}
bw, bh, T, hs, tp, hc, wall, cxl, cxr, cy, ear = 165.1, 101.6, 4, 8, 1.6, 22, 2.4, 11.5, 16, 3, 10
hin = hs + tp + hc
ztop = T + hin + wall
B = []
# plate: corner fillets, 4 cabinet holes
x0, x1, y0, y1 = -(cxl + wall + ear), bw + cxr + wall + ear, -(cy + wall), bh + cy + wall
B.append(C("solid.fillet", {"edges": [[x0, y0, 2], [x1, y0, 2], [x0, y1, 2], [x1, y1, 2]], "radius": "rr", "name": "PlateCorners"}))
for i, (xe, ye) in enumerate([("-(cxl + wall + ear/2)", "12 mm"), ("-(cxl + wall + ear/2)", "bh - 12 mm"),
                               ("bw + cxr + wall + ear/2", "12 mm"), ("bw + cxr + wall + ear/2", "bh - 12 mm")]):
    B.append(C("solid.hole", {"position": [xe, ye, "T"], "diameter": 5.5, "name": f"MountHole{i+1}"}))
# cover
cx0, cx1, cy0, cy1 = -(cxl + wall), bw + cxr + wall, -(cy + wall), bh + cy + wall
B.append(C("solid.box", {"length": "bw + cxl + cxr + 2*wall", "width": "bh + 2*cy + 2*wall", "height": "hin + wall",
                         "corner": ["-(cxl + wall)", "-(cy + wall)", "T"], "body_name": "Cover", "operation": "new", "name": "CoverBlank"}))
B.append(C("solid.fillet", {"body": "Cover", "edges": [[cx0, cy0, 20], [cx1, cy0, 20], [cx0, cy1, 20], [cx1, cy1, 20]], "radius": 4, "name": "CoverCorners"}))
B.append(C("solid.shell", {"body": "Cover", "faces": [[80, 50, T]], "thickness": "wall", "name": "CoverShell"}))
# screw holes through the cover top above the pillars
for i, (xe, ye) in enumerate([("-6 mm", "30 mm"), ("-6 mm", "65 mm"), ("bw + cxr - 5 mm", "12 mm"), ("bw + cxr - 5 mm", "bh - 12 mm")]):
    B.append(C("solid.hole", {"position": [xe, ye, "T + hin + wall"], "diameter": 3.4, "depth": "wall + 0.5 mm", "name": f"CoverScrew{i+1}"}))
# wiring windows over the terminal-block columns (TB2, TB3, TB1/TB4, TB5, TB6)
TB = [("TB2", 2.725), ("TB3", 3.650), ("TB1_TB4", 4.525), ("TB5", 5.450), ("TB6", 6.325)]
for n, xin in TB:
    B.append(C("solid.box", {"length": 18, "width": "bh - 12 mm", "height": "wall + 2 mm",
                             "center": [f"{xin} in", "bh/2", "T + hin + wall/2"], "operation": "cut", "targets": ["Cover"], "name": f"Window_{n}"}))
# vent slots over the logic section
for i, x in enumerate((12, 19, 26, 33, 40)):
    B.append(C("solid.box", {"length": 3, "width": 50, "height": "wall + 2 mm", "center": [x, "bh/2", "T + hin + wall/2"],
                             "operation": "cut", "targets": ["Cover"], "name": f"Vent{i+1}"}))
# RJ45 cut-out in the left wall (J1 centre y = 3.552 in)
B.append(C("solid.box", {"length": "wall + 2 mm", "width": 18, "height": 17, "center": ["-(cxl + wall/2)", "3.552 in", "T + hs + tp + 8 mm"],
                         "operation": "cut", "targets": ["Cover"], "name": "RJ45_Cutout"}))
# reference PCB (for checking only, not printed)
B.append(C("solid.box", {"length": "bw", "width": "bh", "height": "tp", "corner": [0, 0, "T + hs"], "body_name": "PCB_7I76EU_ref",
                         "operation": "new", "name": "PCB_ref"}))
json.dump({"commands": B}, open("batch_cover.json", "w"), indent=1)

# expected volumes
f = lambda r, h: r * r * (1 - math.pi / 4) * h
plate = 105594.92 - 4 * f(6, T) - 4 * math.pi * 2.75**2 * T
L, W, H = bw + cxl + cxr + 2 * wall, bh + 2 * cy + 2 * wall, hin + wall
outer = L * W * H - 4 * f(4, H)
inner = (L - 2 * wall) * (W - 2 * wall) * (H - wall) - 4 * f(4 - wall, H - wall)
cover = outer - inner
cover -= 4 * math.pi * 1.7**2 * wall          # screw holes
cover -= 5 * 18 * (bh - 12) * wall            # windows
cover -= 5 * 3 * 50 * wall                    # vents
cover -= wall * 18 * 17                       # RJ45
pcb = bw * bh * tp
print(len(B), "steps; plate", round(plate, 1), "cover", round(cover, 1), "pcb", round(pcb, 1), "total", round(plate + cover + pcb, 1))
