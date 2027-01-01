"""Final physical set fitting; genuine earlier performance and source cameras untouched. No render."""
from pathlib import Path
import sys,json,bpy as b
from mathutils import Vector as V
P=Path(sys.argv[sys.argv.index('--')+1]);sc=b.context.scene;sc.frame_set(1);b.context.preferences.filepaths.save_version=0
def delta(o,w):
 if o.parent:o.location+=o.parent.matrix_world.to_3x3().inverted()@V(w)
 else:o.location+=V(w)
sofa=[o for o in sc.objects if o.name.startswith('Living.Sofa')];assert len(sofa)==5
for o in sofa:delta(o,(-1.24,0,0))
# Refit the actual original backdrop depth: structural plaster, glass opening and clock remain 3D and views share the same set.
wall=[o for o in sc.objects if o.name.startswith(('Living.North.','Living.BelowWindow','Living.WindowLintel','Living.DoorLintel','Living.window','Living.Windowsill'))]
assert len(wall)==10
for o in wall:delta(o,(0,-4,0))
delta(sc.objects['Living.windowL'],(2.45,0,0))
sill=sc.objects['Living.Windowsill'];delta(sill,(1.30,.245,0));sill.scale.x*=4.91/7.56;sill.scale.y*=.255/.84

for n in ['Living.Clock','Living.ClockMinute','Living.ClockHour']:delta(sc.objects[n],(1.72,-3.81,.63))
delta(sc.objects['Interior.CreamCeiling'],(0,0,.91))
def box(n,pt,size,mat):
 b.ops.mesh.primitive_cube_add(size=1,location=pt);o=b.context.object;o.name=n;o.dimensions=size;b.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat);return o
sage=b.data.materials['Interior.SagePaint'];cream=sc.objects['Interior.CreamCeiling'].data.materials[0]
new=[box('Interior.ClockWallPanel',(-1.995,6.44,5.155),(2.48,.405,4.354),sage),box('Interior.NorthUpperPlaster',(0,6.44,9.120),(23.42,.405,.982),sage),box('Interior.NorthCoving',(0,6.207,9.557),(23.42,.046,.095),cream)]
# Exterior architecture ends at the new back wall, so the real window sees outdoors rather than the underside of an unrealistically long roof extension.
ceiling=sc.objects['Interior.CreamCeiling'];ceiling.scale.y*=17.40/21.52;delta(ceiling,(0,-2.06,0))
sky=sc.objects['Exterior.ClearBlueSky'];sky.scale.z*=4.5;delta(sky,(0,0,35))
# There is one younger tree outside the window in the reference. Construct a real trunk and an irregular low-poly crown in the same outdoor space.
trunk=box('Exterior.WindowYardTreeTrunk',(6.95,11.20,2.74),(.44,.49,5.40),sc.objects['Exterior.TreeTrunk'].data.materials[0])
b.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=(6.95,11.20,6.18));crown=b.context.object;crown.name='Exterior.WindowYardTreeCrown';crown.scale=(2.60,1.74,2.86);crown.data.materials.append(sc.objects['Exterior.TreeCrown'].data.materials[0]);new.extend([trunk,crown])
inv=P/'inventory.json';j=json.loads(inv.read_text())
for o in new:j['art'][o.name]={'category':'environment' if o.name.startswith('Exterior.') else 'set','collision_check':True,'asset_id':'original-house'}
inv.write_text(json.dumps(j,indent=2)+'\n');q=P/'spec.json';k=json.loads(q.read_text());k['attempt']='try-13-recovered';q.write_text(json.dumps(k,indent=2)+'\n');b.ops.wm.save_as_mainfile(filepath=str(P/'native.blend'),compress=True,relative_remap=False)
