import os as _os, pathlib as _pl
ROOT_DIR = str(next(p for p in _pl.Path(__file__).resolve().parents if (p / "schematic" / "tools" / "assemble.py").exists()))
import uuid,os,shutil
D=(ROOT_DIR + "/qet_elements/emco_pc_turn_50")
U=_os.path.expanduser("~/Library/Application Support/QElectroTech/QElectroTech/elements/emco_pc_turn_50")
def u(): return "{"+str(uuid.uuid4()).upper()+"}"
ST="line-style:normal;line-weight:normal;filling:none;color:black"
def L(x1,y1,x2,y2,st=ST): return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" end1="none" end2="none" length1="1.5" length2="1.5" style="{st}" antialias="false"/>'
def E(x,y,w,h,fill="none"): return f'<ellipse x="{x}" y="{y}" width="{w}" height="{h}" style="line-style:normal;line-weight:normal;filling:{fill};color:black" antialias="true"/>'
def A(x,y,w,h,start,angle): return f'<arc x="{x}" y="{y}" width="{w}" height="{h}" start="{start}" angle="{angle}" style="{ST}" antialias="true"/>'
def R(x,y,w,h): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" style="{ST}" antialias="false"/>'
def T(x,y,t,sz=7): return f'<text x="{x}" y="{y}" text="{t}" font="Liberation Sans,{sz},-1,5,50,0,0,0,0,0,Regular" color="#000000"/>'
def DT(x,y,info="label",sz=7,align="AlignLeft",w=-1): return f'<dynamic_text x="{x}" y="{y}" z="5" text_width="{w}" Halignment="{align}" Valignment="AlignTop" frame="false" rotation="0" keep_visual_rotation="true" text_from="ElementInfo" uuid="{u()}" font="Liberation Sans,{sz},-1,5,50,0,0,0,0,0,Regular"><text></text><info_name>{info}</info_name></dynamic_text>'
def TM(name,x,y,o): return f'<terminal uuid="{u()}" name="{name}" x="{x}" y="{y}" orientation="{o}" type="Generic"/>'
def el(fn,en,de,w,h,hx,hy,body):
    s=f'<definition version="0.100.0" type="element" link_type="simple" width="{w}" height="{h}" hotspot_x="{hx}" hotspot_y="{hy}"><uuid uuid="{u()}"/><names><name lang="en">{en}</name><name lang="de">{de}</name><name lang="fr">{en}</name></names><kindInformations><kindInformation name="type">generic</kindInformation></kindInformations><informations>EMCO PC Turn 50 recreation ({fn[:3]})</informations><description>\n'+"\n".join(body)+'</description></definition>\n'
    open(os.path.join(D,fn),"w").write(s); shutil.copy(os.path.join(D,fn),os.path.join(U,fn))
THK="line-style:normal;line-weight:hight;filling:none;color:black"
# open-circle terminal point with 4 connection sides
el("p16_node.elmt","Terminal point (open circle)","Klemmpunkt",20,20,10,10,[
 DT(4,-17), E(-3,-3,6,6),
 TM("n",0,-3,"n"),TM("s",0,3,"s"),TM("e",3,0,"e"),TM("w",-3,0,"w")])
# board plug/socket contact: wire enters from top, stem into board below
el("p16_socket.elmt","Board connector contact","Platinen-Steckkontakt",20,30,10,15,[
 DT(4,-16), L(0,-10,0,10), A(-5,-4,10,10,0,180), L(0,2,0,10,THK), L(1,2,1,10,THK), L(-1,2,-1,10,THK),
 TM("1",0,-10,"n")])
# contact map under a relay coil: 3 NO + 1 NC
b=[]
for i,(a,c) in enumerate([("1","2"),("3","4"),("5","6"),("21","22")]):
    y=i*15
    if i<3:
        b+= [L(-12,y,-4,y), L(-4,y,8,y-6), L(6,y,13,y)]
    else:
        b+= [L(-12,y,-4,y), L(-4,y,9,y-5), L(6,y,13,y), L(6,y,6,y-5)]
    b+= [T(-15 if len(a)==1 else -18,y-3,a,6), T(10,y-3,c,6)]
b.append(L(1,-3,1,43,"line-style:dashed;line-weight:normal;filling:none;color:black"))
el("p16_ctable.elmt","Relay contact map (3 NO, 1 NC)","Kontaktspiegel",40,60,20,10,b)
# PE rail, wire leaves at the bottom
el("p17_pe_rail.elmt","PE rail (terminal below)","PE-Schiene",120,40,10,30,[
 R(-6,-26,12,26), E(-3,-22,6,6), E(-3,-10,6,6),
 T(13,-20,"PE",7), T(13,-6,"PE-SCHIENE",7), T(13,6,"protective earth",7), T(13,18,"terminal",7),
 TM("PE",0,0,"s")])
# three-phase motor with U1 V1 W1 and a PE housing connection
el("p17_motor.elmt","Three-phase motor","Drehstrommotor",120,100,40,70,[
 E(-30,-30,60,60), T(-5,-4,"M",10), T(-10,12,"3~",10),
 L(-30,-60,-30,-40), L(-30,-40,-17,-25), L(0,-60,0,-30), L(30,-60,30,-40), L(30,-40,17,-25),
 L(60,-60,60,-38), L(60,-38,44,-20), A(40,-30,16,30,100,160),
 T(-27,-42,"U1",6), T(3,-42,"V1",6), T(33,-42,"W1",6), T(63,-42,"PE",6),
 DT(-90,2,"label",10,"AlignRight",55),
 TM("U1",-30,-60,"n"),TM("V1",0,-60,"n"),TM("W1",30,-60,"n"),TM("PE",60,-60,"n")])
print("ok")
# plain make contact (NO), wire top->bottom
el("p16_contact_no.elmt","Make contact (NO)","Schließer",30,50,15,25,[
 DT(-45,-12,"label",9,"AlignRight",38),
 L(0,-20,0,-8), L(0,8,0,20), L(0,8,-9,-9),
 TM("1",0,-20,"n"),TM("2",0,20,"s")])
# free-wheeling diode, cathode on top
el("p16_diode_up.elmt","Diode (cathode up)","Diode (Katode oben)",30,50,15,25,[
 DT(-40,-8,"label",9,"AlignRight",32),
 L(0,-20,0,20), L(-6,-5,6,-5), L(-6,5,6,5), L(-6,5,0,-5), L(6,5,0,-5),
 TM("K",0,-20,"n"),TM("A",0,20,"s")])
