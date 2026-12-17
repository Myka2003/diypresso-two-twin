import bpy,json
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;xyz={}
for k in ('07 EX5','08 HF'):
    coords=[obj.matrix_world@v.co for obj in bpy.data.collections[k].objects if obj.type=='MESH' for v in obj.data.vertices]
    xyz[k]=[[round(min(c),3),round(max(c),3)] for c in zip(*coords)]
assert xyz['07 EX5'][1]==[-190.,-68.] and xyz['08 HF'][0]==[-82.5,14.5],xyz
assert sum(obj.type=='MESH' for obj in s.objects)==392
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath='/work/out/Two-06.blend',compress=True)
print('VALID 06',bpy.app.version_string,xyz)
