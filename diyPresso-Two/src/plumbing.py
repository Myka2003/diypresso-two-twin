"""p49–53, p63–69 and p92. Simplified outside envelopes on rounded routes, NOT plumbing instructions."""
import Part
from geometry import X,Y,Z,NX,NY,NZ,V,pin,cyl,box,rod,ring,holes

PORTS=[(-97,78),(-97,99),(-97,120),(-79,293),(42,310),(60,310),(80,310),(98,310)]
TANK=[(x,-78,285) for x,_ in PORTS[4:]]


def hose(d,points,bend=8):
    v=[V(*p) for p in points];edges=[];last=v[0]
    for a,b,c in zip(v,v[1:],v[2:]):
        i,j=b-a,c-b
        if abs(i.dot(j))>1e-6:raise ValueError('route requires right angles')
        r=min(bend,.48*i.Length,.48*j.Length)
        if r<=d/2:raise ValueError((r,d,b))
        u=i/i.Length;w=j/j.Length;start=b-u*r;end=b+w*r
        mid=start+w*r+(u-w)*(r/(2**.5))
        edges.extend((Part.makeLine(last,start),Part.Arc(start,mid,end).toShape()));last=end
    edges.append(Part.makeLine(last,v[-1]))
    profile=Part.Wire([Part.makeCircle(d/2,v[0],v[1]-v[0])])
    return Part.Wire(edges).makePipeShell([profile],True,False)


def water(add):
    fixed=(0,0,0)
    # Inlet stub and pump/valve envelope on the EX5 outlet.
    opv=box((20,16,26),(-69,-96,84)).fuse(pin(12,(-69,-105,55),Y,15)).fuse(pin(10,(-69,-96,55),Z,16))
    add('EX5 · OPV 外廓',1507,43,opv,'brass',(-105,-12,0))
    flex=hose(10,[(-69,-96,97),(-69,-96,119),(-9,-96,119),(-9,-96,235)],15)
    add('泵至锅炉 · 柔性管',1512,68,flex,'gray',fixed)
    add('供水接头',1309,63,pin(16,(-9,-96,235),Z,16),'brass',fixed)
    u=hose(10,[(-9,-96,251),(-9,-96,267),(-9,-151,267),(-9,-151,238.5)])
    add('锅炉 U 形铜管',1516,63,u,'copper',fixed)
    body=cyl(70,49,(-86.5,-118,209.5),X)
    for y in (-140,-96):
        # Match cylinder saddle at the two port positions.
        fit=pin(13,(-80,y,220),Z,38).cut(body)
        add('热块管接头',1602,47,fit,'brass',(-122,0,35))
    add('摇杆三通总成',1319,57,box((16,18,20),(-80,-186,221)),'brass',(-82,-125,5))
    add('红标 · 热块至蒸汽阀',1805,49,hose(7,[(-80,-140,258),(-80,-140,274),(-80,-164,274),(-80,-164,221),(-80,-177,221)]),'red',fixed)
    add('蓝标 · 微泵至热块',1804,49,hose(7,[(-21,-72,46),(-9,-72,46),(-9,-166,46),(-9,-166,85),(-51,-166,85),(-51,-166,272),(-51,-96,272),(-80,-96,272),(-80,-96,258)]),'blue',fixed)
    for y in (-140,-96):
        for z in (258,261):add('热块管夹',1606,49,ring(10,7,2,(-80,y,z)),'steel',fixed)
    add('蒸汽阀管夹',1606,69,ring(10,7,2,(-80,-175,221),NY),'steel',fixed)
    # The three lower lines cross the rear service bay on separate depth planes.
    for label,code,page,mat,start,y,x in [
        ('棕标 · 主泵吸水',1801,49,'umber',[(-69,-183,55),(-69,-197,55),(-97,-197,55),(-97,-197,120)],-36.5,42),
        ('黄标 · 蒸汽回水',1806,69,'gold',[(-80,-186,211),(-80,-186,140),(-87.8,-186,140),(-87.8,-76,140),(-87.8,-76,99),(-97,-76,99)],-28,60),
        ('绿标 · 微泵吸水',1803,49,'green',[(-83,-72,46),(-97,-72,46),(-97,-72,78)],-19.5,80),
        ('灰标 · OPV 回水',1802,49,'gray',[(-79,-96,84),(-108,-96,84),(-108,-57,84),(-108,-57,293),(-79,-57,293)],-11,98)]:
        back=[(-97,y,start[-1][2]),(-97,y,244),(-73,y,244),(-73,y,293)] if code!=1802 else [(-79,y,293)]
        points=start+back+[(x,y,293),(x,y,310),(x,-78,310),(x,-78,290)]
        add(label,code,page,hose(7,points,6),mat,fixed)
