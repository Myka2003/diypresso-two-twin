"""diyPresso Two • CC BY-SA 4.0 adaptation, see README. Millimetres, +Z up, -Y front.
Only stock lengths and certain nominal dimensions are known. The rest is a study in packaging.
"""
from pathlib import Path
import sys
from math import sqrt
from dataclasses import dataclass
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'src'))
import FreeCAD as App  # Must precede Part for headless initialization.
import Part
from parts import box,cylinder as cyl,prism,V
from models import frame

@dataclass
class Body:
    name: str
    code: int
    page: int
    shape: object
    mat: str
    offset: tuple
    cover: bool=False


def rod(d,a,b):
    v=V(*b)-V(*a)
    return Part.makeCylinder(d/2,v.Length,V(*a),v)


def make():
    items=[]
    def add(name,code,page,shape,mat='steel',offset=(0,0,0),cover=False):
        items.append(Body(name,code,page,shape,mat,offset,cover))
    base,_,data=frame()
    for part in base:
        idx=next(k for s,k in [('底梁',1201),('后立柱',1202),('前立柱',1203),('横梁',1204),('顶梁',1205),('斜梁',1206),('连接块',1207),('转接块',1208)] if s in part.label)
        p={1:24,3:25,12:27,21:32,24:33,25:34,28:35}[part.step]
        add(part.label,idx,p,part.shape,{'alu':'alu','joint':'gray','print':'black'}[part.role])
    X,Y=(1,0,0),(0,1,0)
    for x in (-123,123):
        for y in (-340,-40):add('橡胶脚',1210,28,cyl(18,10,(x,y,-5)),'black',(0,0,-30))
    add('底板',1402,29,box((226,195,2),(0,-108.5,21)),'steel',(0,0,-38))
    add('电控隔板',1403,30,box((220,3,304),(0,-44,174)),'frost',(0,38,0))
    # Rear view on p.50: from the front of this coordinate system left/right are reversed.
    add('PCB · MKR WiFi 1010 总成',1714,38,box((90,10,74),(32,-35,202)),'pcb',(0,72,0))
    add('控制器模块示意',1714,38,box((60,8,25),(38,-26,194)),'chip',(0,72,0))
    for i in range(4):
        x=-67.5+i*45
        add(f'SSR · {i+1}',1710,39,box((42,23,58),(x,-31,109)),'gray',(0,72,-30))
        add('SSR 标签面',1710,39,box((38,1,28),(x,-19,109)),'ivory',(0,72,-30))
    add('5 V 电源 · RS-15-5',1711,40,box((51,28,63),(-60,-28.5,204)),'steel',(0,72,40))
    # The two pumps and scale are shown as envelopes, with neither hoses nor cable looms.
    pump=(-110,0,-26)
    add('EX5 · 泵身',1507,43,cyl(45,66,(-68,-140,55),Y),'red',pump)
    add('EX5 · 接头',1507,43,cyl(22,29,(-68,-92.5,55),Y),'brass',pump)
    add('EX5 · 进水侧',1507,43,cyl(14,18,(-68,-182,55),Y),'ivory',pump)
    for y in (-171,-111):add('EX5 · 减振座',1507,43,box((54,8,10),(-68,y,27)),'black',pump)
    add('微泵 HF',1508,44,cyl(34,47,(-74,-80,110)),'gray',(-98,0,0))
    add('微泵 HF · 上端',1508,44,cyl(20,10,(-74,-80,138.5)),'brass',(-98,0,0))
    for z in (23.5,38.5):add('称重垫块',1708,46,box((18,18,3),(71,-106,z)),'frost',(76,0,0))
    add('水箱称重传感器',1709,46,box((58,15,12),(73,-106,31)),'alu',(76,0,0))
    add('秤台',1707,46,box((81,92,3),(69,-106,41.5)),'frost',(76,0,0))
    ring=box((81,92,5),(69,-106,45.5)).cut(box((76,87,7),(69,-106,45.5)))
    add('秤台定位环',1706,46,ring,'frost',(76,0,0))
    th=(-125,0,35)
    add('蒸汽热块',1601,48,cyl(76,49,(-81,-118,207),X),'alu',th)
    for idx,x in [(1417,-106.5),(1418,-55.5)]:add('热块夹板',idx,48,cyl(80,2,(x,-118,207),X),'steel',th)
    add('180° 温控器',1604,47,cyl(20,10,(-49.5,-118,207),X),'black',th)
    # Front fascia: estimated 45° bend, separate visual facets.
    face=(0,-95,0)
    add('前面板 · 立面',1401,56,box((266,2,255),(0,-208,147.5)),'steel',face,True)
    def slant(shape):
        shape.rotate(V(),V(1,0,0),45);shape.translate(V(0,-172,311));return shape
    slope=box((266,101.8,2),(0,0,1)).cut(box((86,34,6),(0,0,1)))
    add('前面板 · 斜面',1401,56,slant(slope),'steel',face,True)
    add('蒸汽按键',1513,58,slant(cyl(16,9,(-77,0,6.5))),'gray',face)
    add('LCD · 20×4',1715,59,slant(box((86,34,5),(0,0,-0.6))),'lcd',face)
    add('编码器',1511,60,slant(cyl(9,8,(76,0,-4))),'gray',face)
    add('旋钮',1510,60,slant(cyl(25,19,(76,0,11.5))),'black',face)
    arm=(-82,-125,5)
    add('蒸汽阀体',1608,56,cyl(23,53,(-80,-235.5,221),Y),'steel',arm)
    add('蒸汽摇杆',1608,56,cyl(11,27,(-80,-275.5,221),Y),'steel',arm)
    add('蒸汽摇杆握把',1608,56,Part.makeCone(9,14,36,V(-80,-289,221),V(0,-1,0)),'black',arm)
    path=[(-80,-249,209.5),(-80,-249,163),(-80,-258,150),(-80,-290,138),(-80,-302,124),(-80,-313,69)]
    wand=rod(9,path[0],path[1])
    for a,b in zip(path[1:],path[2:]): wand=wand.fuse(rod(9,a,b))
    add('蒸汽棒',1608,56,wand,'steel',arm)
    add('蒸汽喷嘴',1608,56,rod(12,path[-1],(-80,-315,59)),'gray',arm)
    g=(0,-162,0)
    add('E61 法兰',1514,62,cyl(85,15,(0,-216.5,192),Y),'gray',g)
    cone=Part.makeCone(34,18,75,V(0,-293,165.5))
    add('E61 连接体',1514,62,box((47,38,50),(0,-243,196)).cut(cone),'steel',g)
    add('E61 冲煮头',1514,62,cyl(84,25,(0,-293,153)),'steel',g)
    add('E61 锥体',1514,62,cone,'alu',g)
    add('E61 顶盖',1514,62,cyl(31,9,(0,-293,245)),'brass',g)
    add('压力表',1514,62,cyl(36,21,(0,-325,202),Y).cut(cone),'gray',g)
    add('表盘',1514,62,cyl(31,1,(0,-336,202),Y),'ivory',g)
    add('表针',1514,62,rod(1.6,(0,-337.3,202),(-8,-337.3,210)),'black',g)
    bar=cyl(23,39.5,(43.25,-254,189),X).fuse(rod(7,(63,-254,189),(63,-273,154)))
    add('萃取拨杆',1514,62,bar,'steel',g)
    add('拨杆握把',1514,62,rod(15,(63,-273,154),(63,-288,126)).cut(bar),'black',g)
    boiler=(0,0,137)
    add('0.6 L 铜锅炉',1517,64,cyl(69,133,(-9,-151,165)),'copper',boiler)
    for z in (95,235):add('锅炉端盖',1517,64,cyl(73,7,(-9,-151,z)),'brass',boiler)
    for z in (172,211):add('E61 连管 · 轴线示意',1515,64,cyl(10,21,(-9,-196, z),Y),'copper',boiler)
    # Rear and top covers, side rails, reservoir and tray. These are NOT cut patterns.
    rear=box((266,2,347),(0,14,173.5)).cut(box((193,6,243),(0,14,184)))
    add('后板',1404,87,rear,'steel',(0,150,0),True)
    add('后窗',1407,86,box((258,3,337),(0,11.5,173.5)),'glass',(0,120,0),True)
    add('C14 电源座',1610,72,box((30,7,23),(60,18.5,30)),'black',(0,150,0),True)
    add('总开关',1611,72,box((19,7,23),(90,18.5,30)),'red',(0,150,0),True)
    for side in [-1,1]:
        def skin(x,thick,points):return prism([(x,y,z) for y,z in points],(thick,0,0))
        outline=[(10,0),(-370,0),(-370,47),(-207,47),(-207,275),(-135,347),(10,347)]
        window=[(-10,22),(-187,22),(-187,267),(-127,327),(-10,327)]
        metal=skin(133*side,2*side,outline).cut(skin(132*side,4*side,window))
        add('侧板',1410 if side<0 else 1409,91 if side<0 else 93,metal,'steel',(148*side,0,0),True)
        pane=skin(110*side,3*side,window)
        add('侧窗',1406 if side<0 else 1405,90 if side<0 else 93,pane,'glass',(123*side,0,0),True)
    tank=(124,0,71)
    add('1.5 L 水箱',1703,92,box((74,85,244),(69,-106,165)),'water',tank)
    add('水箱盖',1704,92,box((78,89,9),(69,-106,291.5)),'black',tank)
    top=box((266,145,2),(0,-62.5,348)).cut(cyl(34,6,(71,-106,348)))
    add('顶盖',1408,94,top,'steel',(0,0,184),True)
    add('加水漏斗',1505,95,Part.makeCone(9,16,53,V(71,-106,296)),'black',(0,0,184),True)
    add('水箱顶塞',1503,95,cyl(38,6,(71,-106,352)),'black',(0,0,184),True)
    tray=(0,-110,-58)
    pan=box((224,154,25),(0,-290,32.5)).cut(box((216,146,25),(0,-290,36)))
    add('接水盘',1705,96,pan,'black',tray)
    add('接水盘前板',1412,96,box((266,2,47),(0,-371,23.5)),'steel',tray)
    grate=box((264,159,2),(0,-290,46))
    cuts=[box((3.6,55,4),(i*7,y,46)) for i in range(-14,15) for y in (-322,-258)]
    add('接水格栅',1411,97,grate.cut(Part.makeCompound(cuts)),'alu',tray)
    handle=(0,-190,-27)
    add('双份粉碗',1901,98,cyl(73,21,(0,-293,130)),'gray',handle)
    add('手柄金属颈',1901,98,cyl(17,25,(0,-342,130),Y),'steel',handle)
    add('手柄',1901,98,cyl(26,100,(0,-404.5,130),Y),'black',handle)
    return sorted(items,key=lambda o:o.page),data
