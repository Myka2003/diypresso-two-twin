"""Face contact graph at nominal CAD pose. This is not a load/retention solver."""
from collections import deque
from itertools import combinations
import csv
import math
import FreeCAD as App
import Part

GAP=1e-5       # mm, for candidate pruning only
AREA=0.01      # mm², never count points and edges as supports
ENDS=(36,40,54,70,88,98)


def gap(a,b):
    return math.hypot(*(max(a[i]-b[i+3],b[i]-a[i+3],0) for i in range(3)))


def bounds(body):
    b=body.shape.BoundBox
    return (b.XMin,b.YMin,b.ZMin,b.XMax,b.YMax,b.ZMax)


def analyse(items):
    bb=[bounds(b) for b in items]
    skins={}
    graph=[{} for _ in items]; marginal=[]
    for i,j in combinations(range(len(items)),2):
        if gap(bb[i],bb[j])>GAP: continue
        a,b=items[i].shape,items[j].shape
        if a.distToShape(b)[0]>GAP: continue
        for k in (i,j):
            if k not in skins: skins[k]=Part.makeCompound(items[k].shape.Faces)
        shared=skins[i].common(skins[j]).Area
        if not math.isfinite(shared):raise ValueError('接触求交失败')
        if shared>=AREA:graph[i][j]=graph[j][i]=shared
        else:marginal.append((i,j))
    return graph,marginal


def paths(graph,allowed,start):
    prev={start:None}; q=deque([start])
    while q:
        i=q.popleft()
        for j in graph[i]:
            if j in allowed and j not in prev:prev[j]=i;q.append(j)
    return prev


def disconnected(items,graph,end=98):
    left={i for i,b in enumerate(items) if b.page<=end}
    root=next(i for i in left if items[i].code==1201)
    left-=paths(graph,left,root).keys()
    while left:
        group=set(paths(graph,left,min(left)))
        yield group
        left-=group


def nearest(items,group):
    bb=[bounds(b) for b in items];best=(math.inf,None,None)
    for lower,i,j in sorted((gap(bb[i],bb[j]),i,j) for i in group for j in range(len(bb)) if j not in group):
        if lower>=best[0]:break
        best=min(best,(items[i].shape.distToShape(items[j].shape)[0],i,j))
    return best


def validate(items,out,pump_face='轴端'):
    graph,edges=analyse(items)
    pairs=[(i,j,a) for i,n in enumerate(graph) for j,a in n.items() if j>i]
    def key(i):return f'{i+1:03} {items[i].name}'
    # Do not allow a hose/clip or a decorative cover to provide the path for a pump, tank, etc.
    blocked={1512,1516,1606,1309,1801,1802,1803,1804,1805,1806,1404,1405,1406,1407,1408,1409,1410}
    primary={1507,1508,1509,1517,1514,1601,1709,1703,1705,1710,1711,1714,1715,1901}
    # Check specified support *faces* rather than accepting an arbitrary near neighbour.
    expected=[('底板','底梁',2),('前柱角码','前立柱',2),('PCB · MKR','PCB 隔套',4),('PCB 隔套','电控隔板',4),
              ('EX5 · 减振','底板',2),(f'EX5 · {pump_face}','EX5 · 减振',2),('HF · 减振','底板',2),(f'HF · {pump_face}','HF · 减振',2),
              ('热块夹板 ·','左前立柱',1),('蒸汽热块','热块夹板 ·',1),('E61 法兰','E61 密封垫',1),('E61 密封垫','折弯前面板',1),
              ('E61 铜连管','锅炉接座',2),('锅炉接座','0.6 L',2),('E61 铜连管','E61 法兰',2),('折弯前面板','前立柱',2),
              ('手柄金属颈','双份粉碗',1),('1.5 L 水箱','秤台',1),('水箱称重传感器','称重垫块',2),('接水盘 ·','底梁',2),('接水格栅','接水盘 ·',1)]
    for left,right,count in expected:
        got=sum(1 for i,j,a in pairs for p,q in ((i,j),(j,i)) if left in items[p].name and right in items[q].name)
        if got<count:raise ValueError(f'缺安装面 {left} ↔ {right}：{got}/{count}')
    for code in range(1801,1807):
        i=next(i for i,b in enumerate(items) if b.code==code)
        if not any(items[j].code in (1507,1508,1319,1602) for j in graph[i]):raise ValueError('软管端点脱离 '+key(i))
    stages=[]
    for n,end in enumerate(ENDS):
        floating=list(disconnected(items,graph,end))
        if floating:raise ValueError(f'p{end} 存在游离组：'+str([[key(i) for i in g] for g in floating]))
        active={i for i,b in enumerate(items) if b.page<=end}
        allowed={i for i in active if items[i].code not in blocked}
        roots=[i for i in allowed if items[i].code==1210]
        reach=paths(graph,allowed,roots[0])
        missing=[key(i) for i in allowed if items[i].code in primary and i not in reach]
        if missing or len(roots)!=4 or not set(roots)<=set(reach): raise ValueError(('主件连接依赖软管/盖板',missing))
        stages.append(dict(n=n+1,end=end,count=len(active),faces=sum(i in active and j in active for i,j,a in pairs)))
    with (out/'contacts.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['实体 A','实体 B','清单 A','清单 B','名义共面/共曲面面积 mm²','手册页 A','手册页 B'])
        for i,j,a in pairs:w.writerow([key(i),key(j),items[i].code,items[j].code,round(a,4),items[i].page,items[j].page])
    return dict(links=[[i,j,round(a,3)] for i,j,a in pairs],stages=stages,expected=len(expected),marginal=len(edges))


def show(items):
    graph,edges=analyse(items)
    for group in disconnected(items,graph):
        gap_mm,i,j=nearest(items,group)
        print(' / '.join(items[k].name for k in sorted(group)),':',items[i].name,'↔',items[j].name,round(gap_mm,5),'mm')
    print('弱接触',[(items[i].name,items[j].name) for i,j in edges])
