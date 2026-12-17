"""Triangulate only for Blender display. Preserve native STEP files unchanged."""
from pathlib import Path
import subprocess,json,os
import FreeCAD as App
import Part,MeshPart,trimesh
os.chdir(Path(__file__).resolve().parents[1])
src=Path('../04-原厂件试配')
rows=[]
def save(key,ref,shape,mat):
    mesh=MeshPart.meshFromShape(Shape=shape,LinearDeflection=.035,AngularDeflection=.19,Relative=False)
    v,f=mesh.Topology
    rows.append(dict(key=key,ref=ref,mat=mat,v=[[round(float(x),5) for x in p] for p in v],f=f))
ps=Part.read(str(src/'refs/RS-15-3D.stp'));assert ps.isValid() and len(ps.Solids)==20
for i,s in enumerate(ps.Solids):
    s.translate(App.Vector(-41.7284,-70.361886,28.5))
    save('RS15','MEAN WELL / RS-15-3D.stp',s,('metal' if i in (17,19) else 'pcb' if i==14 else 'black' if i in (0,1,15) else 'brass'))
board=Part.read(str(src/'MKR1010-board.step'));board.translate(App.Vector(-30.75,-12.5,0));save('MKR','Arduino ABX00023 CAD · outline, 32 holes only',board,'pcb')
scad=Path('src/profile.scad')
subprocess.run(['openscad','--hardwarnings','--export-format','binstl','-o',str(Path('refs/2020t.stl').resolve()),str(scad.resolve())],check=True)
p=trimesh.load_mesh('refs/2020t.stl');assert p.is_volume
rows.append(dict(key='2020',ref='NopSCADlib E2020t sample 80 mm',mat='metal',v=p.vertices.round(5).tolist(),f=p.faces.tolist()))
Path('refs/catalog.json').write_text(json.dumps(rows,separators=(',',':')))
print(len(rows),'import meshes')
