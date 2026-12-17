"""Candidate only. Use the original 03 chassis and 05 drawing envelope, not modified factory data."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'src'))
import machine, FreeCAD as App, Part
from geometry import pin,pt,box,ring,screw,X,Y,Z,cyl,holes,V
from plumbing import hose
from machine import Body
PREV=ROOT.parent/'05-Blender试配'
OUT=ROOT/'out'
OUT.mkdir(exist_ok=True)

# Translation refers to the centre of the coil frame, not the midpoint of the entire pump.
# Columns of the rigid rotation matrix are the local X, Y and Z unit vectors in 03 space.
PARAM={
 'EX5':dict(center=(-78,-147,62),old=(-69,-144,55),rot=((-1,0,0),(0,0,1),(0,1,0)),datum=43,neck=(13.2,13.5),seats=(15.75,92.25),L=122),
 'HF':dict(center=(-48,-68.75,43),old=(-52,-72,46),rot=((0,0,1),(1,0,0),(0,1,0)),datum=34.5,neck=(10,10),seats=(13.75,83.75),L=97)
}

def placement(key,old=False):
    p=PARAM[key]; r=p['rot']; axis=tuple(row[2] for row in r)
    rot=App.Rotation(V(*(row[0] for row in r)),V(*(row[1] for row in r)),V(*axis),'ZXY')
    org=pt(p['old' if old else 'center'],axis,-p['datum'])
    return App.Placement(V(*org),rot)

def coat(key):
    # Continuous analytic shape for face checks. Keep the 05 original triangle model
    # as a second, independent collision representation (meshcheck.py).
    main=key=='EX5';spec=PARAM[key]
    z0,z1,w,diam,h,t,barb=(18,68,54.3,47,32,2.5,7.2) if main else (16,53,38,33,19,2,6.6)
    a=spec['datum'];n=spec['neck'][0]
    def spine(z,b,d):return pin(d,(0,0,z),Z,b-z)
    solids=[spine(0,z0-5.5,barb),spine(z0-5.5,z0-4.5,n+1.2),spine(z0-4.5,z0,n),
            box((w,h,z1-z0),(0,0,a)),spine(z0+t,z1-t,diam),
            box((.61*w,10.5,18),(0,diam/2+2.75,z1-t-8)),
            box((w*.85,h*.77,7),(0,0,z1+3.5))]
    if main:solids.extend([spine(73,86,25),spine(86,90,16),spine(90,94.5,13.5),spine(94.5,122,14)])
    else:solids.extend([spine(58,62,18),spine(62,81.5,11),spine(81.5,86,10),spine(86,87,12),spine(87,97,6.6)])
    s=solids[0].multiFuse(solids[1:]).removeSplitter();s.Placement=placement(key).multiply(s.Placement)
    assert len(s.Solids)==1 and s.isValid()
    return s


def mount(p,axis,sign,bore,width):
    x,y,z=p;along=tuple(sign*t for t in axis);base=(x,y,22);bolt=pt(base,along,10)
    depth=4; tab=19
    eye=cyl(width,depth,p,axis)
    web=box((depth,width,z-22) if axis==X else (width,depth,z-22),(x,y,(z+22)/2))
    foot=box((tab,width,4) if axis==X else (width,tab,4),pt((x,y,24),along,(tab-depth)/2))
    s=web.fuse(eye).fuse(foot).removeSplitter().cut(cyl(bore,10,p,axis))
    return s.cut(cyl(4.4,10,bolt)),bolt


def build():
    old,meta=machine.make()
    # Only remove pump assemblies, affected lines, and the drilled sheet. Retain all other 03 parts.
    items=[t for t in old if t.page not in (43,44) and t.code not in (1402,1512,1801,1802,1803,1804)]
    base=next(t.shape.copy() for t in old if t.code==1402)
    before={}
    for t in old:
        if t.code==1216 and t.page in (43,44):
            pos=t.shape.BoundBox.Center;p=(round(pos.x,3),round(pos.y,3))
            before.setdefault(t.page,[]).append(p)
            base=base.fuse(pin(4.4,(*p,20),Z,2)).removeSplitter()
    moves=[]
    for key,spec in PARAM.items():
        main=key=='EX5';page=43 if main else 44;code=1507 if main else 1508;ax=Y if main else X
        off=(-110,0,0) if main else (0,0,75)
        def put(desc,ref,s,mat='gray'):items.append(Body(key+' · '+desc,ref,page,s,mat,off))
        put('泵身',code,coat(key),'red' if main else 'navy')
        for j,(z,d) in enumerate(zip(spec['seats'],spec['neck'])):
            p=tuple(placement(key).multVec(V(0,0,z)));support,bc=mount(p,ax,(-1,1)[j],d,26 if main else 19)
            put('减振支座',1507 if main else 1509,support,'black')
            put('M4×12',1216,screw(4,12,pt(bc,Z,-2),Z));put('垫圈',1310,ring(9,4.2,1,pt(bc,Z,4)),'steel')
            put('锁母',1314,ring(7,4,5,pt(bc,Z,5),Z,True))
            base=holes(base,[pt(bc,Z,-3)],4.4,4)
            moves.append([key,('inlet','outlet')[j],*before[page][j],*bc[:2],d,z])
    items.append(Body('底板',1402,29,base,'steel',(0,0,-38)))
    # Reference valve carried by the main pump outlet. The two terminal faces meet at Y=-68.
    opv=box((20,16,26),(-78,-60,90)).fuse(pin(12,(-78,-68,62),Y,15)).fuse(pin(10,(-78,-60,62),Z,15))
    items.append(Body('EX5 · OPV 外廓',1507,43,opv,'brass',(-110,0,0)))
    def line(label,code,page,d,pts,r,mat):
        s=hose(d,pts,r);items.append(Body(label,code,page,s,mat,(0,0,0)))
    line('泵至锅炉 · 柔性管',1512,68,10,[(-78,-60,103),(-78,-60,119),(-9,-60,119),(-9,-96,119),(-9,-96,235)],12,'gray')
    line('蓝标 · 微泵至热块',1804,49,7,[(14.5,-68.75,43),(22.5,-68.75,43),(22.5,-166,43),(22.5,-166,85),(-51,-166,85),(-51,-166,272),(-51,-96,272),(-80,-96,272),(-80,-96,258)],6,'blue')
    for code,name,start,y,x,mat in [
      (1801,'棕标 · 主泵吸水',[(-78,-190,62),(-78,-200,62),(-97,-200,62),(-97,-200,120)],-36.5,42,'umber'),
      (1803,'绿标 · 微泵吸水',[(-82.5,-68.75,43),(-97,-68.75,43),(-97,-68.75,78)],-19.5,80,'green'),
      (1802,'灰标 · OPV 回水',[(-88,-60,90),(-108,-60,90),(-108,-60,293),(-79,-60,293)],-11,98,'gray')]:
        back=[(-97,y,start[-1][2]),(-97,y,244),(-73,y,244),(-73,y,293)] if code!=1802 else [(-79,y,293)]
        line(name,code,49,7,start+back+[(x,y,293),(x,y,310),(x,-78,310),(x,-78,290)],6,mat)
    return sorted(items,key=lambda t:t.page),meta,moves
