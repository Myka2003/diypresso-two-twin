"""Assembly review 03: swept envelopes, counterexamples, head access and nominal coaxial bores.

All positions in model coordinates (mm). No interpolation between sampled collision tests:
a moving box is bounded by the entire swept prism for each axis-parallel segment. Windows
use an extruded face. Fastener heads/shafts are bounded by cylinders along the screw axis.
"""
import csv
from math import pi
import FreeCAD as App
import Part
from interfaces import bounds

V=App.Vector
ZERO=(0,0,0)
PARK=(0,0,40)  # p26/30: temporary height for the two lower sliding blocks, not a hole change.
TOL=1e-4


def overlap(a,b):
    return all(min(a[i+3],b[i+3])-max(a[i],b[i])>1e-6 for i in range(3))


def envelope(item,a,b):
    if sum(x!=y for x,y in zip(a,b))!=1:raise ValueError('路径必须按坐标轴分段')
    box=bounds(item)
    low=[box[i]+min(a[i],b[i]) for i in range(3)]
    high=[box[i+3]+max(a[i],b[i]) for i in range(3)]
    if item.code==1304:
        if a[:2]!=b[:2] or a[2]<=b[2]:raise ValueError('顶板螺钉沿 Z 轴装入')
        # An enclosing cuboid of the head would falsely block the threaded bore.
        sections=[]
        for kind,r,normal,p,h in cylinders(item.shape):
            if kind=='Forward':
                if normal.z>-.999999:raise ValueError('顶板紧固轴不平行')
                sections.append(Part.makeCylinder(r,h+a[2]-b[2],p+V(*a),normal))
        if len(sections)!=2:raise ValueError('螺钉包络不完整')
        return sections[0].fuse(sections[1])
    if item.code in (1405,1406):
        # The polygonal chamfer and corner notch matter here. Sweep the actual pane section.
        side=1 if item.code==1405 else -1
        candidates=[f for f in item.shape.Faces if f.BoundBox.XLength<1e-6]
        face=max(candidates,key=lambda f:f.Area).copy()
        face.translate(V((low[0] if side==1 else high[0])-face.CenterOfMass.x,0,0))
        return face.extrude(V(side*(high[0]-low[0]),0,0))
    return Part.makeBox(*[e-s for s,e in zip(low,high)],V(*low))


def conflicts(volumes,items,indices,bb):
    hits=[]
    for vol in volumes:
        bx=vol.BoundBox
        bound=(bx.XMin,bx.YMin,bx.ZMin,bx.XMax,bx.YMax,bx.ZMax)
        if not vol.isValid() or not vol.Volume>0:raise RuntimeError('扫掠体异常')
        for j in indices:
            if overlap(bound,bb[j]):
                v=vol.common(items[j].shape).Volume
                if not 0<=v<=TOL:hits.append((j,round(v,4)))
    return hits


