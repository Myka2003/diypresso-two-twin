"""Local dry fit against 03, no writes to the assembly. ../../lab python compare.py"""
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import math, os, subprocess
import FreeCAD as App
import Part

os.chdir(Path(__file__).resolve().parent)
subprocess.run(['sha256sum','-c','SHA256SUMS'],check=True)
V=App.Vector
v3=App.openDocument(str(Path('../out/Two.FCStd').resolve()))
objects=[o for o in v3.Objects if o.TypeId=='Part::Feature']
def lookup(text):
    selected=[o for o in objects if text in o.Label]
    if len(selected)!=1:raise RuntimeError(text)
    return selected[0].Shape.copy()

panel=lookup('电控隔板'); previous=lookup('5 V 电源');carrier=lookup('PCB · MKR'); old_board=lookup('MKR 控制器模块')
old=sorted((round(o.Shape.BoundBox.Center.x,3),round(o.Shape.BoundBox.Center.z,3)) for o in objects if '电源紧固螺钉' in o.Label)
assert old==[(-77,182),(-43,226)]
# Preserve the centre of the case (not of the terminal projection) and point terminals down.
ps=Part.read('refs/RS-15-3D.stp');assert ps.isValid() and len(ps.Solids)==20
case=ps.Solids[17].BoundBox
anchor=V(case.Center.x,case.Center.y,case.ZMin)
rot=App.Rotation(V(1,1,1),-120)
ps.Placement=App.Placement(V(previous.BoundBox.Center.x,panel.BoundBox.YMax,previous.BoundBox.Center.z)-rot.multVec(anchor),rot).multiply(ps.Placement)
new=sorted(set((round(s.Center.x,3),round(s.Center.z,3)) for f in ps.Faces if isinstance((s:=f.Surface),Part.Cylinder) and abs(s.Radius-1.325)<.0001 and abs(s.Axis.y)>.99999 and f.Orientation=='Reversed'))
assert len(new)==2 and abs(math.dist(*new)-39.1)<.001
# Same nominal clearance as 03; do not alter the manufacturer's tapped hole representation.
def plug(pair):return Part.makeCylinder(1.7,3,V(pair[0],-45.5,pair[1]),V(0,1,0))
for p in old:panel=panel.fuse(plug(p)).removeSplitter()
for p in new:panel=panel.cut(plug(p))
for p in old:assert panel.common(plug(p)).Volume>27
for p in new:assert panel.common(plug(p)).Volume<.001
assert panel.isValid() and len(panel.Solids)==1
# Interference by conservative, full product bounding volume; no judgment of electrical safety.
bb=ps.BoundBox; envelope=Part.makeBox(bb.XLength,bb.YLength,bb.ZLength,V(bb.XMin,bb.YMin,bb.ZMin))
near=[]
for o in objects:
    if any(x in o.Label for x in ('电源紧固螺钉','5 V 电源','电控隔板')):continue
    s=o.Shape;b=s.BoundBox
    lower=math.hypot(*(max(getattr(b,a+'Min')-getattr(bb,a+'Max'),getattr(bb,a+'Min')-getattr(b,a+'Max'),0) for a in 'XYZ'))
    if lower>10:continue
    near.append((s.distToShape(envelope)[0],o.Label))
assert near and min(near)[0]>0
print('Case holes:',old,'->',new,' Nearby',sorted(near))
# Arduino EAGLE layer 20, curvature-preserving wire outline and drill holes. XY → -X,+Z.
z=ZipFile('refs/ABX00023-cad-files.zip'); root=ET.fromstring(z.read('ABX00023-cad-files/MKRWiFi1010V2.0.brd'))
segments=[]
for w in root.findall('.//plain/wire[@layer="20"]'):
    p,q=[V(float(w.get('x'+n)),float(w.get('y'+n)),0) for n in ('1','2')]
    if not w.get('curve'):segments.append(Part.makeLine(p,q));continue
    mid=(p+q)*.5+(q-p).cross(V(0,0,1))*(math.tan(math.radians(float(w.get('curve')))/4)/2)
    segments.append(Part.Arc(p,mid,q).toShape())
outline=Part.Wire(Part.sortEdges(segments)[0]);assert outline.isClosed()
board=Part.Face(outline).extrude(V(0,0,1.6))
drills=[tuple(float(h.get(k)) for k in ('x','y','drill')) for h in root.findall('.//plain/hole')]
assert len(drills)==4
pads=root.findall('.//package[@name="1X14_SMD_TH"]/pad');assert len(pads)==14
for name in ('J3','J5'):
    part=root.find(f'.//element[@name="{name}"]');sign=-1 if part.get('rot')=='R180' else 1
    for p in pads:drills.append((float(part.get('x'))+sign*float(p.get('x')),float(part.get('y'))+sign*float(p.get('y')),float(p.get('drill'))))
