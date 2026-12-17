"""Assembly manual pp.56–70. All hole locations and union dimensions illustrative."""
import math
import Part
from geometry import X,Y,Z,NX,NY,NZ,V,pt,pin,ring,cyl,box,prism,holes,tnut,screw,rod,orient,hexagon


def front(add):
    off=(0,-95,0)
    # Single bent sheet: both facets share a mitred bend and the diagonal profile plane.
    k=468+10*math.sqrt(2)
    profile=[(-207,20),(-207,k-207),(347-k,347),(347-k-math.sqrt(2),347+math.sqrt(2)),(-209,k-209+math.sqrt(8)),(-209,20)]
    face=prism([(-133,y,z) for y,z in profile],(266,0,0))
    face=face.cut(orient(box((86,34,6),(0,0,1))))
    for x in (-123,123):
        for z in (57,251):
            p=(x,-209,z);face=holes(face,[p],4.4,3,Y)
            add('前板固定螺钉',1302,67,screw(4,6,p,Y),'gray',off)
            add('前柱槽母',1211,67,tnut(p,Y,Z),'gray')
        p=(x,0,2);face=face.cut(orient(pin(4.4,p,NZ,3)))
        add('斜板固定螺钉',1302,67,orient(screw(4,6,p,NZ)),'gray',off)
        add('斜梁槽母',1211,67,orient(tnut(p,NZ,Y)),'gray')
    def inclined(title,ref,page,shape,mat='gray'):add(title,ref,page,orient(shape),mat,off)
    coords=[(x,y,2) for x in (-49,49) for y in (-25,25)]
    face=face.cut(orient(Part.makeCompound([pin(3.4,p,NZ,4) for p in coords])))
    inclined('屏幕电路板',1715,59,holes(box((110,59,1.6),(0,0,-10.5)),coords,3.4,15,NZ),'pcb')
    inclined('LCD · 20×4',1715,59,box((86,34,9),(0,0,-5.2)),'lcd')
    bezel=box((94,42,7),(0,0,-6.2)).cut(box((86,34,10),(0,0,-6)))
    inclined('LCD 边框',1715,59,bezel,'black')
    inclined('屏幕隔热板',1413,59,holes(box((110,59,1.5),(0,0,-23.05)),coords,3.4,28,NZ),'steel')
    for p in coords:
        inclined('屏幕前隔套',1328,59,ring(7,3.4,9.7,pt(p,NZ,2),NZ),'black')
        inclined('屏幕后隔套',1329,59,ring(7,3.4,11,pt(p,NZ,13.3),NZ),'black')
        inclined('屏幕 M3×30',1301,59,screw(3,30,p,NZ))
        inclined('屏幕锁母',1313,59,ring(5.5,3,3.4,pt(p,NZ,25.8),NZ,True))
    face=face.cut(orient(cyl(7.4,6,(76,0,1))))
    inclined('蒸汽按键',1513,58,cyl(16,9,(-77,0,6.5)))
    inclined('编码器隔套',1506,60,ring(14,7.1,4,(76,0,0),NZ),'black')
    knob=cyl(19,12,(76,0,-10)).fuse(pin(7,(76,0,-4),Z,11))
    inclined('编码器',1511,60,knob)
    inclined('旋钮垫片',1311,60,ring(13,7.1,1,(76,0,2)))
    inclined('旋钮螺母',1315,60,ring(11,7,4,(76,0,3),Z,True),'brass')
    inclined('旋钮',1510,60,cyl(25,16,(76,0,15)),'black')
    # Joystick through the front plate and captured by a nut on its back.
    arm=(-82,-125,5)
    face=holes(face,[(-80,-210,221)],13.5,5,Y)
    add('蒸汽阀体',1608,56,cyl(23,53,(-80,-235.5,221),Y).fuse(pin(13,(-80,-209,221),Y,14)),'steel',arm)
    add('摇杆螺母',1317,56,ring(19,13,8,(-80,-207,221),Y,True),'brass',arm)
    add('蒸汽摇杆',1608,56,cyl(11,27,(-80,-275.5,221),Y),'steel',arm)
    add('蒸汽摇杆握把',1608,56,Part.makeCone(9,14,36,V(-80,-289,221),V(0,-1,0)),'black',arm)
    valve=cyl(23,53,(-80,-235.5,221),Y)
    add('蒸汽棒锁套',1608,56,pin(17,(-80,-249,214),NZ,17).cut(valve),'brass',arm)
    path=[(-80,-249,197),(-80,-249,163),(-80,-258,150),(-80,-290,138),(-80,-302,124),(-80,-313,69)]
    wand=rod(9,path[0],path[1])
    for a,b in zip(path[1:],path[2:]): wand=wand.fuse(rod(9,a,b))
    add('蒸汽棒',1608,56,wand,'steel',arm)
    add('蒸汽喷嘴',1608,56,rod(12,path[-1],(-80,-315,59)),'gray',arm)
    add('萃取微动开关',1607,61,box((17,16,24),(53,-199,189)),'black',off)
    # Two independent M8 fasteners and two pipe seats through gasket and front panel.
    g=(0,-162,0)
    studs=[(x,-210.5,192) for x in (-26,26)]
    pipes=[(-9,-210.5,z) for z in (172,211)]
    gasket=cyl(85,1.5,(0,-209.75,192),Y)
    for pts,d in [(studs,8.5),(pipes,14)]:
        face=holes(face,pts,d,5,Y);gasket=holes(gasket,pts,d,5,Y)
    add('折弯前面板',1401,56,face,'steel',off,True)
    add('E61 密封垫',1609,62,gasket,'black',g)
    flange=cyl(85,13.5,(0,-217.25,192),Y)
    for p in studs:
        flange=holes(flange,[p],8,10,NY)
        add('E61 双头螺栓',1308,62,pin(8,pt(p,NY,9),Y,23),'steel',g)
        add('E61 垫圈',1312,62,ring(16,8.5,1.5,pt(p,Y,3.5),Y),'steel',g)
        add('E61 锁紧螺母',1316,62,ring(13,8,8,pt(p,Y,5),Y,True),'gray',g)
    add('E61 法兰',1514,62,flange,'gray',g)
    cone=Part.makeCone(34,18,75,V(0,-293,165.5))
    add('E61 连接体',1514,62,box((47,38,50),(0,-243,196)).cut(cone),'steel',g)
    add('E61 冲煮头',1514,62,cyl(84,25,(0,-293,153)),'steel',g)
    add('E61 锥体',1514,62,cone,'alu',g)
    add('E61 顶盖',1514,62,cyl(31,9,(0,-293,245)),'brass',g)
    add('压力表',1514,62,cyl(36,21,(0,-325,202),Y).cut(cone),'gray',g)
    add('表盘',1514,62,cyl(31,1,(0,-336,202),Y),'ivory',g)
    needle=rod(1.6,(0,-337.3,202),(-8,-337.3,210)).fuse(cyl(3,1.8,(0,-337.4,202),Y))
    add('表针与轴心',1514,62,needle,'black',g)
    bar=cyl(23,39.5,(43.25,-254,189),X).fuse(rod(7,(63,-254,189),(63,-273,154)))
    add('萃取拨杆',1514,62,bar,'steel',g)
    add('拨杆握把',1514,62,rod(15,(63,-273,154),(63,-288,126)).cut(bar),'black',g)
    boiler=(0,0,137)
    copper=cyl(69,133,(-9,-151,165))
    add('0.6 L 铜锅炉',1517,64,copper,'copper',boiler)
    for z in (95,235):add('锅炉端盖',1517,64,cyl(73,7,(-9,-151,z)),'brass',boiler)
    for p in pipes:
        # Short nipple follows the curved boiler wall, rather than meeting only its tangent point.
        add('锅炉接座',1517,64,pin(18,pt(p,Y,21),Y,10).cut(copper),'brass',boiler)
        line=pin(11,p,Y,21)
        for t in (3.5,15):line=line.fuse(hexagon(16,6,pt(p,Y,t),Y))
        add('E61 铜连管与活接',1515,64,line,'copper',boiler)
    handle=(0,-190,-27)
    basket=cyl(73,21,(0,-293,130))
    add('双份粉碗',1901,98,basket,'gray',handle)
    add('手柄金属颈',1901,98,pin(17,(0,-354.5,130),Y,32).cut(basket),'steel',handle)
    add('手柄',1901,98,cyl(26,100,(0,-404.5,130),Y),'black',handle)
