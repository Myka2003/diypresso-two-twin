"""MCP for Blender payload. One Blender unit represents 1 mm. Reference geometry only."""
import bpy,math,json
from mathutils import Vector,Quaternion
from pathlib import Path
pi=math.pi
scene=bpy.context.scene
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=.001;scene.unit_settings.length_unit='MILLIMETERS'
scene.name='diyPresso Two | 05 • bench, not fabrication'
colors={'steel':'c1cdd2','metal':'87989e','black':'252f33','ivory':'f3eddb','red':'ba3025','brass':'d39a44','pcb':'207566','navy':'193a58','light':'ffffff','accent':'eb6d26'}
materials={}
for k,c in colors.items():
    m=bpy.data.materials.new(k);m.diffuse_color=tuple((a/255)**2.2 for a in bytes.fromhex(c))+(1,);m.metallic=.72 if k in ('steel','metal','brass') else .04;m.roughness=.29;materials[k]=m

def module(key,origin,source,grade):
    global root,coll
    coll=bpy.data.collections.new(key);scene.collection.children.link(coll)
    root=bpy.data.objects.new(key+' | '+grade,None);coll.objects.link(root);root.location=origin;root.empty_display_size=2;root['source']=source;root['grade']=grade;root['key']=key

def finish(o,name,mat,bev=0):
    if o.name not in coll.objects:coll.objects.link(o)
    for old in list(o.users_collection):
        if old!=coll:old.objects.unlink(o)
    o.name=root['key']+' • '+name;o.parent=root;o.data.materials.append(materials[mat]);o.color=materials[mat].diffuse_color
    if bev:
        mod=o.modifiers.new('edge finish • approximate','BEVEL');mod.width=bev;mod.segments=3;mod.limit_method='ANGLE';mod.angle_limit=.54
    return o

def block(n,pos,size,mat='steel',bev=.3):
    bpy.ops.mesh.primitive_cube_add(size=1,location=pos);o=bpy.context.object;o.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return finish(o,n,mat,bev)

def segment(n,a,b,d,mat='steel',d2=None,count=64,bev=.12):
    a,b=Vector(a),Vector(b);v=b-a
    bpy.ops.mesh.primitive_cone_add(vertices=count,radius1=d/2,radius2=(d if d2 is None else d2)/2,depth=v.length,location=(a+b)*.5)
    o=bpy.context.object;o.rotation_mode='QUATERNION';o.rotation_quaternion=v.to_track_quat('Z','Y')
    for f in o.data.polygons: f.use_smooth=abs(f.normal.z)<.95
    return finish(o,n,mat,bev)

def lathe(n,x,y,z0,z1,d,mat='steel',d2=None,count=64,bev=.12):return segment(n,(x,y,z0),(x,y,z1),d,mat,d2,count,bev)

def cut(obj,tool):
    bpy.context.view_layer.update();bpy.context.view_layer.objects.active=obj
    for mod in list(obj.modifiers):bpy.ops.object.modifier_apply(modifier=mod.name)
    m=obj.modifiers.new('Bore','BOOLEAN');m.operation='DIFFERENCE';m.solver='EXACT';m.object=tool
    bpy.ops.object.modifier_apply(modifier=m.name);bpy.data.objects.remove(tool,do_unlink=True)

def load_catalog(key,position):
    a=[row for row in catalog if row['key']==key];module(key,position,a[0]['ref'],'import / source mesh')
    for i,r in enumerate(a):
        mesh=bpy.data.meshes.new(key+' catalog');mesh.from_pydata(r['v'],[],r['f']);mesh.update();obj=bpy.data.objects.new(key,mesh);finish(obj,'import %02d'%i,r['mat'])

catalog=json.loads(Path('refs/catalog.json').read_text())
load_catalog('RS15',(-116,142,0));load_catalog('MKR',(-16,143,0));load_catalog('2020',(72,146,0))

