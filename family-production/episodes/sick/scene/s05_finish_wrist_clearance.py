"""Source follow-through micro-correction. Recompute the rigid arm+shoe geometry against real visible hair over five poses, not a hide/disable trick."""
import bpy as b,sys,math,itertools,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=b.context.scene;o=s.objects;d=b.context.evaluated_depsgraph_get();layer=b.context.view_layer;J=Path(sys.argv[sys.argv.index('--')+1]).resolve();J.mkdir(exist_ok=True,parents=True);arm=o['Mom Left Arm'];shoes=['cream felt sole','pink felt upper'];bad=[n.name for n in o if n.name.startswith('Mom hair /') and n.type=='MESH' and not n.hide_render]+['Mom | Head','Mom | Torso','Mom | Right Arm'];ws={62:.16,63:.60,64:1.,65:.60,66:.16}
def tr(n):
 ob=o[n].evaluated_get(d);me=ob.to_mesh();v=[ob.matrix_world@q.co for q in me.vertices];fs=[tuple(q.vertices) for q in me.polygons];ob.to_mesh_clear();return BVHTree.FromPolygons(v,fs)
base={};others={}
for f in ws:
 s.frame_set(f);base[f]=arm.rotation_euler.copy();others[f]={q:tr(q) for q in bad}
candidates=sorted((sum(t*t for t in p),p) for p in itertools.product([0,-1.5,1.5,-3,3,-5,5,-8,8],repeat=3));chosen=None
for _,v in candidates:
 good=True;saved={}
 for f in [64,63,65,62,66]:
  s.frame_set(f);rot=base[f].copy()
  for i,val in enumerate(v):rot[i]+=math.radians(val)*ws[f]
  arm.rotation_euler=rot;layer.update();sold=[tr(q) for q in shoes]
  if any(z.overlap(other) for z in sold for other in others[f].values()):good=False;break
  if tr('Mom | Left Arm').overlap(others[f]['Mom | Head']):good=False;break
  saved[f]=rot.copy()
 if good:chosen=v;break
if chosen==None:raise ValueError('No real collision-free gentle rotation')
for f,rot in saved.items():
 s.frame_set(f);arm.rotation_euler=rot;arm.keyframe_insert('rotation_euler',frame=f)
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(J/'native.blend'),compress=True);(J/'true-finish-wrist.json').write_text(json.dumps({'euler_degrees_delta_at_peak':chosen,'weighted_neighbors':ws,'collision_free_multi_frame':True}))