for x,y,d in drills:board=board.cut(Part.makeCylinder(d/2,3,V(x,y,-.5)))
assert board.isValid() and len(board.Solids)==1 and len(drills)==32
board.exportStep('MKR1010-board.step')
assert Part.read('MKR1010-board.step').isValid()
board.Placement=App.Placement(V(68.75,-30.5,181.5),App.Rotation(V(0,1,1),180))
assert abs(board.BoundBox.XLength-61.5)<.01 and abs(board.BoundBox.ZLength-25)<.01
# Header envelopes are schematic only; keep the module anchored to the 03 carrier, not the panel.
headers=[Part.makeBox(35.56,6.4,2.54,V(68.75-55.1548-1.27,-36.9,181.5+y-1.27)) for y in (2.34,22.66)]
for h in headers:
    for adjacent in (board,carrier):assert h.distToShape(adjacent)[0]<1e-6 and h.common(adjacent).Volume<1e-4
print('Board:',board.BoundBox)
fit=App.newDocument('VendorFit')
for label,shape in [('03 隔板候选 · 仅更新电源孔',panel),('RS-15 原厂 STEP · 未建螺钉',ps),('03 载板占位',carrier),('Arduino MKR WiFi 1010 · 裸板外形与主要孔',board),('双排座高度假设',Part.makeCompound(headers))]:
    obj=fit.addObject('Part::Feature','FitPart');obj.Label=label;obj.Shape=shape
fit.recompute();tmp=Path('_review.FCStd').resolve();fit.saveAs(str(tmp));App.closeDocument(fit.Name)
check=App.openDocument(str(tmp)); assert len(check.Objects)==5 and all(o.Shape.isValid() for o in check.Objects);App.closeDocument(check.Name);tmp.replace('电控试配.FCStd')
App.closeDocument(v3.Name)
# Projected coordinates in millimetres, viewed from the back of the machine.
def xy(p):return 250-(p[0]+60)*5,225-(p[1]-204)*5
def line(ps,col):
    x,y=xy(ps[0]);u,v=xy(ps[1]);return f'<path d="M{x} {y} L{u} {v}" stroke="{col}" stroke-width="2" stroke-dasharray="5 3"/>'+''.join(f'<circle cx="{a}" cy="{b}" r="8.5" fill="white" stroke="{col}" stroke-width="4"/>' for a,b in map(xy,ps))
Path('孔位对照.html').write_text(f'''<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>04 · 电控试配</title>
<style>body{{font:16px/1.7 system-ui;color:#203839;background:#f3f2ed;max-width:880px;margin:auto;padding:24px}}section{{display:flex;align-items:center;background:white;border-radius:14px;padding:16px;gap:20px;flex-wrap:wrap}}svg{{max-width:400px;width:100%}}article{{flex:1;min-width:245px}}a{{color:#116e63}}small{{color:#566666}}h1,h2{{margin:6px 0}}</style>
<small>DIYPRESSO TWO　/　04　/　电控板独立试配</small><h1>电源孔距需要修正</h1>
<section><svg viewBox="0 0 500 485"><rect x="122.5" y="68.75" width="255" height="312.5" fill="#edf1ef" stroke="#50605e"/><rect x="132" y="381.25" width="198" height="60" fill="#d7dfdc"/><text x="185" y="418" font-size="16">端子方向示意</text>{line(old,'#be592d')}{line(new,'#057769')}<text x="250" y="40" text-anchor="middle" font-size="18">背视 · 按机壳中心对齐</text></svg>
<article><h2 style="color:#be592d">第三版　{math.dist(*old):.2f} mm</h2>旧模型两孔对角布置。<h2 style="color:#057769">原厂底面　{math.dist(*new):.2f} mm</h2>两个 M3 孔共线。按图示朝向放置，不能沿用旧孔。<p>原厂 STEP 含端子的外包络约 {bb.ZLength:.2f} × {bb.XLength:.2f} × {bb.YLength:.2f} mm。按第三版布局，外包络与其他已建模零件的最近距离约 {min(near)[0]:.2f} mm（隔板、旧电源及其两颗螺钉除外）。</p><a href="电控试配.FCStd" download>FreeCAD 独立试配</a>　<a href="refs/RS-15-SPEC.pdf#page=2">明纬图纸 p2</a></article></section>
<h2>主控板和载板分开核对</h2><p>Arduino MKR WiFi 1010 裸板外形 61.5 × 25 mm。按官方 EAGLE 的板边、4 个安装孔和 28 个排针孔建模，未包含板载器件。不能把裸板孔位用在咖啡机电控隔板上。</p>
<a href="MKR1010-board.step" download>裸板 STEP</a>　<a href="refs/ABX00023-datasheet.pdf#page=11">Arduino 规格书</a>　<a href="../预览.html">返回第三版</a><p><small>试配假设：端子朝下、保持第三版机壳中心，板厚 1.6 mm、排座高 6.4 mm、隔板孔径均未实测。仅几何核对；不代表原厂咖啡机孔位或电气安全结论，不可直接钻孔。Arduino 衍生板按 CC BY-SA 4.0 标注；原始资料与局限见说明。</small></p></html>''')
