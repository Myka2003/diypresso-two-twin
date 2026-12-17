"""diyPresso Two 03 • CC BY-SA 4.0 adaptation, see README. mm, +Z up, -Y front."""
from pathlib import Path
import sys
from dataclasses import dataclass
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'src'))
import FreeCAD  # Part needs its runtime first
import Part
from parts import box,cylinder as cyl,prism,V
from models import frame
from geometry import X,Y,Z,NX,NY,NZ,pin,ring,holes,tnut,screw
from inside import mounted, TOP_MOUNT_X, TOP_MOUNT_Y
from front import front
from plumbing import water,TANK

@dataclass
class Body:
    name: str
    code: int
    page: int
    shape: object
    mat: str
    offset: tuple
    cover: bool=False


SCALE_SHIFT=8.0  # study variable, NOT a manufacturer datum


def make(scale_shift=SCALE_SHIFT):
    items=[]
    def add(name,code,page,shape,mat='steel',offset=(0,0,0),cover=False):
        items.append(Body(name,code,page,shape,mat,offset,cover))
    base,_,data=frame()
    for part in base:
        idx=next(k for s,k in [('底梁',1201),('后立柱',1202),('前立柱',1203),('横梁',1204),('顶梁',1205),('斜梁',1206),('连接块',1207),('转接块',1208)] if s in part.label)
        p={1:24,3:25,12:27,21:32,24:33,25:34,28:35}[part.step]
        add(part.label,idx,p,part.shape,{'alu':'alu','joint':'gray','print':'black'}[part.role])
    for x in (-123,123):
        for y in (-340,-40):
            seat=(x,y,-2)
            foot=ring(18,4.4,10,(x,y,-10)).cut(cyl(9,8,(x,y,-6)))
            add('橡胶脚',1210,28,foot,'black')
            add('脚垫螺钉',1214,28,screw(4,6,seat,Z),'gray')
            add('脚垫槽母',1211,28,tnut(seat,Z,Y),'gray')
    data['scale_shift']=scale_shift
    scale_y=-106+scale_shift
    mounted(add,scale_y);front(add);skin(add,scale_y);tray(add);water(add)
    return sorted(items,key=lambda o:o.page),data


