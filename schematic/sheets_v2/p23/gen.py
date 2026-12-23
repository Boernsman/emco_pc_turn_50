import os as _os, pathlib as _pl
ROOT_DIR = str(next(p for p in _pl.Path(__file__).resolve().parents if (p / "schematic" / "tools" / "assemble.py").exists()))
import json
C="custom://emco_pc_turn_50/"
ops=[]
def op(**k): ops.append(k); return k
F="$F"
def header(title,plant):
    op(op="add_folio",id="F")
    for p,v in [("columns","8"),("column-width","150"),("rows","5"),("row-height","150"),("display-rows","false")]:
        op(op="set_folio_border",folio=F,property=p,value=v)
    op(op="set_conductor_default",folio=F,property="displaytext",value="false")
    for p,v in [("title",title),("author","Schörghofer"),("plant",plant),("locmach","+1DL1"),("folio","1"),("filename","A6./PC/ST/D")]:
        op(op="set_folio",folio=F,property=p,value=v)
def el(id,path,x,y,label=None,rot=0):
    op(op="add_element",id=id,folio=F,path=path,x=x,y=y)
    if rot: op(op="rotate_element",folio=F,element="$"+id,angle=rot)
    if label is not None: op(op="set_label",folio=F,element="$"+id,label=label)
def pin(id,x,y,num,rot=0): el(id,C+"pin.elmt",x,y,num,rot)
def wire(a,ta,b,tb): op(op="add_conductor",folio=F,**{"from":"$"+a,"from_terminal":ta,"to":"$"+b,"to_terminal":tb})
def text(t,x,y,id=None,rot=0):
    d=dict(op="add_text",folio=F,text=t,x=x,y=y)
    if id: d["id"]=id
    ops.append(d)
    if rot: op(op="rotate_text",folio=F,index="$"+id,angle=rot)
def line(x1,y1,x2,y2,style=None,id=None):
    d=dict(op="add_shape",folio=F,shape="line",x1=x1,y1=y1,x2=x2,y2=y2)
    if id: d["id"]=id
    ops.append(d)
    if style: op(op="set_shape",folio=F,index="$"+id,property="line-style",value=style)
def box(id,x1,y1,x2,y2,style="dashed"):
    op(op="add_shape",id=id,folio=F,shape="rectangle",x1=x1,y1=y1,x2=x2,y2=y2)
    op(op="set_shape",folio=F,index="$"+id,property="line-style",value=style)
def legend(de,en,yde,yen):
    for i,(t,y) in enumerate(zip(de,yde)): text(str(i+1),1056,y); text(t,1072,y)
    for i,(t,y) in enumerate(zip(en,yen)): text(str(i+1),1056,y); text(t,1072,y)
    line(1050,340,1200,340)

header("WERKZEUGWENDER / TOOL TURRET (V2 Mesa 7I76EU)","=1DD1.H1")
op(op="set_folio",folio=F,property="indexrev",value="B")

# ---- V2: Mesa 7I76EU OUTPUT0 (TB6:17, sourcing 24 V) -> X3:6 -> relay coil (was SPS A 0.2 X241:3)
el("spso",C+"p23_sps_out.elmt",460,150,"=1DA0.M1\n-A10")
op(op="set_info",folio=F,element="$spso",key="comment",value="OUTPUT0")
op(op="set_info",folio=F,element="$spso",key="description",value="Mesa 7I76EU")
text("TB6:17",466,154)
text("sourcing 24 V, max. 500 mA",466,172)
box("bA1",280,270,940,500)
text("=.U1",245,266); text("-A1",252,284)
pin("x3_6",460,270,"6"); text("=.U1",432,228); text("-A1-X3",408,246)
wire("spso",0,"x3_6",0)
el("coil","common://10_electric/10_allpole/310_relays_contactors_contacts/01_coils/bobine3.elmt",460,420)
el("gnd","common://10_electric/10_allpole/110_network_supplies/ground1.elmt",460,470)
wire("x3_6",1,"coil",0); wire("coil",1,"gnd",0)

