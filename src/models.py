"""Examples: a reference frame and an independent, adjustable linear slide."""
import math
from parts import Item, box, profile20, prism, cylinder, shaft


def frame():
    # Adapted from diyPresso B.V., diyPresso Two manual v1.1.2 p.12,24-36.
    # Pieter Raat, Bernard Hulshof & Joop van Heekeren. CC BY-SA 4.0.
    base, rear, front, cross, top, diag = 360, 307, 251, 226, 121, 50
    span = cross/2+10
    ztop = rear+30
    rise = ztop-(20+front)
    # Symmetric allowance at the two 45° connectors. Not specified on drawing!
    y0 = -10-top
    yfront = y0-rise
    mid = (diag/2)/math.sqrt(2)
    ya, za = y0-rise/2+mid, ztop-rise/2+mid
    yb, zb = ya-2*mid, za-2*mid
    r = 10/math.sqrt(2)
    items = []
    for s, name in [(-1,'左'),(1,'右')]:
        x = s*span
        seq = 1 if s == -1 else 3
        def add(label, shape, role, step):
            items.append(Item(name+label, shape, role, step))
        add('下角连接块', box((20,20,20),(x,0,10)), 'joint',seq)
        add('后立柱', profile20((x,0,20),(x,0,20+rear)), 'alu',seq)
        add('底梁', profile20((x,-10,10),(x,-10-base,10)), 'alu',seq)
        add('上角连接块', box((20,20,20),(x,0,ztop)), 'joint',12)
        add('顶梁', profile20((x,-10,ztop),(x,y0,ztop)), 'alu',21)
        add('前立柱', profile20((x,yfront,20),(x,yfront,20+front)), 'alu',24)
        add('斜梁', profile20((x,ya,za),(x,yb,zb)), 'alu',28)
        for label, section, step in [
          ('上转接块', [(y0,ztop+10),(ya-r,za+r),(ya+r,za-r),(y0,ztop-10)],21),
          ('下转接块', [(yb-r,zb+r),(yfront-10,front+20),(yfront+10,front+20),(yb+r,zb-r)],25)]:
            add(label,prism([(x-10,y,z) for y,z in section],(20,0,0)),'print',step)
    for z, label, step in [(10,'后下横梁',1),(ztop,'后上横梁',12)]:
        items.append(Item(label,profile20((-cross/2,0,z),(cross/2,0,z)),'alu',step))
    counts = [(base,'底梁，单端攻丝','24–25'),(rear,'后立柱','24–25'),(front,'前立柱，单端攻丝朝上','33'),
              (cross,'后横梁','24、27'),(top,'顶梁','31'),(diag,'斜梁','35')]
    bom = [('采购','2020 型材',f'20×20×{L} mm',2,use,f'PDF p.12、{p}') for L,use,p in counts]
    bom += [('采购','三通连接块','20 mm',4,'仅示意外形','PDF p.12、24–27'),
            ('打印','45° 转接块','占位，非打印图',4,'缺连接面详图','PDF p.12、31–35')]
    return items,bom,dict(net=sum(2*n for n,_,_ in counts),front=abs(yfront),width=cross+40,depth=base+20,height=rear+40)


def slide(rod_length=200, travel=120, pitch=64, hole_allowance=0.20):
    # Two independent cross members. No real support frame, thrust retention or drive yet.
    if not (0 <= hole_allowance <= 0.6 and 56 <= pitch <= 72 and 0 < travel < rod_length-76):
        raise ValueError('检查孔径余量 0–0.6、轴距 56–72 和行程：必须小于轴长减 76 mm')
    end_x = rod_length/2-10
    half = travel/2
    limit = end_x-10-18
    z = 36
    items=[]
    carrier=box((36,96,24),(0,0,z))
    for x in (-10,10):
        for y in (-14,14):
            carrier=carrier.cut(cylinder(4.6,26,(x,y,z)))
    for s, side in [(-1,'左'),(1,'右')]:
        x = s*end_x
        items.append(Item(side+'底座型材',profile20((x,-75,10),(x,75,10)),'alu'))
        holder=box((20,120,28),(x,0,34))
        for y in (-pitch/2,pitch/2):
            holder=holder.cut(shaft(8+hole_allowance,22,(x,y,z)))
        for y in (-50,0,50):
            holder=holder.cut(cylinder(4.6,30,(x,y,34))).cut(cylinder(8.6,20,(x,y,40)))
        items.append(Item(side+'端座',holder,'print'))
    for s,name in [(-1,'前'),(1,'后')]:
        p=(0,s*pitch/2,z)
        items.append(Item(name+'光轴',shaft(8,rod_length,p),'steel'))
        bearing=shaft(15,24,p).cut(shaft(8,26,p))
        items.append(Item(name+' LM8UU',bearing,'joint',moving=True))
        carrier=carrier.cut(shaft(15+hole_allowance,38,p))
    items.append(Item('滑台',carrier,'move',moving=True))
    bom=[('采购','2020 型材','20×20×150 mm',2,'底座横梁；需另有共用基准面','示例假设'),
         ('采购','光轴',f'Ø8×{rod_length} mm',2,'需另做轴向限位','示例假设'),
         ('采购','直线轴承','LM8UU 8×15×24 mm',2,'示意为光筒，未设计防窜','NopSCADlib 标称'),
         ('试打','端座',f'20×120×28；通孔 Ø{8+hole_allowance:g}',2,'留 M4 孔；紧固件待选','holder.stl'),
         ('试打','移动滑台',f'36×96×24；通孔 Ø{15+hole_allowance:g}',1,'留 4 个安装孔','carrier.stl')]
    return items,bom,dict(length=rod_length, stroke=travel, half=half, limit=limit, gap=limit-half, pitch=pitch, clearance=hole_allowance)