def skin(add,scale_y):
    # p86–87. Recess the clear insert inside the frame: do not stack 3 mm
    # of acrylic under a 2 mm panel and expect a 6 mm screw to reach the slot nut.
    rear=box((266,2,347),(0,11,173.5)).cut(box((193,6,243),(0,11,184)))
    ro=(0,150,0)
    for s in (-1,1):
        for x,z,rail in [(123,38,Z),(123,305,Z),(84,10,X),(84,337,X)]:
            p=(s*x,12,z);rear=holes(rear,[p],4.4,3,NY)
            add('后板槽母',1211,87,tnut(p,NY,rail),'gray')
            add('后板固定螺钉',1302,87,screw(4,6,p,NY),'gray',ro,True)
    add('后板',1404,87,rear,'steel',ro,True)
    pane_back=box((220,3,303),(0,8.5,173.5)).cut(box((15,6,12),(57,8.5,86)))
    usb=box((36,5,16),(57,4.5,86)).fuse(box((14,6,11),(57,10,86)))
    usb=usb.cut(box((9,8,6),(57,10,86)))
    for x in (44,70):
        p=(x,10,86);pane_back=holes(pane_back,[p],3.4,4,NY);usb=holes(usb,[p],3,7,NY)
        add('USB 座螺钉',1213,86,screw(3,6,p,NY),'gray',ro,True)
    add('机内 USB · 仅面板座',1713,86,usb,'black',ro,True)
    add('后窗',1407,86,pane_back,'glass',ro,True)
    add('C14 电源座',1610,72,box((30,7,23),(60,15.5,30)),'black',ro,True)
    add('总开关',1611,72,box((19,7,23),(90,15.5,30)),'red',ro,True)
    for s in [-1,1]:
        off=(148*s,0,0);pg=91 if s<0 else 93
        def pane(x,t,points):return prism([(x,y,z) for y,z in points],(t,0,0))
        outline=[(10,0),(-370,0),(-370,47),(-209,47),(-209,276),(-137,347),(10,347)]
        window=[(-15,26),(-182,26),(-182,263),(-122,323),(-15,323)]
        metal=pane(133*s,2*s,outline).cut(pane(132*s,4*s,window))
        # Four vertical pairs plus the fastening row on the long rail; threads simplified.
        for y,z in [(-30,10),(-180,10),(-273,10),(-353,10),(0,62),(0,242),(-197,78),(-197,168),(-36,337),(-115,337)]:
            p=(135*s,y,z);ax=(-s,0,0);metal=holes(metal,[p],4.4,3,ax)
            add('侧板螺钉',1302,pg,screw(4,6,p,ax),'gray',off,True)
            add('侧板槽母',1211,pg,tnut(p,ax,Z if y in (0,-197) else Y),'gray')
        add('侧板',1410 if s<0 else 1409,pg,metal,'steel',off,True)
        glass=pane(130*s,3*s,[(-10,22),(-165,22),(-165,42),(-187,42),(-187,266),(-126,327),(-10,327)])
        slots=[box((6,2.5,12),(131*s,y,z)) for z in (39,308) for y in range(-104,-23,5)]
        glass=glass.cut(Part.makeCompound(slots))
        add('侧窗',1406 if s<0 else 1405,pg-1 if s<0 else pg,glass,'glass',(123*s,0,0),True)
    tank=(124,0,71)
    add('1.5 L 水箱',1703,92,box((74,85,244),(69,scale_y,165)),'water',tank)
    # Lid bores stay registered with frame-side hose ends and filler.
    lid=box((78,89,9),(69,scale_y,291.5)).cut(cyl(39,12,(71,-106,291)))
    add('水箱加水护圈',1502,92,ring(39,32,9,(71,-106,287)),'gray',tank)
    add('水箱盖',1704,92,holes(lid,TANK,16,14),'black',tank)
    for p in TANK:add('水箱护圈',1501,92,ring(16,11,9,(p[0],p[1],287)),'gray',tank)
    top=box((266,145,2),(0,-62.5,348)).cut(cyl(39,6,(71,-106,348)))
    above=(0,0,184)
    for x in TOP_MOUNT_X:
        p=(x,TOP_MOUNT_Y,349);top=holes(top,[p],4.4,3,NZ)
        add('顶板隔套',1325,94,ring(12,4.4,8,(x,TOP_MOUNT_Y,339)),'black',above,True)
        add('顶板固定螺钉',1304,94,screw(4,20,p,NZ),'gray',above,True)
    add('顶盖',1408,94,top,'steel',above,True)
    add('顶盖护圈',1502,94,ring(39,32,2,(71,-106,347)),'black',above,True)
    # Only the lid bears the funnel. Leave an annular gap above the weighed tank.
    funnel=Part.makeCone(9,16,53,V(71,-106,294)).fuse(pin(32,(71,-106,347),Z,2)).fuse(pin(42,(71,-106,349),Z,2))
    add('加水漏斗',1505,95,funnel.cut(cyl(14,60,(71,-106,322))),'gray',above,True)
    add('水箱顶盖',1503,95,cyl(38,4,(71,-106,353)),'black',above,True)


def tray(add):
    off=(0,-110,-58)
    # The two flanges now seat on the long rails. 2 front screws enter a solid lip.
    def put(n,c,p,b,m='steel'):add(n,c,p,b,m,off)
    pan=box((264,157,25),(0,-291.5,32.5)).cut(box((216,140,25),(0,-290,36)))
    front=box((266,2,47),(0,-371,23.5))
    for x in [-95,95]:
        p=(x,-372,33);front=holes(front,[p],3.3,3,Y);pan=holes(pan,[p],3,9,Y)
        put('盘前板螺钉',1307,96,screw(3,8,p,Y),'gray')
    put('接水盘 · 双轨承托',1705,96,pan,'black');put('接水盘前板',1412,96,front)
    put('盘内衬板',1414,96,box((165,134,1),(23,-290,24)))
    put('蒸汽区横片',1416,96,box((43,92,1),(-84,-293,24)))
    for y in (-338,-248):put('蒸汽区竖片',1415,96,box((43,1,16),(-84,y,32.5)))
    grate=box((264,159,2),(0,-290,46))
    cuts=[box((3.6,55,4),(i*7,y,46)) for i in range(-14,15) for y in (-322,-258) if not (abs(i)<=1 and y==-258)]
    cuts.extend(box((3.6,33,4),(i*7,-269,46)) for i in (-1,0,1))
    cuts.append(cyl(15,6,(0,-241,46)))
    put('接水格栅',1411,97,grate.cut(Part.makeCompound(cuts)),'alu')