def pump(big,position):
    key='EX5' if big else 'HF'
    module(key,position,('ULKA-E.pdf pp.1,3' if big else 'ULKA-HF.pdf p.1')+' • CEME / diyPresso manual pp.43–44','drawing envelope / verify mounting')
    z0,z1,L,W,D,h,w,t=(18,68,122,54.3,47,32,6.3,2.5) if big else (16,53,97,38,33,19,4.7,2)
    root['axis']='Z, inlet face at zero';root['nominal_L']=L;root['nominal_W']=W;root['nominal_D']=D+8;root['case_end']=z1
    root['notes']='122 prioritized over 18+50+55=123; neck positions not certified' if big else 'HF family; confirm the steam pump suffix'
    # Frame stampings and solenoid. Rounded corners, colours and unmarked details are approximate.
    c=(z0+z1)/2;length=z1-z0
    lathe('coil',0,0,z0+t,z1-t,D,'red' if big else 'navy',bev=.7)
    for side in (-1,1):
        block('magnetic yoke',((W-t)*side/2,0,c),(t,h,length),'metal',.65)
        block('yoke end',(0,0,c+side*(length-t)/2),(W-2*t,h,t),'steel',.38)
    at=z1-t-3.0
    block('terminal block',(0,D/2-2,at-1.5),(W*.61,9,9),'red' if big else 'ivory',.55)
    for x in (-W*.13,W*.13):
        lug=block('blade contact',(x,D/2+7.6,at-7.2),(w,.8,12.4),'steel',.15)
        block('terminal bridge',(x,D/2+4.85,at-1.4),(w,4.7,.8),'steel',.08)
        cut(lug,segment('bore',(x,D/2+6,at-10),(x,D/2+9,at-10),1.65,'black',bev=0))
    # Drawing call-outs; no threaded bores or internal paths are simulated.
    a=7.2 if big else 6.6;neck=13.2 if big else 10
    lathe('barb',0,0,0,4,a*.76,'ivory',a);lathe('nose',0,0,4,z0-5.5,a*.88,'ivory');lathe('stop',0,0,z0-5.5,z0-4.5,neck+1.2,'ivory')
    lathe('inlet eye seat',0,0,z0-4.5,z0,neck,'ivory')
    block('head moulding',(0,0,z1+2.5),(W*.85,h*.77,5),'ivory',1)
    for sign in (-1,1):lathe('fastener',W*.33*sign,0,z1+5,z1+7,4,'metal',count=12)
    if big:
        lathe('boss',0,0,73,86,25,'ivory',20);lathe('collar',0,0,86,90,16,'ivory');lathe('outlet eye seat',0,0,90,94.5,13.5,'brass')
        nose=lathe('EX brass end',0,0,94.5,122,14,'brass',bev=0)
        for side in [-1,1]:cut(nose,block('flat',(side*8,0,106),(4,18,6),'metal',0))
        cut(nose,lathe('port',0,0,114,123,9.5,'black',bev=0))
    else:
        lathe('boss',0,0,58,62,18,'ivory',11);lathe('stem',0,0,62,81.5,11,'ivory');lathe('outlet eye seat',0,0,81.5,86,10,'ivory');lathe('collar',0,0,86,87,12,'ivory');lathe('tip',0,0,87,93,6,'ivory');lathe('barb',0,0,93,97,6.6,'ivory',5.2)

pump(True,(-143,0,0));pump(False,(-73,0,0))
# Three-axis cube: the manual specifies only the 20 mm envelope and M6 fasteners.
module('CUBE',(125,145,10),'diyPresso Two manual pp.12,24,27','concept only / hole diameters assumed')
body=block('20 mm cube shell',(0,0,0),(20,20,20),'metal',.72)
for i in range(3):
    ax=Vector(tuple(1 if i==j else 0 for j in range(3)))
    cut(body,segment('assumed clearance',-ax*11,ax*11,6.6,'black',count=61+2*i,bev=0))
    cut(body,segment('assumed recess',ax*4.5,ax*11,12,'black',count=64,bev=0))
root['warning']='not a machining model; keyed tabs and counterbores to be measured'
# Combined E61 silhouette from assembly views. The anchor frame comes from 03, not a production drawing.
module('E61',(78,14,0),'diyPresso Two pp.15,61,62,64,98; E61_2.jpg, E61_4.jpg','illustrative only / no measured bolt pattern')
root['warning']='All unsized distances provisional. Do not drill the panel from this assembly.'
plate=block('back flange',(0,0,101),(82,13,87),'steel',5)
for x,z,d in [(-26,101,8),(26,101,8),(0,82,13),(0,120,13)]:cut(plate,segment('bore',(x,-9,z),(x,9,z),d,'black',bev=0))
block('bridge',(0,-26,99),(48,39,53),'steel',6)
lathe('group cone',0,-72,77,143,61,'steel',37);lathe('lower bell',0,-72,51,77,82,'steel',82,bev=2.8)
lathe('seal',0,-72,48.8,51,69,'black');lathe('screen',0,-72,47,48.8,57,'metal')
lathe('top nut',0,-72,143,151,36,'metal',count=6);lathe('cap',0,-72,151,157,27,'steel');lathe('cap screw',0,-72,157,162,23,'metal',count=6)
lathe('valve body',0,-25,31,73,30,'steel');lathe('drain union',0,-25,22,31,32,'metal',count=6);lathe('discharge',0,-25,5,22,23,'steel',26);lathe('lower lip',0,-25,0,5,16,'brass')
segment('lever pivot',(23,-32,93),(52,-32,93),26,'steel');segment('pivot cap',(52,-32,93),(59,-32,93),22,'metal',count=6)
segment('handle stem',(49,-32,93),(49,-63,44),7);segment('lever knob',(49,-63,44),(49,-85,9),12,'black',22,bev=1.5)
segment('gauge adapter',(0,-89,108),(0,-104,115),17,'brass');segment('gauge case',(0,-104,115),(0,-121,115),39,'metal');segment('dial',(0,-121,115),(0,-122,115),34,'ivory')
for i in range(15):
    a=(-.75+i*1.5/14)*pi;dx,dz=math.sin(a),math.cos(a);segment('gauge mark',(13*dx,-122.2,115+13*dz),(15*dx,-122.2,115+15*dz),.65,'black',count=8,bev=0)
segment('dial needle',(0,-122.45,115),(-9,-122.45,122),1,'black');segment('needle pin',(0,-122,115),(0,-123,115),3,'metal')
# Matched object roles, local millimetre origins, non-destructive library coordinates.
bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.update()
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active;v.shading.color_type='MATERIAL';v.overlay.show_overlays=False;v.region_3d.view_location=(0,47,60);v.region_3d.view_distance=575;v.region_3d.view_rotation=Quaternion((1,0,0),1.09);v.region_3d.view_perspective='ORTHO';v.clip_end=20000
print('Two 05 / library created:',len(bpy.data.objects),'objects. All dimensions in mm.')
