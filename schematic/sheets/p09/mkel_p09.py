import os as _os, pathlib as _pl
ROOT_DIR = str(next(p for p in _pl.Path(__file__).resolve().parents if (p / "schematic" / "tools" / "assemble.py").exists()))
import uuid, shutil
S='line-style:normal;line-weight:normal;filling:none;color:black'
D='line-style:dashed;line-weight:normal;filling:none;color:black'
F='line-style:normal;line-weight:normal;filling:black;color:black'
def U(): return '{%s}'%str(uuid.uuid4()).upper()
def line(x1,y1,x2,y2,st=S): return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" end1="none" end2="none" length1="1.5" length2="1.5" style="{st}" antialias="false"/>'
def ell(x,y,w,h,st=S): return f'<ellipse x="{x}" y="{y}" width="{w}" height="{h}" style="{st}" antialias="true"/>'
def txt(t,x,y,size=8): return f'<text text="{t}" x="{x}" y="{y}" rotation="0" font="Liberation Sans,{size},-1,5,50,0,0,0,0,0,Regular" color="#000000"/>'
def dyn(info,x,y,size=9,align="AlignLeft",width=-1): return f'<dynamic_text x="{x}" y="{y}" z="5" text_width="{width}" Halignment="{align}" Valignment="AlignTop" frame="false" rotation="0" keep_visual_rotation="true" text_from="ElementInfo" uuid="{U()}" font="Liberation Sans,{size},-1,5,50,0,0,0,0,0,Regular"><text></text><info_name>{info}</info_name></dynamic_text>'
def term(x,y,o,n): return f'<terminal uuid="{U()}" name="{n}" x="{x}" y="{y}" orientation="{o}" type="Generic"/>'
def el(name,w,h,hx,hy,parts):
    return (f'<definition version="0.100.0" type="element" link_type="simple" width="{w}" height="{h}" hotspot_x="{hx}" hotspot_y="{hy}"><uuid uuid="{U()}"/>'
      f'<names><name lang="en">{name}</name><name lang="de">{name}</name><name lang="fr">{name}</name></names><kindInformations><kindInformation name="type">generic</kindInformation></kindInformations>'
      f'<informations>EMCO PC Turn 50 recreation</informations><description>\n'+'\n'.join(parts)+'</description></definition>\n')
E={}
# 2-pole key switch, NO; terminals 0 TL(1),1 TR(3),2 BL(2),3 BR(4)
E['p09_keyswitch2']=el('Key switch 2-pole NO',160,70,110,20,[
 line(0,0,0,10),line(0,30,0,40),line(0,30,-7,8),
 line(40,0,40,10),line(40,30,40,40),line(40,30,33,8),
 line(-4,20,36,20,D),
 ell(-50,16,8,8), line(-42,20,-34,20), line(-34,20,-30,25), line(-30,25,-25,13),
 line(-25,13,-21,25), line(-21,25,-17,13),
 dyn('label',-105,-15,10),
 term(0,0,'n','1'),term(40,0,'n','3'),term(0,40,'s','2'),term(40,40,'s','4')])
# transformer: terminals 0 top(110V) 1 left tap(230V) 2 bottom(18V)
E['p09_transformer']=el('Transformer 230/110V-18V',100,100,30,10,[
 ell(-20,0,40,40), ell(-20,28,40,40), line(0,68,0,70),
 ell(-2.5,-2.5,5,5,F), ell(-22.5,17.5,5,5,F), ell(-2.5,65.5,5,5,F),
 txt('110V',6,-4,7), txt('18V',5,80,7),
 dyn('label',32,18,10),
 term(0,0,'n','110V'),term(-20,20,'w','230V'),term(0,70,'s','18V')])
# NO contact vertical, terminals 0 top 1 bottom
E['p09_contact_no']=el('NO contact',100,40,80,0,[
 line(0,0,0,8),line(0,30,0,40),line(0,30,-7,8),
 dyn('label',-75,-2,10),
 term(0,0,'n','1'),term(0,40,'s','2')])
# motor: terminal top, circle; comment shows 3~ / 1~
E['p09_motor']=el('Motor',120,50,90,0,[
 ell(-22,0,44,44), txt('M',-5,18,10), dyn('comment',-7,22,10),
 dyn('label',-88,4,10,'AlignRight',60),
 term(0,0,'n','1')])
d=(ROOT_DIR + '/qet_elements/emco_pc_turn_50')
d2=_os.path.expanduser('~/Library/Application Support/QElectroTech/QElectroTech/elements/emco_pc_turn_50')
for k,v in E.items():
    open(f'{d}/{k}.elmt','w').write(v); shutil.copy(f'{d}/{k}.elmt',f'{d2}/{k}.elmt')
print('ok')
