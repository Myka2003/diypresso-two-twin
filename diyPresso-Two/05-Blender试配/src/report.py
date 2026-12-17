"""Compare study meshes with 03 nominal assembly in its original mm coordinates."""
from pathlib import Path
import csv,base64,json,os
import numpy as np,trimesh
os.chdir(Path(__file__).resolve().parents[1]);out=Path('out')
models=json.loads((out/'library.json').read_text());scene=json.loads(Path('../out/review.json').read_text())['items']
for k,d in models.items():
    parts=[trimesh.Trimesh(a['v'],a['f']) for a in d['parts']]
    if not all(s.is_volume for s in parts):raise RuntimeError(k+' open component')
    print(k,len(parts),'closed component(s)',d['dims'])
    if k in ('RS15','MKR','2020'):continue
    union=trimesh.boolean.union(parts,engine='manifold') if len(parts)>1 else parts[0]
    if not (union.is_volume and union.body_count==1):raise RuntimeError(k+' external envelope is not connected')
    union.export(out/(k+'-study.stl'))
    if k not in ('EX5','HF'):continue
    idx=[i for i,x in enumerate(scene) if x['title'] in (k+' · 泵身',k+' · 轴端')]
    assert len(idx)==3
    core=next(x for x in scene if x['title']==k+' · 泵身')
    mid=np.asarray(core['v']).reshape((-1,3));center=(mid.max(axis=0)+mid.min(axis=0))*.5
    # Map drawing +Z to 03 outlet and local terminal +Y to machine +Z. Both rotations are proper.
    rotation=np.array([[-1,0,0],[0,0,1],[0,1,0]] if k=='EX5' else [[0,0,1],[1,0,0],[0,1,0]])
    assert np.linalg.det(rotation)==1
    datum=np.array([0.,0.,43 if k=='EX5' else 34.5]);vertices=np.asarray(union.vertices)
    union.vertices=(vertices-datum)@rotation.T+center
    def local(p):return (p-center)@rotation+datum
    old=[];hits=[];unverified=[];context=[]
    for i,x in enumerate(scene):
        v=np.array(x['v']).reshape((-1,3));f=np.array(x['f']).reshape((-1,3));title=x['title']
        if i in idx:
            old.append(dict(v=local(v).round(4).tolist(),f=f.tolist()));continue
        if (np.minimum(union.bounds[1],v.max(0))-np.maximum(union.bounds[0],v.min(0))<=1e-4).any():continue
        other=trimesh.Trimesh(v,f)
        if not other.is_volume:unverified.append([i+1,title]);continue
        common=trimesh.boolean.intersection([union,other],engine='manifold')
        if common.volume>.05:
            hits.append([i+1,title,round(float(common.volume),2)])
            cv=local(np.asarray(common.vertices));context.append(dict(v=cv.round(4).tolist(),f=common.faces.tolist()))
    dimensions=np.ptp(np.concatenate([np.asarray(x['v']) for x in old]),axis=0)
    d.update(old=old,overlap=context,oldLength=round(float(dimensions[2]),2),hits=hits,unverified=unverified)
    print(k,'nominal length',dimensions[2],'hits',hits,'bad references',unverified)
with open(out/'试配.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['候选模型','03 旧轴长 mm','图纸轴长 mm','03 实体编号','名称','相交体积 mm³','条件'])
    for k in ('EX5','HF'):
        r=models[k]
        for n,name,v in r['hits']:w.writerow([k,r['oldLength'],r['dims'][2],n,name,v,'泵体中点重合、端子朝上；旧支架、OPV、管路不动；分别试装'])
        for n,name in r['unverified']:w.writerow([k,r['oldLength'],r['dims'][2],n,name,'未核','网格不闭合'])
template=Path('src/view.html')
if template.exists():
    lib=base64.b64encode(Path('../../vendor/three.module.min.js').read_bytes()).decode()
    page=template.read_text().replace('@@LICENSE@@',Path('../../vendor/THREE-LICENSE.txt').read_text()).replace('@@LIB@@',lib).replace('@@DATA@@',json.dumps(models,separators=(',',':'),ensure_ascii=False))
    Path('零件试配.html').write_text(page)