# ---- relay changeover contacts (motor reversing)
CO="common://10_electric/10_allpole/310_relays_contactors_contacts/02_contacts_cross_referencing/01_auxiliary_contacts/contnonc.elmt"
el("c1",CO,340,420); el("c2",CO,410,420)
line(325,420,448,420,"dashed","mech")
for i,y in enumerate([370,390,410]):
    pin("x1_%d"%(i+1),280,y,str(i+1),90)
    for p,v in (("x","-20"),("y","12")): op(op="set_element_text",folio=F,element="$x1_%d"%(i+1),index=0,property=p,value=v)
text("=.U1",258,320); text("-A1-X1",226,338)
el("d1",C+"p23_dot.elmt",320,370); el("d2",C+"p23_dot.elmt",340,390)
wire("x1_1",0,"d1",3); wire("d1",1,"c1",0); wire("d1",2,"c2",1)
wire("x1_2",0,"d2",3); wire("d2",1,"c1",1); wire("d2",2,"c2",0)
el("xwz",C+"p18_xref_left.elmt",140,370,"WZ/=1DA0.R1/1.2")
el("xgnd4",C+"p18_xref_left.elmt",140,390,"GND4")
pin("x2_6",230,390,"6",90)
for p,v in (("x","-20"),("y","12")): op(op="set_element_text",folio=F,element="$x2_6",index=0,property=p,value=v)
text("=1DA0.M1",168,398); text("-X2",200,416)
wire("xwz",0,"x1_1",1); wire("xgnd4",0,"x2_6",1); wire("x2_6",0,"x1_2",1)

# ---- turret motor
pin("x2_2",340,500,"2"); pin("x2_3",410,500,"3")
text("=.U1",312,512); text("-A1-X2",280,530)
wire("c1",2,"x2_2",0); wire("c2",2,"x2_3",0)
el("m1","common://10_electric/10_allpole/391_consumers_actuators/10_engines/moteur_dc.elmt",340,650,"+1DU1\n-M1")
op(op="set_element_text",folio=F,element="$m1",index=0,property="x",value="-72")
op(op="set_element_text",folio=F,element="$m1",index=0,property="y",value="-44")
wire("x2_2",1,"m1",0); wire("m1",1,"x2_3",1)
text("A1",350,604); text("A2",350,676)
text("24VDC",268,640); text("TRANSMISION 60:1",200,654)
box("mk1",364,644,372,652,"solid"); box("mk2",372,644,382,652,"solid")
op(op="set_shape",folio=F,index="$mk2",property="fill",value="black")
line(313,572,459,553); line(417,553,459,553); text("K0010",417,537)

# ---- turret decoder (encoder) via -A1-X4 / +1DU1-B1-X20
xs=[520,550,580,610,640,670]
for i,x in enumerate(xs): pin("x4_%d"%(i+1),x,500,str(i+1))
for i,x in enumerate(xs[:5]): pin("x20_%d"%(i+1),x,600,str(i+1))
for n in (1,2,4,5): wire("x4_%d"%n,1,"x20_%d"%n,0)
text("=.U1",490,512); text("-A1-X4",464,530)
text("+1DU1",470,585); text("-B1-X20",452,603)
el("enc",C+"p18_encoder.elmt",470,620,"+1DU1\n-B1")
line(506,572,667,553); line(623,553,667,553); text("K0020",623,537)
for n,s in [(1,"GND"),(2,"5VDC"),(4,"STROBE"),(5,"SYNC")]:
    text(s,xs[n-1]-16,484,id="sig%d"%n,rot=270)

# ---- -A1-X3 to SPS inputs
x3={2:730,1:790,4:850,5:910}
for n,x in x3.items(): pin("x3_%d"%n,x,500,str(n))
text("=.U1",700,512); text("-A1-X3",666,530)
for n,y in [(1,360),(2,380),(4,400),(5,420)]:
    el("ka%d"%n,C+"p23_corner.elmt",xs[n-1],y); el("kb%d"%n,C+"p23_corner.elmt",x3[n],y)
    wire("x4_%d"%n,0,"ka%d"%n,1); wire("ka%d"%n,2,"kb%d"%n,3); wire("kb%d"%n,1,"x3_%d"%n,0)
