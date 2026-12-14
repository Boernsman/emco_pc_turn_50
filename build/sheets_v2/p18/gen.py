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

header("HAUPTANTRIEB STEUERUNG / MAIN DRIVE CONTROLLE (V2 Mesa 7I76EU)","=1DB1.M1")
op(op="set_folio",folio=F,property="indexrev",value="B")

# ---- GND cross-reference via =1DA0.M1 -X2:4 down to -A1-X4:2
el("xgnd",C+"p18_xref_left.elmt",110,170,"GND")
el("x2_4",C+"p18_pin_corner.elmt",180,170,"4")
text("=1DA0.M1",112,140); text("-X2",150,174)
# HA cross-reference to -A1-X4:3
el("xha",C+"p18_xref_left.elmt",110,270,"HA/=1DA0.R1/1.3")

# ---- board -A1 (Y4A 400 000)
box("bA1",110,330,620,460)
text("Y4A 400 000",330,375); text("<4>",136,364); text("<1>",370,305)
text("=.U1",86,388); text("-A1",90,404); text("=.D1/1.2",74,420)
pin("x4_3",140,330,"3"); pin("x4_2",180,330,"2")
text("=.U1",118,290); text("-A1-X4",90,307)
wire("xgnd",0,"x2_4",0); wire("x2_4",1,"x4_2",0)
wire("xha",0,"x4_3",0)

# =====================================================================
# V2: -A1-X1 <-> =1DA0.M1 -A10 Mesa 7I76EU (replaces -A2-X107, Y4A 012 000)
# =====================================================================
RES="common://10_electric/10_allpole/395_electronics_semiconductors/01_resistors/resistance.elmt"
CORNER=C+"p23_corner.elmt"; DOT=C+"p18_dot.elmt"
YA10=620           # top edge of -A10 / pin centre row
# (x, X1 pin, EMCO signal, 7I76EU pin, 7I76EU name)
cols=[(140,"1","E/AMD","TB6:21","OUTPUT4"),
      (300,"2","E/AMD-NEG","TB6:22","OUTPUT5"),
      (340,"3","DIR MD","TB2:17","DIR2+"),
      (380,"4","DIR MD-NEG","TB2:16","DIR2-"),
      (420,"7","CLK MD","TB2:15","STEP2+"),
      (460,"8","CLK MD-NEG","TB2:14","STEP2-"),
      (500,"9","NI (-A11)","TB6:11","INPUT10"),
      (540,"10","NI-NEG",None,None),
      (580,"11","IA MD (-A11)","TB6:12","INPUT11"),
      (620,"12","GND","TB2:13","GND"),
      (660,"13","SR M","TB6:23","OUTPUT6"),
      (820,"14","SR M-NEG","TB6:24","OUTPUT7")]
names=[]   # (x, mesa name, emco name)
for x,n,sig,tb,mn in cols:
    pin("x1_"+n,x,460,n)
    if tb:
        pin("a10_"+n,x,YA10,tb)
        if n in ("1","2","13","14"):
            el("pd"+n,DOT,x,530); wire("x1_"+n,1,"pd"+n,0); wire("pd"+n,1,"a10_"+n,0)
        elif n=="12":
            el("gd",DOT,x,480); wire("x1_12",1,"gd",0); wire("gd",1,"a10_12",0)
        elif n=="3":
            el("jd",DOT,x,600); wire("x1_3",1,"jd",0); wire("jd",1,"a10_3",0)
        elif n not in ("9","11"):
            wire("x1_"+n,1,"a10_"+n,0)
    if tb: names.append((x,mn,sig))
text("NI-NEG n.c.",510,468)
# ---- level converter =1DA0.M1 -A11 (4-ch optocoupler 5 V in / 24 V PNP out), channels K3/K4 used here
box("bA11",470,500,612,580,"dashdot")
pin("k3i",500,500,"K3+"); pin("k4i",580,500,"K4+"); pin("kim",600,500,"IN-")
pin("k3o",500,580,"OUT3"); pin("k4o",580,580,"OUT4"); pin("kp",530,580,"+24V"); pin("kg",560,580,"0V")
el("cim",CORNER,600,480)
for pid,dx in (("k4i","-21"),("k3o","-28")):
    op(op="set_element_text",folio=F,element="$"+pid,index=0,property="x",value=dx)