def routes(items,info,bb):
    travel=[]
    def select(fn):return [i for i,o in enumerate(items) if fn(o)]
    def one(name):return next(i for i,o in enumerate(items) if o.name==name)
    def run(key,title,pg,moves,fixed,waypoints,note):
        stationary=sorted(set(fixed)-set(moves))
        if not moves or not stationary:raise RuntimeError('缺少装配组 '+key)
        for a,b in zip(waypoints,waypoints[1:]):
            for i in moves:
                sweep=envelope(items[i],a,b)
                hits=conflicts([sweep],items,stationary,bb)
                if hits:raise RuntimeError((title,items[i].name,'扫掠包络疑似干涉',[(items[j].name,v) for j,v in hits]))
        record=dict(key=key,title=title,page=pg,move=moves,fixed=stationary,points=waypoints,note=note)
        travel.append(record);return record
    # p.97: include the grille as a stricter case and test against the entire finished body.
    tray=run('tray','接水盘抽出',97,select(lambda t:t.page in (96,97)),range(len(items)),[ZERO,(0,-170,0)],
             '含格栅、衬片、前板及螺钉。手柄和蒸汽棒留在整机上。假设始终有手托住，未算翻倒或摩擦。')
    last=max(bb[i][4] for i in tray['move'])-170
    rail=min(bb[i][1] for i in select(lambda t:t.code==1201))
    if last>=rail:raise ValueError('盘仍在导轨上')
    pan=one('接水盘 · 双轨承托');grate=one('接水格栅')
    side_gap=min(max(bb[j][0]-bb[i][3],bb[i][0]-bb[j][3]) for i in (pan,grate) for j in select(lambda t:t.code in (1409,1410)))
    tray['metric']=f'盘身及格栅单侧余量 {side_gap:g} mm · 抽出后越过梁端 {rail-last:g} mm'
    # p.92: tubes have not yet been fed through the tank lid. Their free ends are held aside.
    tank=run('tank','水箱侧装',92,select(lambda t:t.page==92),select(lambda t:t.page<=92 and t.code not in (1801,1802,1803,1806)),
             [(120,0,7),(0,0,7),ZERO], '右窗和右板尚未安装，4 根入箱软管先移开。先从右向左推入，再落入定位环；不代表能从封好的整机拔出。')
    lid=one('水箱盖');shield=one('屏幕隔热板');ring=one('秤台定位环');body=one('1.5 L 水箱')
    arc=envelope(items[lid],*tank['points'][:2]); clearance=arc.distToShape(items[shield].shape)[0]
    lip_gap=bb[body][2]+7-bb[ring][5]
    if lip_gap<1 or clearance<1:raise RuntimeError('水箱侧装余量小于本模型目标 1 mm')
    tank['metric']=f'越环余量 {lip_gap:.2f} mm · 水箱盖至隔热板 ≥ {clearance:.2f} mm'
    # Challenge the test with the old and the wrong paths. Exact solids, not just boxes.
    def witness(i,j,delta):
        s=items[i].shape.copy();s.translate(V(*delta));v=s.common(items[j].shape).Volume
        if v<=TOL:raise RuntimeError('反例未检出：'+items[j].name)
        return round(v,3)
    flat=witness(body,ring,(6,0,0))
    old=witness(lid,shield,(0,-info['scale_shift'],7))
    attached=witness(body,select(lambda t:t.code==1405)[0],(35,0,7))
    tank['negative']=f'直接平推撞定位环；不后移而抬高 7 mm 会碰隔热板；右窗装上后也不能侧推。'
    for left in (False,True):
        pg=90 if left else 93
        pane=run('left' if left else 'right',('左' if left else '右')+'侧窗入框',pg,
                 select(lambda t:t.code==(1406 if left else 1405)),select(lambda t:t.page<pg),
                 [(-45 if left else 45,0,0),ZERO],'先装透明窗，再压上金属侧板。验证整片沿 X 轴进入；未建模的卡扣、OPV 端部及走线不在检查范围。')
        pane['metric']='按通风槽、斜边和角码缺口的实际截面扫掠'
    rear=run('rear','后板合入',87,select(lambda t:t.page in (72,86) or t.code==1404),select(lambda t:t.page<87 or t.name=='后板槽母'),
             [(0,65,0),ZERO],'后窗、USB 座、后板、开关和电源座作为一组；后板螺钉尚未装入。仅核机械包络，未模拟线缆折叠。')
    rear['metric']='向前平移 65 mm · 后窗在框内侧'
    top=run('top','顶盖落位',94,select(lambda t:t.page==94),select(lambda t:t.page<94),[(0,0,65),ZERO],
            '顶盖、护圈、隔套与两颗螺钉一同移动；加水漏斗在此后安装。螺钉轴向通过性另检，未模拟拧紧动作。')
    top['metric']='沿 Z 轴下降 65 mm · 固定件分开核验'
    blocks=run('blocks','定位块归位',30,select(lambda t:t.code==1323),
               select(lambda t:t.page<=30 and t.name!='隔板螺钉'),[PARK,ZERO],
               'p26 预装滑块，p29 固定底板时暂时抬高；p30 沿后柱滑下，再装隔板螺钉。仅检查平移，不含槽舌保持力。')
    blocks['metric']=f'模型暂移 {PARK[2]} mm · 为两处底板螺钉让出工具通道'
    return travel,dict(flat=flat,old=old,attached=attached,shield=round(clearance,3),lip=lip_gap)


# Nominal shank diameters and under-head lengths, limited to the straight screws in this model.
SIZES={1213:(3,6),1214:(4,6),1215:(4,8),1216:(4,12),1217:(5,12),1219:(3,6),1220:(3,12),1301:(3,30),1302:(4,6),1304:(4,20),1307:(3,8)}

def cylinders(s):
    for face in s.Faces:
        f=face.Surface
        if not isinstance(f,Part.Cylinder):continue
        u,v,lo,hi=face.ParameterRange
        if v-u<2*pi-1e-5:continue
        yield face.Orientation,f.Radius,f.Axis,f.Center+f.Axis*lo,hi-lo


