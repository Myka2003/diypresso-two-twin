"""Frame-mounted assemblies. Dimensions not specified in pp.24–54 are illustrative."""
import FreeCAD as App
import Part
from plumbing import PORTS
from geometry import V,X,Y,Z,NX,NY,NZ,pt,pin,ring,cyl,box,prism,holes,tnut,screw,eye_bracket


TOP_MOUNT_X=(-22,22)
TOP_MOUNT_Y=-22


def mounted(add,scale_y):
    # p.43/44: both pump axes horizontal. The brackets carry the two end stubs,
    # not the underside of the coils. Derive bottom plate drillings from the feet.
    bolt_centres=[]
    for main in [True,False]:
        if main:
            page,code,bracket,axis,offset=43,1507,1507,Y,(-105,-12,0)
            c=(-69,-144,55);length,diam,neck,hole=50,45,30,14
        else:
            page,code,bracket,axis,offset=44,1508,1509,X,(-85,0,50)
            c=(-52,-72,46);length,diam,neck,hole=34,31,21,10
        name='EX5' if main else 'HF'
        def put(title,ref,shape,mat='black'):add(name+' · '+title,ref,page,shape,mat,offset)
        put('泵身',code,cyl(diam,length,c,axis),'red' if main else 'gray')
        for side in (-1,1):
            p=pt(c,axis,side*neck)
            put('轴端',code,cyl(hole,14,pt(c,axis,side*(length/2+7)),axis),'brass' if side>0 else 'ivory')
            support,bc=eye_bracket(axis,p,26 if main else 22,hole,c[2]-22,20,side)
            put('减振支座',bracket,support)
            bolt_centres.append((bc[0],bc[1],19))
            put('M4×12',1216,screw(4,12,pt(bc,Z,-2),Z),'gray')
            put('垫圈',1310,ring(9,4.2,1,pt(bc,Z,4)),'steel')
            put('锁母',1314,ring(7,4,5,pt(bc,Z,5),Z,True),'gray')
    # pp.45–46 cantilever weighing bar: fixed end at base, live end at tray.
    wt=(76,0,0)
    fixed=[(48,scale_y+d,20) for d in (-6,6)]; moving=[(89,scale_y+d,43) for d in (-6,6)]
    def scale(name,code,s,mat='frost'):add(name,code,46,s,mat,wt)
    scale('称重垫块 · 固定端',1708,holes(box((15,23,3),(48,scale_y,23.5)),fixed,5.4,6))
    scale('称重垫块 · 活动端',1708,holes(box((15,23,3),(89,scale_y,38.5)),moving,4.4,7,NZ))
    beam=holes(box((58,21,12),(68.5,scale_y,31)),fixed,5,13)
    beam=holes(beam,moving,4,13,NZ).cut(cyl(7,24,(69,scale_y,31),Y))
    scale('水箱称重传感器',1709,beam,'alu')
    seat=holes(box((81,92,3),(69,scale_y,41.5)),moving,4.4,5,NZ)
    scale('秤台定位环',1706,box((81,92,5),(69,scale_y,45.5)).cut(box((76,87,7),(69,scale_y,45.5))))
    for a,b in zip(fixed,moving):
        scale('称台固定螺钉',1217,screw(5,12,a,Z),'gray')
        # p45 flush head, illustrative 90° seat and 0.15 mm recess. No tank contact.
        seat=seat.cut(Part.makeCone(4.15,2,2.15,V(*b),V(*NZ)))
        h=Part.makeCone(4,2,2,V(*pt(b,NZ,.15)),V(*NZ))
        scale('称台沉头螺钉',1303,h.fuse(pin(4,pt(b,NZ,2.15),NZ,10)),'gray')
    scale('秤台',1707,seat)
    # p.29 bottom plate rests ON the long members, with cutouts for the front posts.
    plate=box((264,177,2),(0,-98.5,21)).fuse(box((225,20,2),(0,-197,21))).removeSplitter()
    plate=holes(holes(plate,bolt_centres,4.4,5),fixed,5.4,4)
    for x in (-123,123):
        for y in (-155,-100,-26):
            p=(x,y,22);plate=holes(plate,[p],4.4,3,NZ)
            add('底板 M4×6',1302,29,screw(4,6,p,NZ),'gray')
            add('底板槽母',1211,29,tnut(p,NZ,Y),'gray')
        # Small angle connectors p.33. Slots centered on both extrusion faces.
        a=box((18,20,3),(x,-177,23.5)).fuse(box((18,3,20),(x,-185.5,32))).removeSplitter()
        # Foot sits on bottom plate (2 mm); notch the plate so bracket bears on the extrusion.
        plate=plate.cut(box((19,21,4),(x,-177,21)))
        a.translate(App.Vector(0,0,-2))
        for p,ax,rail in [((x,-173,23),NZ,Y),((x,-184,33),NY,Z)]:
            a=holes(a,[p],4.4,4,ax)
            add('角码 M4×8',1215,33,screw(4,8,p,ax),'gray')
            add('角码小槽母',1212,33,tnut(p,ax,rail,3),'gray')
        add('前柱角码',1209,33,a,'alu')
    add('底板',1402,29,plate,'steel',(0,0,-38))
    electronics(add)
    heater(add)


