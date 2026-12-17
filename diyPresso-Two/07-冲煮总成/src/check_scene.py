import bpy,json
from pathlib import Path
s=bpy.context.scene;p=json.loads(Path('out/scene.json').read_text());assert len(s.objects)==1+len(p['fixed'])+len(p['head'])
f=next(o for o in s.objects if 'back flange' in o.name)
assert abs(max((f.matrix_world@v.co).y for v in f.data.vertices)+210.5)<.01
assert len(bpy.data.collections['04 原位手柄 · 干涉'].objects)==3
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath='/work/out/Two-07-review.blend',compress=True)
print('VALID registration, NOT fit approval',bpy.app.version_string,len(s.objects))
