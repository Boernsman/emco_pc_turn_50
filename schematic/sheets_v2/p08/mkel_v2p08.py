import os as _os, pathlib as _pl
ROOT_DIR = str(next(p for p in _pl.Path(__file__).resolve().parents if (p / "schematic" / "tools" / "assemble.py").exists()))
# Mounting-panel drawing of sheet p08 as one graphic element (no terminals).
# Part coordinates are given in scan pixels and mapped with the folio formula, relative to the element origin.
import uuid, shutil
OX, OY = 230, 300          # folio position of the element (its hotspot)
def qx(x): return round((x-113)*0.668 - OX, 1)
def qy(y): return round((y-100)*0.668 - OY, 1)
S='line-style:normal;line-weight:normal;filling:none;color:black'
T='line-style:normal;line-weight:thick;filling:none;color:black'
B='line-style:normal;line-weight:normal;filling:black;color:black'
P=[]
def U(): return '{%s}'%str(uuid.uuid4()).upper()
def L(x1,y1,x2,y2,st=S): P.append(f'<line x1="{qx(x1)}" y1="{qy(y1)}" x2="{qx(x2)}" y2="{qy(y2)}" end1="none" end2="none" length1="1.5" length2="1.5" style="{st}" antialias="false"/>')
def R(x1,y1,x2,y2,st=S): P.append(f'<rect x="{qx(x1)}" y="{qy(y1)}" width="{round((x2-x1)*0.668,1)}" height="{round((y2-y1)*0.668,1)}" style="{st}" antialias="false"/>')
def C(x,y,r,st=S): P.append(f'<ellipse x="{qx(x-r)}" y="{qy(y-r)}" width="{round(2*r*0.668,1)}" height="{round(2*r*0.668,1)}" style="{st}" antialias="true"/>')
# ---- left part: mounting plate with DIN rails
L(471,575,471,890); L(476,560,476,890)   # double left edge
L(477,560,860,560)                   # top edge
L(477,594,715,594)                   # inner top
L(508,594,508,838)                   # inner left
L(470,890,860,890,T)                 # bottom edge
R(475,837,688,872)                   # bottom cable duct
L(508,695,815,695); L(508,730,815,730)   # divider band
# upper DIN rail + contactors K1, K2
L(510,625,640,625); L(510,665,640,665); L(640,625,640,665)
for i,(a,b) in enumerate(((516,567),(569,620))):
    R(a,620,b,667)
    L(a,644,b,644)
    for k in range(5):
        C(a+6+10*k,631,3.5); C(a+6+10*k,659,3.5)
    C(b-3,614,3)
    L(a,676,a+14,676)
R(519,641,526,646,B); R(571,641,578,646,B)
# capacitor C1 and rectifier A2
C(675,622,22); C(667,618,2); C(683,618,2)
R(659,656,691,688); C(675,672,3); L(662,660,668,660); L(662,660,662,666); L(688,684,682,684); L(688,684,688,678)
# small terminal column beside the transformer
R(716,563,740,582); C(728,572,4)
R(707,600,720,662)
for k in range(10): L(707,606+6*k,720,606+6*k)
R(717,585,740,695)
L(722,670,735,670); L(722,676,735,676)
# transformer T1
R(741,560,815,695)
# vertical support at the right of the plate
R(815,585,860,822)
R(822,563,830,583); L(834,568,846,568); L(834,574,846,574); L(834,580,846,580)
# lower DIN rail
R(510,755,748,795)
# fuses F1..F4
for i in range(4):
    a=521+11*i
    R(a,735,a+11,822)
    R(a+4,752,a+7,808,B)
    C(a+5.5,742,2.5); C(a+5.5,815,2.5)
L(521,830,565,830)
# terminal strip X1 (230V)
R(565,747,619,805); L(565,760,619,760); L(565,790,619,790)
for k in range(1,6): L(565+9*k,747,565+9*k,805)
for k in range(6): R(567+9*k,752,572+9*k,758,B)
# terminal strip X2 (24V)
R(625,750,740,802); L(625,770,740,770); L(625,783,740,783)
for k in range(1,23): L(625+5*k,750,625+5*k,802)
L(632,773,655,773,T)
# tool turret board A1 (=1DD1.U1-A1)
R(749,735,815,812); L(749,745,815,745)
R(782,741,797,749); R(805,741,815,749)
R(752,757,812,797); C(781,775,9)
R(752,800,780,812); R(782,800,812,812)
# cable ducts / glands at bottom right of the plate
R(692,828,723,845); R(728,828,808,845); R(812,828,845,845)
R(692,850,845,885)
# ---- right part: card rack
R(859,560,1337,855,T)
L(1337,560,1345,568); L(1345,568,1345,897); L(1337,855,1345,862)
R(859,855,1345,897); R(869,862,1331,890)
for x in (934,1019,1115,1237): L(x,560,x,855)
for a,b in ((862,931),(937,1016),(1022,1112),(1118,1234),(1240,1334)):
    R(a+1,563,a+7,568); R(b-7,563,b-1,568); R(a+1,849,a+7,853); R(b-7,849,b-1,853)
