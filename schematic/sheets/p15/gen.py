import json, os
D = os.path.dirname(os.path.abspath(__file__))
F = "$F"
ops = [{"op":"add_folio","id":"F"}]
DX=20
def o(**k):
    k.setdefault("folio", F)
    if "x" in k and k.get("op") in ("add_element","add_text"): k["x"]+=DX
    ops.append(k)
for p,v in [("columns","8"),("column-width","150"),("rows","5"),("row-height","150"),("display-rows","false")]:
    o(op="set_folio_border", property=p, value=v)
o(op="set_conductor_default", property="displaytext", value="false")
for p,v in [("title","VERBRAUCHER 230V / CONSUMER 230V"),("author","Schörghofer"),("plant","=1DA0.E1"),
            ("locmach","+1DL1"),("folio","1"),("filename","A6./PC/ST/D")]:
    o(op="set_folio", property=p, value=v)
C = "custom://emco_pc_turn_50/"
def el(id, path, x, y, label=None, rot=0):
    o(op="add_element", id=id, path=C+path, x=x, y=y)
    if rot: o(op="rotate_element", element="$"+id, angle=rot)
    if label is not None: o(op="set_label", element="$"+id, label=label)
def w(a, ta, b, tb):
    o(op="add_conductor", **{"from":"$"+a, "from_terminal":ta, "to":"$"+b, "to_terminal":tb})
L, N = 180, 210
el("xl", "p15_xref_left.elmt", 240, L, "230VAC/=.C1/1.5")
el("xn", "p15_xref_left.elmt", 240, N, "N/=.C1/1.5")
el("xl1", "xref.elmt", 730, L, "230VAC1/=1DB1.D1/1.3")
el("xn1", "xref.elmt", 730, N, "N1/=1DB1.D1/1.3")
el("t2", "p15_xtap.elmt", 400, L, "2")
el("t5", "p15_xtap.elmt", 430, N, "5")
el("m1", "p15_fan_motor.elmt", 400, 600, "-M1")
o(op="set_info", element="$m1", key="comment", value="Lüfter 230VAC\n50/60Hz\n0.125A")
el("m2", "p15_fan_motor.elmt", 540, 600, "-M2")
o(op="set_info", element="$m2", key="comment", value="Lüfter 230VAC\n50/60Hz\n0.125A")
el("pe", "p15_pe_rail_down.elmt", 460, 490, "PE")
w("xl",0,"t2",0); w("t2",1,"xl1",0)
w("xn",0,"t5",0); w("t5",1,"xn1",0)
w("t2",2,"m1",0); w("t5",2,"m1",1)
w("pe",0,"m1",2)
w("m2",0,"m1",0); w("m2",1,"m1",1); w("m2",2,"m1",2)
for term,dy in [(0,5),(1,-10),(2,-25)]: o(op="move_conductor_segment", element="$m2", terminal=term, segment=2, dx=0, dy=dy)
SEG = json.load(open(os.path.join(D,"seg.json"))) if os.path.exists(os.path.join(D,"seg.json")) else []
for s in SEG: o(**s)
def t(x, y, s): o(op="add_text", text=s, x=x, y=y)
t(362, 140, "=.C1"); t(366, 158, "-X1")
t(505, 162, "230V 1/N/PE~50/60Hz")
t(408, 637, "<1>"); t(548, 637, "<2>")
# legend
t(1053, 47, "1"); t(1078, 47, "Lüfter")
t(1053, 77, "2"); t(1078, 77, "Lüfter")
t(1053, 355, "1"); t(1078, 355, "fan")
t(1053, 385, "2"); t(1078, 385, "fan")
json.dump(ops, open(os.path.join(D,"ops.json"),"w"), ensure_ascii=False, indent=0)
print(len(ops))
