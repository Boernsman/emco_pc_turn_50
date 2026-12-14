import json
C="common://10_electric/10_allpole/"
X="custom://emco_pc_turn_50/"
class Sheet:
    def __init__(s): s.ops=[]; s.n=0
    def op(s,**k): k.setdefault("folio","$F"); s.ops.append(k); return k
    def header(s,title,author,plant,locmach,folio="1",filename="A6./PC/ST/D"):
        s.ops.append({"op":"add_folio","id":"F"})
        for p,v in [("columns","8"),("column-width","150"),("rows","5"),("row-height","150"),("display-rows","false")]:
            s.op(op="set_folio_border",property=p,value=v)
        s.op(op="set_conductor_default",property="displaytext",value="false")
        for p,v in [("title",title),("author",author),("plant",plant),("locmach",locmach),("folio",folio),("filename",filename)]:
            s.op(op="set_folio",property=p,value=v)
    def el(s,id,path,x,y,label=None,rot=0,comment=None):
        s.op(op="add_element",id=id,path=path,x=x,y=y)
        if rot: s.op(op="rotate_element",element="$"+id,angle=rot)
        if label is not None: s.op(op="set_label",element="$"+id,label=label)
        if comment: s.op(op="set_info",element="$"+id,key="comment",value=comment)
        return "$"+id
    def w(s,a,ta,b,tb): s.op(op="add_conductor",**{"from":"$"+a,"from_terminal":ta,"to":"$"+b,"to_terminal":tb})
    def t(s,x,y,text,rot=0):
        s.n+=1; i=f"tx{s.n}"
        s.op(op="add_text",id=i,text=text,x=round(x),y=round(y))
        if rot: s.op(op="rotate_text",index="$"+i,angle=rot)
    def line(s,x1,y1,x2,y2,style=None):
        s.n+=1; i=f"sh{s.n}"
        s.op(op="add_shape",id=i,shape="line",x1=round(x1),y1=round(y1),x2=round(x2),y2=round(y2))
        if style: s.op(op="set_shape",index="$"+i,property="line-style",value=style)
    def rect(s,x1,y1,x2,y2,style="dashed"):
        s.n+=1; i=f"sh{s.n}"
        s.op(op="add_shape",id=i,shape="rectangle",x1=x1,y1=y1,x2=x2,y2=y2)
        s.op(op="set_shape",index="$"+i,property="line-style",value=style)
    def save(s,path): json.dump(s.ops,open(path,"w"),indent=0,ensure_ascii=False)
def qx(ix): return (ix-113)*0.668
def qy(iy): return (iy-100)*0.668
