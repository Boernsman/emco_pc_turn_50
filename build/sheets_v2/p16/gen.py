import sys; sys.path.insert(0, sys.path[0])
from common import *
S=Sheet()
S.header("NOT-AUS KREIS / EMERGENCY OFF CIRCUIT (V2 Mesa 7I76EU)","Schörghofer","=1DA0.R1","+1DL1")
S.op(op="set_folio",property="indexrev",value="B")
AU=C+"380_signaling_operating/20_push_buttons/au.elmt"
CNO=C+"390_sensors_instruments/41_limit_switches/fin_de_course_came_no.elmt"
CNC=C+"390_sensors_instruments/41_limit_switches/fin_de_course_came_nf.elmt"
NO=X+"p16_contact_no.elmt"
COIL=C+"310_relays_contactors_contacts/01_coils/bobine3.elmt"
DI=X+"p16_diode_up.elmt"
NODE=X+"p16_node.elmt"; SOCK=X+"p16_socket.elmt"; XREF=X+"xref.elmt"; PIN=X+"pin.elmt"; CT=X+"p16_ctable.elmt"
def T(ix,iy,txt,rot=0): S.t(qx(ix),qy(iy)-6,txt,rot)
def TR(ix,iy,txt): S.t(qx(ix)-7.0*len(txt),qy(iy)-6,txt)
def cable(ix,iy,name):
    # wire-number marker: slash across the wire + underlined text (ix,iy = wire crossing)
    x,y=qx(ix),qy(iy)
    S.line(x-12,y+5,x+12,y-3); S.line(x+12,y-3,x+58,y-3); S.t(x+13,y-20,name)
# node labels (X2 terminal numbers)
L=180; L2=310
# ---- left column
S.el("x24a",XREF,110,70,"24VDC1/=.M1/1.7",rot=180)
S.el("n1",NODE,L,70,"1")
S.el("s1",AU,L,120,"-S1")
S.el("n9",NODE,L,170,"9")
S.el("xwz",XREF,250,170,"WZ/=1DD1.H1/1.2")
S.el("s2",CNO,L,230,"-S2")
S.el("n7",NODE,L,290,"7")
S.el("s3",CNC,L,350,"-S3")
S.el("n8",NODE,L,410,"8")
S.el("n8b",NODE,L2,410,"8")
S.el("xha",XREF,380,410,"HA/=1DB1.M1/1.1")
S.el("k1",COIL,L,570,"-K1")
S.el("v1",DI,240,570,"-V1",comment="1N4007")
S.el("k2",COIL,L2,570,"-K2")
S.el("v2",DI,370,570,"-V2",comment="1N4007")
S.el("xg1",XREF,110,620,"GND1/=.M1/1.7",rot=180)
S.el("n4",NODE,L,620,"4")
S.el("n4b",NODE,L2,620,"4")
S.el("xg2",XREF,890,620,"GND2")
S.el("ct1",CT,L,660); S.el("ct2",CT,L2,660)
# ---- right side
R1,R2,R3,R4,R5=600,690,750,810,870
S.el("na",NODE,R2,70,"1"); S.el("nb",NODE,R3,70,"1"); S.el("nc",NODE,R5,70,"1")
S.el("x24b",XREF,890,70,"24VDC2")
S.el("s3b",CNO,R2,130,"-S3")
S.el("k1c",NO,R3,130,"-K1")
S.el("k2c",NO,R4,130,"-K2")
S.el("s1b",AU,R5,130,"-S1")
S.el("p10",PIN,R2,240,"10"); S.el("p11",PIN,R5,240,"11")
# V2: Mesa 7I76EU TB6 field inputs (was -A2-X111:4/3/1, -A2-X110:1)
S.el("a4",SOCK,R1,420,"TB6:7"); S.el("a3",SOCK,R2,420,"TB6:6"); S.el("a1",SOCK,R3,420,"TB6:5"); S.el("b1",SOCK,R5,420,"TB6:8")
S.op(op="place_element_texts",elements=["$s1","$s2","$s3","$k1","$k2","$s3b",],where="left")
S.op(op="place_element_texts",elements=["$s1b"],where="bottom-left")
for xr,lab in (("x24a","24VDC1/=.M1/1.7"),("xg1","GND1/=.M1/1.7")):
    S.op(op="set_element_text",element="$"+xr,index=0,property="x",value=str(round(8+6.0*len(lab))))
    S.op(op="set_element_text",element="$"+xr,index=0,property="y",value="7")
