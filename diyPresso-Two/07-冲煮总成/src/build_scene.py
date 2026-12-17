# Blender MCP payload: explicit fail-case registration, not a corrected assembly.
import bpy,json
from pathlib import Path
from mathutils import Vector, Quaternion
s=bpy.context.scene
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s.unit_settings.system='METRIC';s.unit_settings.scale_length=.001;s.unit_settings.length_unit='MILLIMETERS'
s.name='07 • 未通过配合 / registration only'
pack=json.loads(Path('out/scene.json').read_text());r=pack['review']
cs={}
for n in ['01 E61 · 05','02 锅炉和连管 · 06','03 M8 固定件','04 原位手柄 · 干涉','05 前面板 · 参考','06 周边件','07 One 锅炉尺寸对照 · 非替换件']:
    c=bpy.data.collections.new(n);s.collection.children.link(c);cs[n[:2]]=c
palette={'steel':'c2cdd1','metal':'738489','brass':'da963d','black':'2d333b','ivory':'f3eddb','red':'d24a2d','copper':'c87944','gray':'516870','blue':'3865bf','green':'458c7a'}
materials={}
for n,col in palette.items():
    m=bpy.data.materials.new(n);m.diffuse_color=tuple((c/255)**2.2 for c in bytes.fromhex(col))+(1,);materials[n]=m

def obj(row,idx,mat):
    mesh=bpy.data.meshes.new(row['name']);vs=row['v'];center=Vector(tuple((max(x)+min(x))/2 for x in zip(*vs)))
    mesh.from_pydata([Vector(p)-center for p in vs],[],row['f']);mesh.update();o=bpy.data.objects.new(row['name'],mesh);cs[idx].objects.link(o);o.location=center;mesh.materials.append(materials[mat]);o['review_only']=True
for p in pack['head']:obj(p,'01',p['mat'])
for p in pack['fixed']:
    code=p['code'];idx='02' if code in ('1515','1516','1517') else '03' if code in ('1308','1312','1316','1609') else '04' if code=='1901' else '05' if code=='1401' else '06'
    mat='red' if idx=='04' else 'green' if code=='1609' else p['mat']; obj(p,idx,mat)
# Only the outer cylinder in the vendor drawing, in a disabled comparison collection.
bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=35,depth=165,location=r['boiler_center']);env=bpy.context.object;env.name='DP-HW-010 • 165 × Ø70 / One / reference only';env.display_type='WIRE';env.hide_render=True
for c in list(env.users_collection):c.objects.unlink(env)
cs['07'].objects.link(env)
for idx in ('05','07'):cs[idx].hide_viewport=True
bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.update()
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active;v.shading.color_type='MATERIAL';v.overlay.show_overlays=False;v.region_3d.view_location=(0,-250,185);v.region_3d.view_distance=558;v.region_3d.view_rotation=Quaternion((0,0,1),1.18)@Quaternion((1,0,0),1.23);v.region_3d.view_perspective='ORTHO';v.clip_end=20000
print('Registered E61:',r['translation'],'objects',len(s.objects))
