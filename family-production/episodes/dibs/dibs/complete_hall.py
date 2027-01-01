"""Complete source room beyond the authentic left door. Build real sidewalls, ceiling and a back door, while preserving the north garden window and actors."""
from pathlib import Path
import sys,json,bpy as b
from mathutils import Vector as V
P=Path(sys.argv[sys.argv.index('--')+1]);sc=b.context.scene;sc.frame_set(1);b.context.preferences.filepaths.save_version=0
def material(n,color):
 m=b.data.materials.new(n);m.diffuse_color=(*color,1);m.use_nodes=True;pr=m.node_tree.nodes['Principled BSDF'];pr.inputs['Base Color'].default_value=(*color,1);pr.inputs['Roughness'].default_value=.87;return m
plaster=material('Hall painted midnight sage',(.051,.085,.075));door=material('Hall deep oak',(.093,.047,.025));trim=material('Hall shadowed ivory',(.27,.245,.186));objects=[]
def box(n,pt,sz,mat):
 b.ops.mesh.primitive_cube_add(size=1,location=pt);o=b.context.object;o.name=n;o.dimensions=sz;b.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat);objects.append(o)
box('AdjacentHall.WestSide',(-10.145,8.112,4.656),(.19,2.89,9.31),plaster)
box('AdjacentHall.EastSide',(-4.215,8.112,4.656),(.19,2.89,9.31),plaster)
box('AdjacentHall.Rear',(-7.18,9.661,4.657),(6.124,.185,9.31),plaster)
box('AdjacentHall.Ceiling',(-7.18,8.203,9.418),(6.125,3.10,.19),plaster)
box('AdjacentHall.DoorFrame',(-7.67,9.521,3.175),(3.15,.075,6.33),trim)
box('AdjacentHall.DoorLeaf',(-7.67,9.463,3.087),(2.955,.035,6.16),door)
for z in [1.61,4.45]:box('AdjacentHall.RaisedPanel',(-7.67,9.429,z),(2.49,.026,2.28),door)
sky=sc.objects['Exterior.ClearBlueSky'];sky.location.y=26.2;sky.scale.x*=2.5
# The original sky is an external backdrop behind house and trees; never encloses cameras. No source image mapping.
q=P/'inventory.json';v=json.loads(q.read_text())
for o in objects:v['art'][o.name]={'category':'set','collision_check':True,'asset_id':'original-house'}
q.write_text(json.dumps(v,indent=2)+'\n');q=P/'spec.json';v=json.loads(q.read_text());v['attempt']='try-14-recovered';q.write_text(json.dumps(v,indent=2)+'\n');b.ops.wm.save_as_mainfile(filepath=str(P/'native.blend'),compress=True,relative_remap=False)