wire("x1_9",1,"k3i",0); wire("x1_11",1,"k4i",0)
wire("kim",0,"cim",1); wire("cim",2,"gd",3)
wire("k3o",1,"a10_9",0); wire("k4o",1,"a10_11",0)
text("=1DA0.M1 -A11",474,509); text("Opto 5V/24V PNP",474,522)
text("24VDC-F/=1DA0.M1/1",474,535); text("K1,K2: =1DD1.H1/1",474,548)
# pull-up resistors -R13..-R16 2k2 to +5VP (outputs in sinking mode)
def pullup(sx,rx,rid,lab,vx,vid,first):
    # signal dot (sx,530) -> corner (rx,530) -> R -> corner (rx,595) -> +5VP dot/pin at vx
    el("c1"+rid,CORNER,rx,530); el(rid,RES,rx,560,lab); el("c2"+rid,CORNER,rx,590)
    wire("pd"+sx,2 if rx>int(sx_x[sx]) else 3,"c1"+rid,3 if rx>int(sx_x[sx]) else 2)
    wire("c1"+rid,1,rid,1); wire(rid,0,"c2"+rid,0)
    wire("c2"+rid,2 if vx>rx else 3,vid,3 if vx>rx else 2)
    text("2k2",rx+6,563)
sx_x={"1":140,"2":300,"13":660,"14":820}
for vx,vp,a,b in ((220,"TB2:18",("1",180,"R13","-R13"),("2",260,"R14","-R14")),
                  (740,"TB2:24",("13",700,"R15","-R15"),("14",780,"R16","-R16"))):
    vid="v5"+vp[-2:]
    pin("a10_"+vp,vx,YA10,vp); el(vid,DOT,vx,590); wire(vid,1,"a10_"+vp,0)
    for sx,rx,rid,lab in (a,b): pullup(sx,rx,rid,lab,vx,vid,True)
    names.append((vx,"+5VP",""))
text("=.U1",118,470); text("-A1-X1",90,488)
# cable K1030
line(130,500,840,486); text("K1030 / =1DA0.M1 -X107",700,470); line(700,486,840,486)

# ---- encoder +1DU1-B1  ->  -A10 TB3 (single-ended, counter + index)
EX=850
el("enc",C+"p18_encoder.elmt",EX,340,"+1DU1\n-B1")
text("<3>",EX+92,308)
enc=[(EX+40,"1","TB3:9","GND","GND",None),(EX+80,"2","TB3:12","+5VP","5VDC","br"),
     (EX+110,"4","TB3:7","ENCA+","STROBE","ws"),(EX+140,"5","TB3:13","IDX+","SYNC","gn")]
for i,(x,n,tb,mn,sig,c) in enumerate(enc):
    pin("x20_"+n,x,410,n); pin("tb3_"+n,x,YA10,tb)
    if n=="1":
        el("dot",DOT,x,560); wire("x20_1",1,"dot",0); wire("dot",1,"tb3_1",0)
    else: wire("x20_"+n,1,"tb3_"+n,0)
    if c: text(c,x-16,532,id="wc%d"%i,rot=270)
    op(op="set_element_text",folio=F,element="$tb3_"+n,index=0,property="rotation",value="270")
    op(op="set_element_text",folio=F,element="$tb3_"+n,index=0,property="x",value="3")
    op(op="set_element_text",folio=F,element="$tb3_"+n,index=0,property="y",value="-12")
    names.append((x,mn,sig))