def electronics(add):
    off=(0,70,0)
    def put(name,code,p,shape,mat='gray'):add(name,code,p,shape,mat,off)
    panel=box((220,3,304),(0,-44,174))
    points=[]
    for s in (-1,1):
        for z in (52,268,311):
            if z==311:
                x=TOP_MOUNT_X[int(s>0)]; pad=box((19,42.5,22),(x,-21.25,316));code=1324;page=27
                # p27: an open-sided M4 captive nut pocket below the top spacer.
                boss=box((17,18,12),(x,TOP_MOUNT_Y,333))
                slot=box((24,7.4,5.3),(x+s*6,TOP_MOUNT_Y,333.85))
                pad=pad.fuse(boss).cut(slot).cut(pin(4.4,(x,TOP_MOUNT_Y,340),NZ,13))
                put('顶板预埋锁母',1314,27,ring(7,4,5,(x,TOP_MOUNT_Y,331.5),Z,True),'brass')
            else:
                x=101*s;pad=box((35,32.5,18),(s*110,-26.25,z));code=1323 if z==52 else 1324;page=26
            p=(x,-45.5,z);points.append(p)
            put('电控板定位块',code,page,holes(pad,[p],3,13,Y),'black')
            put('隔板螺钉',1220,30,screw(3,12,p,Y))
    # Mount the PCB on four actual 4 mm spacers; two rows of relay ears below it.
    pcb=box((90,1.6,74),(32,-37.7,202))
    for x in (-8,72):
        for z in (170,234):
            p=(x,-45.5,z);points.append(p)
            pcb=holes(pcb,[p],3.4,11,Y)
            put('PCB 隔套 4 mm',1327,38,ring(7,3.4,4,pt(p,Y,3),Y),'black')
            put('PCB 紧固螺钉',1220,38,screw(3,12,p,Y))
            put('PCB 锁母',1313,38,ring(5.5,3,3.3,pt(p,Y,8.6),Y,True),'steel')
    put('PCB · MKR WiFi 1010 总成',1714,38,pcb,'pcb')
    put('MKR 控制器模块',1714,38,box((60,8,25),(38,-32.9,194)),'chip')
    for x in (5,22,39,56):put('板载接口',1714,38,box((14,8,7),(x,-32.9,226)),'ivory')
    for i,x in enumerate((-67.5,-22.5,22.5,67.5)):
        body=box((42,4,58),(x,-40.5,109)).fuse(box((42,19,40),(x,-29,109))).removeSplitter()
        for z in (84.5,133.5):
            p=(x,-45.5,z);points.append(p);body=holes(body,[p],3.4,9,Y)
            put('SSR 螺钉',1220,39,screw(3,12,p,Y))
            put('SSR 锁母',1313,39,ring(5.5,3,3.5,pt(p,Y,7),Y,True),'steel')
        put(f'SSR · {i+1}',1710,39,body)
        put('SSR 标签面',1710,39,box((38,1,25),(x,-19,109)),'ivory')
    supply=box((51,28,63),(-60,-28.5,204))
    for p in [(-77,-45.5,182),(-43,-45.5,226)]:
        points.append(p);supply=holes(supply,[p],3,7,Y)
        put('电源紧固螺钉',1219,40,screw(3,6,p,Y))
    put('5 V 电源 · RS-15-5',1711,40,supply,'steel')
    panel=holes(panel,points,3.4,5,Y)
    # Grommet group locations estimated from p.30, 49–50. Not drill coordinates.
    for x,z in PORTS:
        p=(x,-45.5,z);panel=holes(panel,[p],16,4,Y)
        put('隔板护圈',1501,30,ring(16,10,3,p,Y),'black')
    add('电控隔板',1403,30,panel,'frost',(0,38,0))


def heater(add):
    # p48: 145 above upper face of bottom sheet to lower edge of front mounting plate.
    off=(-122,0,35)
    def put(name,c,shape,mat='steel',p=48):add(name,c,p,shape,mat,off)
    a=(-113,-118,209.5);b=pt(a,X,51)
    front=pin(85,a,X,2).fuse(box((2,81,42),(-112,-162,209.5))).removeSplitter()
    rear=pin(85,b,X,2)
    for z in (195,224):
        p=(-111,-197,z);front=holes(front,[p],4.4,3,NX)
        put('热块支耳螺钉',1215,screw(4,8,p,NX),'gray')
        put('热块支耳槽母',1211,tnut(p,NX,Z),'gray')
    for dy,dz in [(0,-38.5),(33.35,19.25),(-33.35,19.25)]:
        p=(-113,-118+dy,209.5+dz);front=holes(front,[p],3.4,3,X);rear=holes(rear,[pt(p,X,50)],3.4,4,X)
        put('热块夹板隔套',1318,ring(6,3,49,pt(p,X,2),X),'brass')
        for seat,ax in [(p,X),(pt(p,X,53),NX)]:put('隔套螺钉',1219,screw(3,6,seat,ax),'gray')
    put('热块夹板 · 立柱支耳',1417,front);put('热块后夹板',1418,rear)
    put('蒸汽热块',1601,pin(70,pt(a,X,2),X,49),'alu')
    put('180° 温控器',1604,pin(20,pt(a,X,53),X,10),'black',47)
