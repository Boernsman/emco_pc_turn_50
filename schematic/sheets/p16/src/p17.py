import sys; sys.path.insert(0, sys.path[0])
from common import *
S=Sheet()
S.header("HAUPTANTRIEB LEISTUNG / MAIN DRIVE POWER","Schörghofer","=1DB1.D1","+1DL1")
NO=X+"p16_contact_no.elmt"; NODE=X+"p16_node.elmt"; SOCK=X+"p16_socket.elmt"; XREF=X+"xref.elmt"
FUSE=C+"200_fuses_protective_gears/10_fuses/pojistka1p.elmt"
def T(ix,iy,txt): S.t(qx(ix),qy(iy)-6,txt)
def TR(ix,iy,txt): S.t(qx(ix)-7.0*len(txt),qy(iy)-6,txt)
S.el("xl",XREF,290,60,"230VAC1/=1DA0.E1/1.5",rot=180)
S.el("xn",XREF,290,110,"N1/=1DA0.E1/1.5",rot=180)
for xr,lab in (("xl","230VAC1/=1DA0.E1/1.5"),("xn","N1/=1DA0.E1/1.5")):
    S.op(op="set_element_text",element="$"+xr,index=0,property="x",value=str(round(8+6.0*len(lab))))
    S.op(op="set_element_text",element="$"+xr,index=0,property="y",value="7")
S.el("n3",NODE,440,60,"3"); S.el("n6",NODE,520,110,"6")
S.el("k1a",NO,610,180,"-K1"); S.el("k2a",NO,610,240,"-K2")
S.el("k1b",NO,720,180,"-K1"); S.el("k2b",NO,720,240,"-K2")
for k in ("k1a","k2a","k1b","k2b"):
    S.op(op="set_element_text",element="$"+k,index=0,property="y",value="4")
    S.op(op="set_info",element="$"+k,key="comment",value="=1DA0.R1")
S.el("pe",X+"p17_pe_rail.elmt",320,240)
S.el("c1",SOCK,320,330,"1"); S.el("c2",SOCK,440,330,"2"); S.el("c3",SOCK,520,330,"3"); S.el("c4",SOCK,610,330,"4"); S.el("c5",SOCK,720,330,"5")
for i,(x,p) in enumerate(((420,"2"),(450,"3"),(480,"4"),(510,"1"))):
    S.el(f"d{p}",SOCK,x,530,p,rot=180)
    S.op(op="set_element_text",element=f"$d{p}",index=0,property="x",value="-4")
    S.op(op="set_element_text",element=f"$d{p}",index=0,property="y",value="-2")
S.el("m1",X+"p17_motor.elmt",450,660,"-M1",comment="0,37kW 220/380V 1370U/min IP54")
S.el("f1",FUSE,450,410,"-F1",comment="100mAT"); S.el("f2",FUSE,510,410,"-F2",comment="4AFF")
S.op(op="place_element_texts",elements=["$f1","$f2"],where="left")
w=S.w
# node: 0=n 1=w 2=e 3=s
w("xl",0,"n3",1); w("n3",2,"k1a",0); w("k1a",1,"k2a",0); w("k2a",1,"c4",0); w("n3",3,"c2",0)
w("xn",0,"n6",1); w("n6",2,"k1b",0); w("k1b",1,"k2b",0); w("k2b",1,"c5",0); w("n6",3,"c3",0)
w("pe",0,"c1",0)
for p,t in (("2",0),("3",1),("4",2),("1",3)): w("d"+p,0,"m1",t)
# board A1
S.rect(250,340,810,520,"dashdot")
S.line(320,340,320,450,"dashed"); S.line(320,450,510,450,"dashed"); S.line(510,450,510,520,"dashed")
# texts
TR(758,180,"=1DA0.C1"); TR(758,208,"-X1"); TR(890,246,"=1DA0.C1"); TR(890,273,"-X1")
T(812,180,"230V 1/N/PE~50/60Hz")
for cx,a,b in ((1007,"3","4"),(1162,"5","6")):
    px=cx+28
    TR(cx,350,"=1DA0.R1"); TR(cx,440,"=1DA0.R1")
    TR(cx,415,"/1.2" ); TR(cx,507,"/1.3")
    for y0 in (348,437): T(px,y0,a); T(px,y0+40,b)
TR(580,570,"=.U1"); TR(580,597,"-A1-X3")
T(757,652,"<1>"); T(890,652,"<1>"); T(1022,652,"<2>"); T(1176,652,"<2>")
T(965,728,"Y4A400000")
TR(478,745,"=.U1"); TR(478,772,"-A1"); TR(478,790,"=.M1/1.1"); T(505,766,"<3>")
TR(733,893,"=.U1"); TR(733,921,"-A1-X2")
x1,y1=qx(713),qy(998); x2,y2=qx(915),qy(953)
S.line(x1,y1,x2,y2); S.line(x2,y2,qx(968),y2); S.t(qx(912),qy(940)-6,"3030")
TR(730,1078,"+1DU1")
for k,txt in enumerate(("0,37kW","220/380V","1370U/min","Schutzart IP54")): T(900,1053+19.3*k,txt)
T(783,1143,"<4>")
# legend
S.t(1018,12,"No. < >")
leg=[(177,"1","Versorgung Steuerelekt."),(222,"2","Versorgung Leistungselekt."),(266,"3","Hauptantriebsplatine"),(311,"4","Hauptmotor"),
     (628,"1","supply control electronic"),(672,"2","supply power electronic"),(716,"3","main drive board"),(761,"4","main motor")]
for iy,n,txt in leg: T(1648,iy,n); T(1678,iy,txt)
T(1640,1119,"100")
S.line(1042,20,1042,750); S.line(1013,43,1200,43); S.line(1013,343,1200,343); S.line(1013,673,1200,673)
S.save(sys.argv[1])
