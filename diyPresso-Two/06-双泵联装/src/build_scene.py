"""Blender MCP payload: place 05 meshes at the checked 06 coordinates without scaling."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector,Quaternion
scene=bpy.context.scene
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=.001;scene.unit_settings.length_unit='MILLIMETERS'
scene.name='diyPresso Two • 06 · 双泵候选 / 非加工'
pack=json.loads(Path('out/joint.json').read_text());colors=dict(steel='bfc8c8',alu='dae0df',black='293337',gray='526470',glass='a6dadb',frost='99aab3',water='73babb',brass='ca8f44',copper='d47a43',chip='213637',pcb='398576',red='bd4938',lcd='124657',ivory='fff9e9',blue='32579b',gold='d3aa25',green='509959',umber='99582f',metal='87989e',navy='193a58')
materials={}
for k,c in colors.items():
    m=bpy.data.materials.new(k);m.diffuse_color=tuple((x/255)**2.2 for x in bytes.fromhex(c))+(1,);m.metallic=.65 if k in ('metal','steel','brass','alu','copper') else .03;materials[k]=m
colls={}
for k in ['01 机架','02 电控','03 双泵支座','04 热块与水路','05 前面板和锅炉','06 外壳与附件','07 EX5','08 HF']:
    c=bpy.data.collections.new(k);scene.collection.children.link(c);colls[k[:2]]=c

def add(d,k,idx):
    me=bpy.data.meshes.new(d['title']);vs=d['v'];fs=d['f'];pts=list(zip(*[iter(vs)]*3));origin=Vector(tuple((min(x)+max(x))/2 for x in zip(*pts)))
    me.from_pydata([Vector(p)-origin for p in pts],[],list(zip(*[iter(fs)]*3)));me.update()
    o=bpy.data.objects.new(idx+' · '+d['title'],me);colls[k].objects.link(o);o.location=origin
    mat=materials[d['mat']];me.materials.append(mat);o.color=mat.diffuse_color;o['source']=d.get('code','05 MCP')
    return o
for d in pack['fixed']:
    p=d['page'];k='03' if p in (43,44,29) else '01' if p<=36 else '02' if p<=40 or 72<=p<=88 else '04' if p<=54 or p in (68,69) else '05' if p<=70 else '06'
    add(d,k,str(d['num']).zfill(3))
for k,key in [('07','EX5'),('08','HF')]:
    root=bpy.data.objects.new(key+' • 05 整体移动',None);colls[k].objects.link(root);root.empty_display_size=2
    for i,d in enumerate(pack['pumps'][key]):add(d,k,key+str(i+1)).parent=root
colls['06'].hide_viewport=True
bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.update()
for sc in bpy.data.screens:
    for a in sc.areas:
        if a.type=='VIEW_3D':
            v=a.spaces.active;v.shading.color_type='MATERIAL';v.overlay.show_overlays=False;v.region_3d.view_location=(0,-188,158);v.region_3d.view_distance=890;v.region_3d.view_rotation=Quaternion((0,0,1),-1.12)@Quaternion((1,0,0),1.14);v.region_3d.view_perspective='ORTHO';v.clip_end=20000
print('06 assembled',len(scene.objects),'objects. Show 06 collection to install covers.')
