import bpy,json,math
from pathlib import Path
from mathutils import Vector
bpy.context.view_layer.update()
scene=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
models={}
for root in [o for o in scene.objects if o.type=='EMPTY' and 'key' in o]:
    key=root['key'];rows=[];points=[]
    for obj in root.children:
        evaluated=obj.evaluated_get(dg);mesh=evaluated.to_mesh();mesh.calc_loop_triangles()
        mat=root.matrix_world.inverted()@evaluated.matrix_world
        xyz=[[round(c,5) for c in mat@v.co] for v in mesh.vertices]
        faces=[list(t.vertices) for t in mesh.loop_triangles]
        assert xyz and faces and all(math.isfinite(c) for p in xyz for c in p),obj.name
        rows.append(dict(name=obj.name,mat=obj.data.materials[0].name,v=xyz,f=faces));points+=xyz;evaluated.to_mesh_clear()
    dims=[round(max(x)-min(x),3) for x in zip(*points)]
    models[key]=dict(name=key,dims=dims,source=root['source'],grade=root['grade'],parts=rows)
for key,expected in {'EX5':[54.3,55,122],'HF':[38,41,97],'CUBE':[20,20,20],'2020':[20,20,80],'MKR':[61.5,25,1.6],'RS15':[74.56,51.1,28]}.items():
    assert all(abs(a-b)<.04 for a,b in zip(models[key]['dims'],expected)),(key,models[key]['dims'])
assert len(models)==7 and len(models['RS15']['parts'])==20
Path('/work/out/library.json').write_text(json.dumps(models,ensure_ascii=False,separators=(',',':')))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath='/work/out/Two-05.blend',compress=True)
print('VALID',bpy.app.version_string,{key:r['dims'] for key,r in models.items()})
