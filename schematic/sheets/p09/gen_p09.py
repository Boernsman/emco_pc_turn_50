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
for p,v in [("title","EINSPEISUNG HAUPTANTRIEB / POWER SUPPLY MAIN DRIVE"),("author","Schörghofer"),("plant","=1DA0.B1"),("locmach","+1DL1"),("folio","1"),("filename","A6./PC/ST/D")]:
    o(op="set_folio",property=p,value=v)
C="custom://emco_pc_turn_50/"
FU="common://10_electric/11_singlepole/200_fuses_protective_gears/10_fuses/fusible.elmt"
def el(id,path,x,y,label=None,comment=None):
    o(op="add_element",id=id,path=path,x=x,y=y)
    if label is not None: o(op="set_label",element="$"+id,label=label)
    if comment is not None: o(op="set_info",element="$"+id,key="comment",value=comment)
def w(a,ta,b,tb,**kw):
    o(op="add_conductor",**{"from":"$"+a,"from_terminal":ta,"to":"$"+b,"to_terminal":tb},**kw)
def t(s,x,y): o(op="add_text",text=s,x=x,y=y)
def rect(x1,y1,x2,y2,dashed=True):
    ops.append({"op":"add_shape","folio":F,"shape":"rectangle","x1":x1,"y1":y1,"x2":x2,"y2":y2,"id":"s%d"%len(ops)})
    if dashed: o(op="set_shape",index="$s%d"%(len(ops)-1),property="line-style",value="dashed")
def ln(x1,y1,x2,y2,dashed=False):
    ops.append({"op":"add_shape","folio":F,"shape":"line","x1":x1,"y1":y1,"x2":x2,"y2":y2,"id":"s%d"%len(ops)})
    if dashed: o(op="set_shape",index="$s%d"%(len(ops)-1),property="line-style",value="dashed")
def dot(x,y):
    ops.append({"op":"add_shape","folio":F,"shape":"ellipse","x1":x-2.5,"y1":y-2.5,"x2":x+2.5,"y2":y+2.5,"id":"s%d"%len(ops)})
    o(op="set_shape",index="$s%d"%(len(ops)-1),property="fill",value="black")

# supply
t("110V/230V/ 1/N/PE~50/60Hz",128,30)
ln(200,54,200,79)
rect(152,68,237,142)
el("fa8",FU,200,100)
t("6,3AT",156,92); t("1",205,72); t("2",205,114)
t("=.M1\n-A8",112,82); t("<1>",80,95)
# key switch
el("s2",C+"p09_keyswitch2.elmt",180,160,label="=C1\n-S2")
t("<2>",80,207)
w("fa8",1,"s2",0)
o(op="move_conductor_segment",element="$s2",terminal=0,segment=2,dx=0,dy=-8)
ln(200,130,220,130,True); ln(220,130,220,160,True)
# transformer
el("t1",C+"p09_transformer.elmt",220,220,label="=.C1\n-M1")
t("<3>",304,250); t("230V",182,210)
w("s2",3,"t1",0)
w("s2",2,"t1",1)
el("x18",C+"xref.elmt",310,310,label="18V/2.1")
w("t1",2,"x18",0)
# contacts
el("k1",C+"p09_contact_no.elmt",180,380,label="=1DA0.R1\n-K1")
el("k2",C+"p09_contact_no.elmt",180,430,label="=1DA0.R1\n-K2")
w("s2",2,"k1",0); w("k1",1,"k2",0)
# FU box A1
rect(120,490,256,550)
el("fu1",FU,180,520); el("fu2",FU,240,520)
t("4AFF",142,514); t("100mAT",186,514)
t("1",185,494); t("2",185,532); t("1",245,494); t("2",245,532)
t("=1DB1.U1\n-A1",52,497); t("<4>",124,556)
w("k2",1,"fu1",0)
w("s2",2,"fu2",0)
t("230V",197,335)
# motors
el("m1",C+"p09_motor.elmt",180,620,label="+1DU1\n=1DB1.D1\n-M1",comment="3~")
el("m2",C+"p09_motor.elmt",350,620,label="+1DU1\n=1DA0.E1\n-M1",comment="1~")
el("m3",C+"p09_motor.elmt",470,620,label="+1DU1\n=1DA0.E1\n-M2",comment="1~")
t("<5>",172,672); t("<6>",343,672); t("<6>",463,672)
w("fu1",1,"m1",0)
w("s2",2,"m2",0); w("s2",2,"m3",0)
for e in ("m2","m3"):
    o(op="move_conductor_segment",element="$"+e,terminal=0,segment=2,dx=0,dy=-60)
for x in (180,240,350): dot(x,350)
dot(180,240)
# legend
de=["Gerätesteckdose","Schlüsselhauptschalter","Transformator","Frequenzumrichter Hauptm.","Hauptantrieb","Lüfter"]
en=["device socket","key main switch","transformer","FRC main drive","main drive","fan"]
for i,s in enumerate(de):
    t(str(i+1),1043,38+30*i); t(s,1062,38+30*i)
for i,s in enumerate(en):
    t(str(i+1),1043,338+30*i); t(s,1062,338+30*i)
json.dump(ops,open((ROOT_DIR + "/schematic/sheets/p09/ops.json"),"w"),ensure_ascii=False,indent=0)
print(len(ops))
