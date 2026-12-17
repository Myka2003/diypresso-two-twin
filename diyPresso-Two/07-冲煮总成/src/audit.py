"""Non-destructive registration study, no fabrication output. All coordinates are millimetres."""
from pathlib import Path
import csv,json,math,html,os
import numpy as np,manifold3d as mf
import FreeCAD as App, Part
root=Path(__file__).resolve().parents[1];os.chdir(root)
out=Path('out');src=Path('refs/官网配件参数.json')
products=json.loads(html.unescape(src.read_text().replace('&quot;', '″')))
assert '165mm x 70mm' in str(products) and 'Thickness 2mm' in str(products)
lib=json.loads(Path('../05-Blender试配/out/library.json').read_text())['E61']['parts']
v6=Path('../06-双泵联装/out');scene=json.loads((v6/'review.json').read_text())['items']
doc=App.openDocument(str((v6/'Two.FCStd').resolve()))
def part(i):return doc.getObject(f'Piece{i:03}').Shape

def ids(text):return [i for i,x in enumerate(scene,1) if x['title']==text]
def one(text):
    a=ids(text);assert len(a)==1,text;return a[0]
def points(d):return np.asarray(d['v']).reshape(-1,3)
def solid(d,delta):
    m=mf.Mesh(np.ascontiguousarray(points(d)+delta,np.float32),np.ascontiguousarray(d['f'],np.uint32).reshape(-1,3));m.merge();s=mf.Manifold(m)
    assert s.status()==mf.Error.NoError and not s.is_empty();return s

def envelope(s):
    return [s.BoundBox.XMin,s.BoundBox.YMin,s.BoundBox.ZMin,s.BoundBox.XMax,s.BoundBox.YMax,s.BoundBox.ZMax]

def projected_center(i):
    box=part(i).BoundBox;return np.array([box.Center.x,box.Center.z])
flange=next(d for d in lib if 'back flange' in d['name']);v=points(flange)
# Use the flange front rim vertices to fit each circle, retaining the old assumed holes, not moving them to match.
def circle(x,z,r):
    pts=v[:,[0,2]];d=np.linalg.norm(pts-[x,z],axis=1);a=pts[(abs(d-r)<.01)&(abs(v[:,1]-6.5)<.01)]
    assert len(a)>=48,(x,z,len(a));P=np.c_[2*a,np.ones(len(a))];u,w,j=np.linalg.lstsq(P,np.sum(a*a,axis=1),rcond=None)[0];return np.round([u,w],3)
old=np.array([projected_center(i) for i in ids('E61 双头螺栓')+ids('E61 铜连管与活接')]);assert old.shape==(4,2)
local=np.array([circle(*a) for a in [(-26,101,4),(26,101,4),(0,82,6.5),(0,120,6.5)]])
gasket=part(one('E61 密封垫')).BoundBox;seat=gasket.YMin-v[:,1].max()
dx,dz=old[:2].mean(axis=0)-local[:2].mean(axis=0);new=local+[dx,dz];delta=np.array([dx,seat,dz]);err=new-old
assert np.linalg.norm(err[:2])<.01 and np.max(np.abs(err[2:,0]-9))<.01
summary={'translation':delta.tolist(),'v6':old.tolist(),'v5':new.tolist(),'errors':err.tolist()}
with (out/'接口偏差.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['点位','06 X','06 Z','05 配准 X','05 配准 Z','ΔX','ΔZ','轴线偏差 mm','可信度'])
    for name,a,b,e in zip(['左 M8','右 M8','下铜管','上铜管'],old,new,err):w.writerow([name,*a,*b,*e,round(float(np.linalg.norm(e)),3),'两个模型比较；非原厂实测'])
# Solid basket in 06 overestimates the clash. Test a hollow ring model separately, not as a proposed fix.
group=mf.Manifold.batch_boolean([solid(o,delta) for o in lib],mf.OpType.Add)
bowl_id=one('双份粉碗');base=scene[bowl_id-1];bowl=solid(base,[0,0,0]);hits=[]
for i,d in enumerate(scene,1):
    if d['code']=='1514':continue
    vv=points(d);bounds=group.bounding_box()
    if np.any(np.minimum(vv.max(0),bounds[3:])-np.maximum(vv.min(0),bounds[:3])<=0):continue
    s=solid(d,[0,0,0]);common=s^group
    assert common.status()==mf.Error.NoError
    if common.volume()>.0001:hits.append([i,d['title'],round(common.volume(),4)])
summary['registration_hits']=hits
screen=points(next(d for d in lib if d['name'].endswith('• screen')))+delta
seal=points(next(d for d in lib if d['name'].endswith('• seal')))+delta
centre=(screen.max(0)+screen.min(0))/2;bb=part(bowl_id).BoundBox
shift=np.array([centre[0]-bb.Center.x,centre[1]-bb.Center.y,seal[:,2].min()-bb.ZMax]);summary['basket_shift']=shift.round(3).tolist()
hollow=solid(base,shift)-mf.Manifold.cylinder(8,29.5,29.5,128).translate([centre[0],centre[1],seal[:,2].min()-6])
summary['cup_control']=[[d['name'],round((hollow^solid(d,delta)).volume(),3)] for d in lib if (hollow^solid(d,delta)).volume()>.01]
assert any('粉碗' in x[1] for x in hits) and any('valve body' in x[0] for x in summary['cup_control'])
# Geometric challenge only: the public spare is explicitly a One item, NOT evidence of Two's dimensions.
shell=part(one('0.6 L 铜锅炉'));caps=[part(i) for i in ids('锅炉端盖')];c=shell.BoundBox.Center
height=max(a.BoundBox.ZMax for a in caps)-min(a.BoundBox.ZMin for a in caps)
summary['boiler06']=[round(height,3),round(shell.BoundBox.XLength,3)]
summary['boiler_samples']=[]
for dz2 in [-9,0,9]:
    vol=Part.makeCylinder(35,165,App.Vector(c.x,c.y,c.z-82.5+dz2));cross=[]
    for i,d in enumerate(scene,1):
        if d['code']=='1517':continue
        s=part(i)
        if vol.BoundBox.intersect(s.BoundBox):
            v=vol.common(s).Volume
            if v>.0001:cross.append([i,d['title'],round(v,3)])
    summary['boiler_samples'].append([dz2,cross])
summary['boiler_center']=list(c);summary['gap06']=round(gasket.YLength,3)
assert len(summary['boiler_samples'][1][1])==2
App.closeDocument(doc.Name)
(out/'核对记录.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2));print(summary)
# Local input for the isolated MCP addon. No .blend driver or external scripts are loaded.
pack=dict(head=[dict(name=o['name'],v=(points(o)+delta).round(5).tolist(),f=o['f'],mat=o['mat']) for o in lib],fixed=[],review=summary)
for i,d in enumerate(scene,1):
    if d['code'] not in {'1401','1609','1308','1312','1316','1515','1516','1517','1901','1413','1607','1804'}:continue
    pack['fixed'].append(dict(name=f"{i:03} {d['title']}",code=d['code'],mat=d['mat'],v=points(d).tolist(),f=np.asarray(d['f']).reshape(-1,3).tolist()))
(out/'scene.json').write_text(json.dumps(pack,separators=(',',':'),ensure_ascii=False))