for a,b in ((875,922),(950,1002),(1035,1099),(1139,1222),(1252,1320)):
    R(a,839,b,851); L(a+3,843,b-3,843)
# slot 1 (=1DB1.U1-A1)
for r in ((886,594,899,615),(886,620,893.5,632.5),(886,638.5,898.5,672.5),(885,747.5,898.5,779),(885,784,898.5,809)): R(*r)
# slot 2 (=1DC0.M1-A1)
for r in ((942.5,589,955,609),(943.5,615,949,632.5),(941.5,640,955,676),(941.5,690,955,725),(941.5,739,955,775),(941.5,791,954,825)): R(*r)
# slots 3+4: axis controller -A2 and SPS -A3 removed (V2); 7I76EU on an adapter plate in their place
# (position schematic, not to scale)
R(1024,575,1232,842)                                  # adapter plate
R(1036,590,1222,830,T)                                # 7I76EU PCB
R(1036,600,1062,628); L(1040,606,1058,606)            # RJ45 host port (left edge, top)
R(1038,640,1046,650,B)                                # frame-ground blade
for (x1,y1,x2,y2,n) in ((1070,592,1214,602,24),(1070,818,1214,828,24)):   # TB2/TB3 top, TB5/TB6 bottom (schematic)
    R(x1,y1,x2,y2)
    for k in range(1,n): L(x1+(x2-x1)*k/n,y1,x1+(x2-x1)*k/n,y2)
for (x1,y1,x2,y2,n) in ((1212,620,1220,700,8),(1212,720,1220,800,8)):      # TB1 field power, TB4 spindle (right edge)
    R(x1,y1,x2,y2)
    for k in range(1,n): L(x1,y1+(y2-y1)*k/n,x2,y1+(y2-y1)*k/n)
R(1100,680,1160,740); L(1100,680,1160,740); L(1160,680,1100,740)         # FPGA
R(1070,650,1090,670); R(1170,650,1195,665); R(1170,760,1195,775)
# slot 5: DIN rails with -A11 level converter, -G10 24 V supply, pull-up module, -X104/-X107 breakouts
L(1246,598,1328,598); L(1246,606,1328,606)
R(1252,588,1322,650)                                  # -A11 optocoupler module
for k in range(4): R(1258+16*k,594,1270+16*k,602,B)
for k in range(4): C(1264+16*k,630,4)
L(1246,676,1328,676); L(1246,684,1328,684)
R(1256,660,1318,730,T)                                # -G10 24 V DIN-rail supply
for k in range(6): L(1262+8*k,668,1262+8*k,676)
L(1268,700,1306,700); L(1268,706,1306,706)
L(1246,752,1328,752); L(1246,760,1328,760)
R(1252,742,1322,780)                                  # pull-up resistor terminal module
for k in range(9): L(1252+7.8*k,742,1252+7.8*k,780)
for k in range(8): R(1254+7.8*k,752,1258+7.8*k,770,B)
L(1246,804,1328,804); L(1246,812,1328,812)
R(1250,790,1284,830); R(1258,800,1276,820)            # -X104 IDC16 breakout
R(1288,790,1322,830); R(1296,800,1314,820)            # -X107 IDC14 breakout
xml=(f'<definition version="0.100.0" type="element" link_type="simple" width="600" height="240" hotspot_x="0" hotspot_y="0"><uuid uuid="{U()}"/>'
 '<names><name lang="en">Mounting panel PC Turn 50 V2 (Mesa 7I76EU)</name><name lang="de">Montageplatte PC Turn 50 V2 (Mesa 7I76EU)</name><name lang="fr">Mounting panel PC Turn 50 V2 (Mesa 7I76EU)</name></names>'
 '<kindInformations><kindInformation name="type">generic</kindInformation></kindInformations><informations>EMCO PC Turn 50 recreation</informations><description>\n'
 + '\n'.join(P) + '\n</description></definition>\n')
d=(ROOT_DIR + '/qet_elements/emco_pc_turn_50')
d2=_os.path.expanduser('~/Library/Application Support/QElectroTech/QElectroTech/elements/emco_pc_turn_50')
open(f'{d}/v2p08_mounting_panel.elmt','w').write(xml); shutil.copy(f'{d}/v2p08_mounting_panel.elmt',f'{d2}/v2p08_mounting_panel.elmt')
print(len(P),'parts')