# V2: 7I76EU terminals (was SPS -A3 X260:1 +5VA, X260:5 GNDA, X213:1 E0.0, X213:2 E0.1)
def tbox(id,x,y,c,t):
    el(id,C+"p23_sps_in.elmt",x,y,"=1DA0.M1\n-A10")
    op(op="set_info",folio=F,element="$"+id,key="comment",value=c)
    op(op="set_info",folio=F,element="$"+id,key="description",value="Mesa 7I76EU")
    text(t,x+3,y-16)
# +5VP direct
tbox("spsi2",730,600,"+5VP","TB2:6"); wire("x3_2",1,"spsi2",0)
# 5 V GND: X3:1 -> junction -> TB2:7, and -> IN- of -A11 K1/K2
tbox("spsi1",790,600,"GND","TB2:7")
el("g0",C+"p23_dot.elmt",790,520); el("g1",C+"p23_dot.elmt",870,520); el("g2",C+"p23_corner.elmt",930,520)
wire("x3_1",1,"g0",0); wire("g0",3,"spsi1",0); wire("g0",2,"g1",3); wire("g1",2,"g2",3)

# ---- V2: -A11 level converter 5 V -> 24 V PNP (optocoupler, 4 channels; K1/K2 here, K3/K4 on =1DB1.M1/1)
box("bA11",836,540,1040,640)
pin("k1p",850,540,"+"); pin("k1m",870,540,"−"); pin("k2p",910,540,"+"); pin("k2m",930,540,"−")
pin("vp",990,540,"+24V"); pin("vg",1020,540,"GND")
pin("o1",850,640,"OUT1"); pin("o2",910,640,"OUT2")
wire("x3_4",1,"k1p",0); wire("x3_5",1,"k2p",0); wire("g1",1,"k1m",0); wire("g2",1,"k2m",0)
# off-sheet refs: xref stub pointing up, reference text as rotated free text (element text stays horizontal)
el("xvp",C+"xref.elmt",990,500,"",270); el("xvg",C+"xref.elmt",1020,500,"",270)
text("+24VDC-F/=1DA0.M1/1",974,488,id="rvp",rot=270); text("GND/=1DA0.M1/1",1004,488,id="rvg",rot=270)
wire("vp",0,"xvp",0); wire("vg",0,"xvg",0)
text("K1",852,552); text("K2",912,552)
text("=1DA0.M1 -A11",842,570); text("Optokoppler 5 V / 24 V PNP",842,586)
text("K3, K4: =1DB1.M1/1",842,602)
tbox("spsi4",850,666,"INPUT8","TB6:9"); wire("o1",1,"spsi4",0)
tbox("spsi5",910,666,"INPUT9","TB6:10"); wire("o2",1,"spsi5",0)

# ---- V2 notes
for i,t in enumerate(["V2: Werkzeugwender-Ablauf jetzt in LinuxCNC (HAL / ClassicLadder)",
                      "V2: turret sequencing now in LinuxCNC (HAL / ClassicLadder)",
                      "-A10 = Mesa 7I76EU, ersetzt / replaces SPS -A3",
                      "-A11: 7I76EU-Eingänge schalten bei 60 % VFIELD = 14,4 V -> 5-V-Signale",
                      "über Pegelwandler / inputs switch at 14.4 V -> 5 V signals via -A11"]):
    text(t,540,30+16*i)
for i,t in enumerate(["PRÜFEN / VERIFY: Schaltfrequenz Optokoppler ≥ STROBE-Pulsrate /",
                      "opto switching frequency vs. strobe rate"]):
    text(t,540,124+16*i)
legend(["Werkzeugwenderplatine","Werkzeugwendermotor","Werkzeugwenderdecoder","Mesa 7I76EU","Pegelwandler 5V/24V"],
       ["tool turret board","tool turret motor","tool turret encoder","Mesa 7I76EU","level converter 5V/24V"],
       [50,80,110,140,170],[350,380,410,440,470])
json.dump(ops,open((ROOT_DIR + "/schematic/sheets_v2/p23/ops.json"),"w"),ensure_ascii=False,indent=0)
print(len(ops))
