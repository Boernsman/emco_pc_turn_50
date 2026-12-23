import os as _os, pathlib as _pl
ROOT_DIR = str(next(p for p in _pl.Path(__file__).resolve().parents if (p / "schematic" / "tools" / "assemble.py").exists()))
import json
F="$F"
ops=[{"op":"add_folio","id":"F"}]
def o(**k):
    k.setdefault("folio",F); ops.append(k)
for p,v in [("columns","8"),("column-width","150"),("rows","5"),("row-height","150"),("display-rows","false")]:
    o(op="set_folio_border",property=p,value=v)
o(op="set_conductor_default",property="displaytext",value="false")
for p,v in [("title","MONTAGEPLATTE / MOUNTING PANEL (V2 Mesa 7I76EU)"),("indexrev","B"),("author","Schörghofer"),("plant","=1DA0.A0"),("locmach","+1DL1"),("folio","1"),("filename","A6./PC/ST/D")]:
    o(op="set_folio",property=p,value=v)
def qx(x): return round((x-113)*0.668,1)
def qy(y): return round((y-100)*0.668,1)
def t(s,x,y): o(op="add_text",text=s,x=round(x),y=round(y))
def ln(*pts):  # polyline in scan pixels
    for (x1,y1),(x2,y2) in zip(pts,pts[1:]):
        ops.append({"op":"add_shape","folio":F,"shape":"line","x1":qx(x1),"y1":qy(y1),"x2":qx(x2),"y2":qy(y2)})
def width(s):
    w=0
    for c in s:
        w+= 7.4 if (c.isupper() or c.isdigit() or c in "=") else 3.2 if c in " .-/il" else 5.6
    return w
def left_label(y,lines):     # right-aligned at scan x=400, title centre at scan y
    for i,s in enumerate(lines):
        yy=qy(y)-7+[0,15,28][i]
        t(s,qx(396)-width(s),yy)
def right_label(x,y,lines):
    for i,s in enumerate(lines):
        t(s,qx(x),qy(y)-7+[0,15,28][i])
# the panel drawing
o(op="add_element",id="panel",path="custom://emco_pc_turn_50/v2p08_mounting_panel.elmt",x=230,y=300)
# left call-outs
left_label(224,["=1DA0.C1-T1","Transformator","transformer"]);                 ln((408,224),(793,224),(793,580))
left_label(313,["=1DA0.C1-C1","24V-Netzteil Kondensator","24V supply condensator"]); ln((408,313),(671,313),(671,600))
left_label(402,["=1DA0.C1-A2","24V-Netzteil Gleichrichter","24V-supply condensator"]); ln((410,402),(650,402),(650,650),(660,662))
left_label(491,["=1DA0.R1-K2","Hauptantriebsschütz","maindrive contactor"]);   ln((410,491),(595,491),(595,622))
left_label(580,["=1DA0.R1-K1","Hauptantriebsschütz","maindrive contactor"]);   ln((408,580),(527,580),(527,620))
left_label(669,["=1DA0.M1-F1","Sicherung 2.5AT 7I76EU Feldvers.","fuse 2.5AT 7I76EU field power"])
left_label(758,["=1DA0.M1-F2","Sicherung 2.5AT Reserve","fuse 2.5AT spare"])
left_label(847,["=1DA0.M1-F3","Sicherung 2.5AT 7I76EU Logik","fuse 2.5AT 7I76EU logic power"])
left_label(935,["=1DA0.M1-F4","Sicherung 6.3AT 24V Netzteil","fuse 6.3AT 24V supply"])
ln((408,660),(408,985)); ln((408,915),(541,915),(541,822))
left_label(1023,["=1DA0.C1-X1","230V Klemmleiste","230V terminal strip"]);    ln((408,1023),(591,1023),(591,805))
left_label(1112,["=1DA0.M1-X2","24V Klemmleiste","24V terminal strip"]);      ln((408,1112),(678,1112),(678,800))
right_label(830,935,["=1DD1.U1-A1","Werkzeugwenderplatine","tool turret board"]); ln((778,812),(778,935),(820,935))
# right call-outs
right_label(1405,202,["=1DB1.U1-A1","Hauptantriebsplatine","main drive board"]); ln((1400,202),(903,202),(903,582))
right_label(1405,292,["=1DC0.M1-A1","Schrittmotorplatine","stepper motor board"]); ln((1400,292),(968,292),(968,582))
right_label(1405,381,["=1DA0.M1-A10","Mesa 7I76EU (ersetzt -A2, -A3)","Mesa 7I76EU (replaces -A2, -A3)"]); ln((1400,381),(1130,381),(1130,590))
right_label(1405,470,["=1DA0.M1-A11","Pegelwandler 5V/24V","level converter 5V/24V"]); ln((1400,470),(1240,470),(1240,600),(1252,600))
right_label(1405,560,["=1DA0.M1-G10","Netzteil 24V geregelt","regulated 24V supply"]); ln((1400,560),(1360,560),(1360,695),(1318,695))
right_label(1405,940,["=1DA0.M1-R10..R16, -R20, -R21","Pull-up-Widerstände 2k2","pull-up resistors 2k2"]); ln((1290,780),(1290,940),(1400,940))
right_label(1405,1030,["=1DA0.M1-X104 / -X107","Flachband-Übergabe IDC16/IDC14","ribbon breakouts IDC16/IDC14"]); ln((1286,830),(1286,1030),(1400,1030))
right_label(1405,1120,["Lage -A10/-A11/-G10/-R/-X schematisch,","Einbauort vor Ort festlegen /","position schematic, fit on site"])
json.dump(ops,open((ROOT_DIR + "/schematic/sheets_v2/p08/ops.json"),"w"),ensure_ascii=False,indent=0)
print(len(ops))
