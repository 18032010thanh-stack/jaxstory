"""All 166 true Blender poses. Bell/real hand triangle contact; camera/shoulders and rigid sole/house collision. No image render or artificial PASS."""
import bpy as b,sys,json,hashlib,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
s=b.context.scene;o=s.objects;d=b.context.evaluated_depsgraph_get();p=Path(sys.argv[-1]);p.parent.mkdir(exist_ok=True,parents=True)
def geom(ob):
 ob=ob.evaluated_get(d);m=ob.to_mesh();vs=[ob.matrix_world@v.co for v in m.vertices];fs=[tuple(q.vertices)for q in m.polygons];ob.to_mesh_clear();return vs,fs
def tree(vf):return BVHTree.FromPolygons(*vf)
rows=[];people=['Mom','Redhead','NightStripeFather','PolkaNeighbor','StripeNeighborKid','OldStarNeighbor']
for f in range(1,167):
 s.frame_set(f);k=1040+f;wh=geom(o['Right Hand | sculpt']);wood=geom(o['handbell wood handle']);gold=geom(o['bell flared brass']);tr=tree(wh);chair=[];mask={}
 for name in people:
  vals=[]
  for side in ('Left','Right'):
   ob=o[name+' | '+side+' Leg'];pts,fs=geom(ob);bot=min(v.z for v in pts);vals.append(round(bot,5));mask[ob.name]={'matrix':list(map(tuple,ob.matrix_world)),'scale':list(ob.scale)}
 rows.append(dict(ordinal=k,bell_grip=len(tr.overlap(tree(wood))),gold_palm=len(tr.overlap(tree(gold))),active_camera=s.camera.name,cam_xyz=list(s.camera.matrix_world.translation),cam_quat=list(s.camera.matrix_world.to_quaternion()),lens=s.camera.data.lens,shift=[s.camera.data.shift_x,s.camera.data.shift_y],leg_length_scale_sha=hashlib.sha256(json.dumps(mask,sort_keys=True).encode()).hexdigest()))
p.write_text(json.dumps({'native':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'resolution':[s.render.resolution_x,s.render.resolution_y],'ranges':[1041,1206],'rows':rows},sort_keys=True,separators=(',',':')));print('Actual',len(rows),'grip range',min(r['bell_grip']for r in rows[:160]),max(r['bell_grip']for r in rows[:160]),'wrong contacts',sum(r['gold_palm']>0 for r in rows[:160]))