# jumper TB2:17 DIR2+ -> TB3:10 ENCB+ (counter mode: B = count direction)
pin("tb3_10",860,YA10,"TB3:10")
op(op="set_element_text",folio=F,element="$tb3_10",index=0,property="rotation",value="270")
op(op="set_element_text",folio=F,element="$tb3_10",index=0,property="x",value="3")
op(op="set_element_text",folio=F,element="$tb3_10",index=0,property="y",value="-12")
el("jc",CORNER,860,600); wire("jd",2,"jc",3); wire("jc",1,"tb3_10",0)
names.append((860,"ENCB+",""))
text("+1DU1",EX-38,404); text("-B1-X20",EX-50,420)
el("shd",C+"p18_shield.elmt",EX+70,560); wire("dot",2,"shd",0)
line(EX+20,494,EX+190,472); text("K3040",EX+150,456); line(EX+150,472,EX+190,472)

# ---- board -A10 Mesa 7I76EU
box("bA10",110,YA10,1040,740,"dashdot")
names.sort()
for i,(x,mn,sig) in enumerate(names):
    y=YA10+6 if i%2==0 else YA10+34
    if mn: text(mn,round(x-len(mn)*3.3),y)
    if sig: text(sig,round(x-len(sig)*3.3),y+13)
text("=1DA0.M1",48,640); text("-A10",80,656); text("=1DA0.M1/1",36,672); text("=1DA0.R1/1.4",26,688)
text("Mesa 7I76EU",120,681)
text("TB4 Spindel-Analog nicht benutzt / spindle analog not used (FRC is clock controlled);  stepgen 2 = Spindel (velocity mode)",200,681)
text("TB3:8/11/14 n.c. (Encoder single-ended, W11/W12/W16 links/left);  K3040 Schirm an GND (7I76EU-Seite) / shield to GND at 7I76EU",200,709)
text("OUTPUT4..7 sinking mode + 2k2 Pull-up -R13..-R16;  E/AMD-NEG und SR M-NEG in HAL invertiert / driven inverted in HAL",200,723)
text("<2>",1005,722)
text("Brücke/jumper TB2:17 DIR2+ -> TB3:10 ENCB+: Zählrichtung / count direction (counter mode)",200,695)
for x,t in ((130,"PRÜFEN/VERIFY 1"),(330,"PRÜFEN/VERIFY 3"),(482,"PRÜFEN/VERIFY 2"),(636,"PRÜFEN/VERIFY 1")):
    text(t,x,422)

# ---- verify notes (top)
notes=["PRÜFEN / VERIFY:",
 "1  E/AMD, E/AMD-NEG, SR M, SR M-NEG: Richtung + aktiver Pegel nie dokumentiert",
 "    (orig. 26LS31-Ausgänge) - an laufender Originalsteuerung messen, dann anschließen.",
 "    direction / active level undocumented - meter on a running original first.",
 "2  NI, IA MD (X1:9/11) als Statussignale Antrieb -> Steuerung (Eingang) angenommen;",
 "    über Pegelwandler -A11 (5V -> 24V); Richtung + Opto-Schaltfrequenz prüfen /",
 "    via level converter -A11; verify direction and opto switching frequency.",
 "3  Polarität aller Differenzpaare (STEP2+/-, DIR2+/-) mit Oszilloskop prüfen.",
 "    check polarity of every differential pair with a scope.",
 "K1030: X1 -> IDC14-Breakout =1DA0.M1 -X107 (Hutschiene, 1:1), 7I76EU-Adern auf -X107; Steckertyp PRÜFEN / VERIFY.",
 "K1030: X1 -> DIN-rail IDC14 breakout -X107 (1:1), 7I76EU wires land on -X107; connector type VERIFY.",
 "Ausgänge nur sinking + 2k2 Pull-up auf +5VP (0/5 V), nie sourcing/push-pull (24 V!).",
 "outputs sinking + 2k2 pull-up to +5VP only - never sourcing/push-pull (24 V!)."]
for i,t in enumerate(notes): text(t,250,40+16*i)

legend(["Hauptantrieb FRC","Mesa 7I76EU","Encoder","24V Steuereingang"],
       ["main drive FRC","Mesa 7I76EU","encoder","24V control input"],
       [50,80,110,140],[350,380,410,440])
import sys
json.dump(ops,open(sys.argv[1],"w"),ensure_ascii=False,indent=0)
print(len(ops))