# node terminals: 0=n 1=w 2=e 3=s
w=S.w
w("x24a",0,"n1",1); w("n1",2,"na",1); w("na",2,"nb",1); w("nb",2,"nc",1); w("nc",2,"x24b",0)
w("n1",3,"s1",0); w("s1",1,"n9",0); w("n9",2,"xwz",0); w("n9",3,"s2",0); w("s2",1,"n7",0)
w("n7",2,"a4",0); w("n7",3,"s3",0); w("s3",1,"n8",0); w("n8",2,"n8b",1); w("n8b",2,"xha",0)
w("n8",3,"k1",0); w("k1",0,"v1",0); w("k1",1,"v1",1); w("k1",1,"n4",0)
w("n8b",3,"k2",0); w("k2",0,"v2",0); w("k2",1,"v2",1); w("k2",1,"n4b",0)
w("xg1",0,"n4",1); w("n4",2,"n4b",1); w("n4b",2,"xg2",0)
w("na",3,"s3b",0); w("s3b",1,"p10",0); w("p10",1,"a3",0)
w("nb",3,"k1c",0); w("k1c",0,"k2c",0); w("k1c",1,"k2c",1); w("k1c",1,"a1",0)
w("nc",3,"s1b",0); w("s1b",1,"p11",0); w("p11",1,"b1",0)
# ---- board -A10 Mesa 7I76EU (V2, replaces -A2 Y4A 012 000)
S.rect(560,430,910,520,"dashdot")
for k,txt in enumerate(["=1DA0.M1","-A10","=1DA0.M1/1","=1DB1.M1/1.1"]): S.t(550-7*len(txt),437+18*k,txt)
S.t(655,468,"Mesa 7I76EU"); T(1178,895,"<5>")
for px,txt in ((600,"INPUT6"),(690,"INPUT5"),(750,"INPUT4"),(870,"INPUT7")): S.t(px-3.4*len(txt),436,txt)
S.t(575,492,"TB6: Eingänge / field inputs 5-28V")
for px,top in ((R1,True),(R5,False)):
    S.t(px-72,388,"=1DA0.M1"); S.t(px-72,404,"-A10-TB6")
# TB1 field GND reference
S.el("tb1",PIN,920,500,"TB1:6",rot=90)
S.el("xtb1",XREF,940,500,"GND/=1DA0.M1/1")
w("tb1",1,"xtb1",0)
S.t(778,492,"TB1:6-8 field GND")
# ---- texts left column
for iy in (190,347,527,696,1020):
    T(330,iy,"=.M1"); T(333,iy+28,"-X2")
T(815,188,"24VDC")
cable(375,243,"K3000"); cable(375,330,"K3000"); cable(375,397,"K3010"); cable(375,509,"K3010")
cable(375,577,"K3020"); cable(375,679,"K3020")
T(222,252,"<1>"); T(272,252,"+1DU1"); T(300,312,".7"); T(385,258,"1"); T(385,300,"2")
T(222,413,"<2>"); T(272,413,"+1DU1"); T(385,428,"13"); T(385,465,"14")
T(222,617,"<3>"); T(300,642,".5"); T(385,595,"21"); T(385,640,"22")
T(485,940,"1N4007",270); T(683,940,"1N4007",270)
for ix in (415,613):
    for k,txt in enumerate((".6","=1DB1.D1/1.5","=1DB1.D1/1.6")): S.t(qx(ix),660+15*k-8,txt)
# ---- texts right side
T(1083,320,".2"); T(1150,283,"13"); T(1150,318,"14")
T(1198,320,".2"); T(1243,278,"1"); T(1243,322,"2"); T(1285,320,".3"); T(1325,278,"1"); T(1325,320,"2")
T(1337,340,"+1DU1"); T(1378,392,".2"); T(1413,278,"11"); T(1413,322,"12")
T(1035,457,"+1DL1-X2"); T(1298,457,"+1DL1-X2")
# ---- legend (column 8)
lx,tx=1022,1045
for n,a,b in [("1","Notausschalter","emergency switch"),("2","Räderdeckelschalter","gear box switch"),("3","Türendschalter","door end switch"),("5","Axiscontroller","axiscontroller")]:
    pass
leg_de=[(167,"1","Notausschalter"),(211,"2","Räderdeckelschalter"),(255,"3","Türendschalter"),(344,"5","Mesa 7I76EU")]
leg_en=[(616,"1","emergency switch"),(661,"2","gear box switch"),(705,"3","door end switch"),(794,"5","Mesa 7I76EU")]
S.t(1018,12,"No. < >")
for iy,n,txt in leg_de+leg_en: T(1648,iy,n); T(1683,iy,txt)
T(1640,1108,"100")
S.line(1042,20,1042,750); S.line(1013,37,1200,37); S.line(1013,336,1200,336); S.line(1013,665,1200,665)
# ---- V2 note: chain is hardwired, LinuxCNC only monitors it
for k,txt in enumerate(["HINWEIS: Not-Aus-Kette -S1/-S2/-S3 -> -K1/-K2 bleibt fest verdrahtet (wie V1).",
    "LinuxCNC / 7I76EU überwacht die Kette nur (estop input INPUT4..7), schaltet sie nie.",
    "NOTE: E-stop chain is hardwired; LinuxCNC only monitors it (estop input), never switches it."]):
    S.t(440,660+16*k,txt)
for k,txt in enumerate(["PRÜFEN / VERIFY: INPUT4-7 sehen den ungeregelten X2-Bus; im Leerlauf bei hoher Netzspannung messen, über 28 V die Kette (24VDC1) aus 24VDC-F (-G10) speisen.",
    "PRÜFEN / VERIFY: inputs see the unregulated X2 bus; measure at idle with high mains, above 28 V feed the chain (24VDC1) from 24VDC-F (-G10)."]):
    S.t(110,712+16*k,txt)
S.save(sys.argv[1])