def screws(items,bb):
    result=[]
    bores={}
    # Park the two lower sliding blocks instead of pretending the tool can pass through them.
    from copy import copy
    earlier=list(items);early_bb=list(bb)
    for j,x in enumerate(items):
        if x.code==1323:
            earlier[j]=copy(x);earlier[j].shape=x.shape.copy();earlier[j].shape.translate(V(*PARK))
            early_bb[j]=bounds(earlier[j])
    for i,b in enumerate(items):
        if b.code not in SIZES:continue
        diameter,length=SIZES[b.code]
        bodies=sorted([(r,n,p,h) for kind,r,n,p,h in cylinders(b.shape) if kind=='Forward'],key=lambda t:t[0])
        if len(bodies)!=2:raise RuntimeError('螺钉轮廓不识别：'+b.name)
        (r,n,p,h),(R,_,head,H)=bodies
        if abs(2*r-diameter)>1e-5 or abs(length-h)>1e-5 or (head+n*H-p).Length>1e-5:raise RuntimeError('螺钉尺寸不符：'+b.name)
        # The shank never visits anything the final shank and the swept head don't cover.
        # Begin with tip clear of the seat by 1 mm. A second test adds a straight tool gauge.
        stroke=h+1
        sweep=Part.makeCylinder(R,H+stroke,p,-n)
        gauge=Part.makeCylinder(2.5,45+stroke,head,-n)
        others=[j for j,o in enumerate(items) if j!=i and o.page<=b.page]
        scene,boxes=(earlier,early_bb) if b.page<30 else (items,bb)
        oldhits=conflicts([gauge],items,others,bb) if b.page==29 else []
        hits=conflicts([sweep],scene,others,boxes)
        tools=conflicts([gauge],scene,others,boxes)
        holes=[]
        for j in others:
            if not overlap(bb[i],bb[j]):continue
            if j not in bores:bores[j]=[c for c in cylinders(items[j].shape) if c[0]=='Reversed']
            for _,radius,normal,start,height in bores[j]:
                if n.cross(normal).Length>1e-5:continue
                extra=(start-p).cross(n).Length
                if extra>.5:continue
                t,u=sorted(((start-p).dot(n),(start+normal*height-p).dot(n)))
                depth=min(u,h)-max(t,0)
                if depth>1e-5: holes.append((j,round(radius-r-extra,4),round(depth,4)))
        seats=[(j,d) for j,margin,d in holes if abs(margin)<1e-5]
        clear=[margin for _,margin,_ in holes if margin>0]
        if not seats or not clear or any(k[1]<0 for k in holes):raise RuntimeError(('未通过孔系检查',b.name,i,holes))
        result.append(dict(id=i,label=b.name,code=b.code,page=b.page,size=f'M{diameter}×{length}',
            axis=[round(k,8) for k in n],stroke=round(stroke,4),holes=holes,radial=min(clear),seat=max(d for _,d in seats),
            hits=[k for k,v in hits],tools=[k for k,v in tools],before=[k for k,v in oldhits]))
    return result


def inspect(items,info,out):
    bb=[bounds(i) for i in items]
    travel,bench=routes(items,info,bb);bolts=screws(items,bb)
    def name(i):return f'{i+1:03} {items[i].name}'
    if not bolts or any(b['hits'] for b in bolts):raise RuntimeError('螺钉头部送入受阻')
    if sum(bool(b['before']) for b in bolts)!=2:raise RuntimeError('底板量规反例已变化，请复核')
    with (out/'paths.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['检查','手册页','平移折点 XYZ mm（相对就位姿态）','移动件数','固定件数','结果','说明','前提'])
        for r in travel:w.writerow([r['title'],r['page'],str(r['points']),len(r['move']),len(r['fixed']),'名义扫掠未见重叠',r['metric'],r['note']])
    with (out/'fasteners.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['实体','清单号','页码','规格','装入方向','行程 mm','轴向头部包络障碍','Ø5×45 工具量规障碍','最小径向通孔余量 mm','等径孔最大搭接 mm','匹配孔：实体 / 径向余量 / 搭接 mm','p29 若未移开滑块的障碍'])
        for r in bolts:w.writerow([name(r['id']),r['code'],r['page'],r['size'],str(r['axis']),r['stroke'],
                '；'.join(map(name,r['hits'])) or '无','；'.join(map(name,r['tools'])) or '无',r['radial'],r['seat'],
                '；'.join(f'{name(j)} / {rad} / {d}' for j,rad,d in r['holes']),'；'.join(map(name,r['before']))])
    return dict(routes=travel,bolts=bolts,bench=bench)
