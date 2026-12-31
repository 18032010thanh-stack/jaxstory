"""Source seated right shoe peeks above actual hand, as source visible heel; preserve genuine mesh, wrist and pose.
Small object contact source permits localized grip. No renderer, no new actor rig or custom face.
"""
import bpy as b,sys,hashlib,json
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
S=b.context.scene;O=S.objects;out=Path(sys.argv[-1]);assert S.frame_end==1180 and not out.exists()
r=O['Mom seated right hand original slipper'];m=next(q for q in r.children if q.type=='MESH');a=O['Mom Right Arm'];w=V((.5,0,-1.437));delta=V((.03,0,.24));rows=[];issues=[]
def st(f):S.frame_set(f);b.context.view_layer.update();return b.context.evaluated_depsgraph_get()
def mesh(o,d):
 e=o.evaluated_get(d);q=e.to_mesh()
 try:return [e.matrix_world@v.co for v in q.vertices],[tuple(p.vertices)for p in q.polygons]
 finally:e.to_mesh_clear()
for f in range(939,1012):
 d=st(f);loc=r.location.copy();r.location=loc+delta;r.keyframe_insert('location',frame=f);b.context.view_layer.update();d=b.context.evaluated_depsgraph_get();v,p=mesh(m,d);tree=BVHTree.FromPolygons(v,p);gap=tree.find_nearest(a.matrix_world@w)[3]
 if gap>.19:issues.append([f,'actual approved right shoe grip detached',gap])
 rows.append({'ordinal':f,'actual_palm_to_genuine_mesh_surface':gap,'source_mesh':m.name,'actual_world_pose_delta':tuple(delta)})
for fc in r.animation_data.action.fcurves:
 if fc.data_path=='location':
  for k in fc.keyframe_points:k.interpolation='LINEAR'
proof={'status':'native actual source-visible right shoe held just above original hand; actual new camera first-hit required separately','prior_native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'rows':rows,'issues':issues};out.with_suffix('.right-shoe.json').write_text(json.dumps(proof,indent=2)+'\n');print('Actual right source mesh grip',len(rows),len(issues),issues[:5],flush=True);assert not issues
S.frame_set(0);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True,relative_remap=False)
