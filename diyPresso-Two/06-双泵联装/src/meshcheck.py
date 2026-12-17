"""Independent triangle check. Pairs vs both 05 meshes inserted concurrently, not two separate single swaps."""
import csv,json,math
from pathlib import Path
import numpy as np
import manifold3d as mf
from pair import PARAM,ROOT,PREV,OUT

lib=json.loads((PREV/'out/library.json').read_text())

def write(name,data):
    (OUT/name).write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False))

def shape(v,f):
    mesh=mf.Mesh(vert_properties=np.ascontiguousarray(v,dtype=np.float32).reshape((-1,3)),tri_verts=np.ascontiguousarray(f,dtype=np.uint32).reshape((-1,3)))
    mesh.merge();obj=mf.Manifold(mesh)
    if obj.status()!=mf.Error.NoError or obj.is_empty() or obj.volume()<=0:raise ValueError(obj.status())
    return obj

def pump(key,old):
    spec=PARAM[key];transform=np.array(spec['rot'])
    assert np.linalg.det(transform)==1
    meshes=[];objects=[]
    for part in lib[key]['parts']:
        v=(np.array(part['v'])-[0,0,spec['datum']])@transform.T+spec['old' if old else 'center']
        meshes.append(shape(v,part['f']));objects.append(dict(title=part['name'],mat=part['mat'],v=v.round(5).flatten().tolist(),f=np.array(part['f']).flatten().tolist()))
    return mf.Manifold.batch_boolean(meshes,mf.OpType.Add),objects

def bbsep(a,b):
    return math.hypot(*(max(a[i]-b[i+3],b[i]-a[i+3],0) for i in range(3)))

def investigate(old):
    p=(ROOT.parent/'out' if old else OUT)/'review.json';items=json.loads(p.read_text())['items']
    subjects={};lookup={};view=[];baseline=[];conflict=[];cuts=[];tiny=[];count=0
    for key in PARAM:subjects[key],lookup[key]=pump(key,old)
    for i,row in enumerate(items):
        row['num']=i+1
        if row['title'] in ('EX5 · 泵身','HF · 泵身','EX5 · 轴端','HF · 轴端'):
            if old:baseline.append(row)
            continue
        view.append(row)
    def compare(key,module,id,name,b):
        nonlocal count
        count+=1;inter=module^b
        if inter.status()!=mf.Error.NoError:raise RuntimeError((key,id,name,inter.status()))
        volume=inter.volume()
        if not math.isfinite(volume):raise RuntimeError('bad volume')
        if volume<=.001:return
        record=[key,id,name,round(volume,4)]
        if not old and name==key+' · 减振支座':
            # Distinct polygonization of the equal diameter cylinders produces thin chord artefacts.
            # Verify nominal seat centre/radius/overlap separately on analytic faces.
            spec=PARAM[key];xyz=inter.to_mesh().vert_properties[:,:3];local=(xyz-np.array(spec['center']))@np.asarray(spec['rot'])+[0,0,spec['datum']]
            seat=int(np.argmin(abs(np.mean(local[:,2])-np.array(spec['seats']))))
            err=float(np.max(abs(np.linalg.norm(local[:,:2],axis=1)-spec['neck'][seat]/2)))
            assert err<.02 and np.max(abs(local[:,2]-spec['seats'][seat]))<2.01 and volume<.25,(key,err,volume)
            tiny.append(record);return
        conflict.append(record)
        m=inter.to_mesh();cuts.append(dict(title=name,mat='hit',v=m.vert_properties[:,:3].round(4).flatten().tolist(),f=m.tri_verts.flatten().tolist()))
    cache={}
    for key,pump_solid in subjects.items():
        for x in view:
            v=np.asarray(x['v']).reshape((-1,3));bounds=(*v.min(0),*v.max(0))
            if bbsep(bounds,pump_solid.bounding_box())>0:continue
            if x['num'] not in cache:cache[x['num']]=shape(v,x['f'])
            compare(key,pump_solid,x['num'],x['title'],cache[x['num']])
    compare('EX5',subjects['EX5'],'HF','HF 新泵体',subjects['HF'])
    gap=subjects['EX5'].min_gap(subjects['HF'],100)
    print('03' if old else '06','collision',conflict,'seats',tiny,'gap',gap,'narrow checks',count)
    return dict(fixed=view,pumps=lookup,baseline=baseline,cuts=cuts,hits=conflict,seats=tiny,gap=round(gap,3),tested=count)

before=investigate(True);after=investigate(False)
assert before['gap']==0 and not after['hits'] and after['gap']>5
assert len(after['seats'])==4
write('joint.json',after)
with (OUT/'双泵复核.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['工况','泵型','实体','名称','相交 mm³','类别'])
    for name,result in [('03 原位同时替换',before),('06 候选双泵',after)]:
        for row in result['hits']:w.writerow([name,*row,'网格相交，含套接'])
        for row in result['seats']:w.writerow([name,*row,'等径抱孔，须与解析接触面复核'])
        if not result['hits']:w.writerow([name,'双泵','—','除等径抱孔外',0,'未检出大于 0.001 mm³ 的交叠'])
# Keep only context relevant to the local original-pose view.
def bay(row):
    return row['page'] in (43,44) or row['code'] in ('1402','1706','1707','1708','1709','1512','1801','1802','1803','1804','1806')
before['fixed']=[x for x in before['fixed'] if bay(x)]
write('old.json',before)
