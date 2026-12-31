"""One-frame actual unowned Redhead right sleeve clearance; source next frame Mom has custody.
Preserve R22 every other pose/camera/asset and original rig. No rendering."""
import bpy as b,sys,json,math,itertools
from pathlib import Path
from mathutils import Vector as V,Matrix,Euler
from mathutils.bvhtree import BVHTree
S=b.context.scene;O=S.objects;out=Path(sys.argv[-1]).resolve();assert S.frame_end==1180 and not out.exists()
def st(f):S.frame_set(f);b.context.view_layer.update()
def pts(o,d):
 e=o.evaluated_get(d);m=e.to_mesh()
 try:return [e.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]
 finally:e.to_mesh_clear()
def tree(v,p):return BVHTree.FromPolygons(v,p),([min(x[i] for x in v) for i in range(3)],[max(x[i] for x in v) for i in range(3)])
def count(v,p,t):
 tr,(l,h)=tree(v,p);other,(a,z)=t
 return len(tr.overlap(other)) if all(l[i]<=z[i] and a[i]<=h[i] for i in range(3)) else 0
arm=O['Redhead Right Arm'];mesh=O['Redhead | Right Arm']
st(127);reference=tuple(arm.rotation_euler)
st(126);before=tuple(arm.rotation_euler);d=b.context.evaluated_depsgraph_get()
v,p=pts(mesh,d);inv=arm.matrix_world.inverted();vl=[inv@q for q in v];base=arm.matrix_world@arm.matrix_basis.inverted()
obs=[q for q in [*O['Mom'].children_recursive,*O['Blue exchange recipient gift'].children_recursive] if q.type=='MESH' and not q.hide_render]
obstacles={q.name:tree(*pts(q,d)) for q in obs}
prior={n:count(v,p,t) for n,t in obstacles.items()}
assert prior.get('Mom | Left Arm',0)>0,'Expected actual R22 one-frame sleeve intersection not reproduced'
def eval_pose(a):
 M=base@Matrix.LocRotScale(arm.location,Euler(a,'XYZ'),arm.scale);q=[M@x for x in vl]
 return {n:count(q,p,t) for n,t in obstacles.items()}
choices=[reference]
for a,z,c in itertools.product((0,-5,5,-10,10,-20,20,-35,35),(0,-5,5,-10,10,-20,20,-35,35),(0,-5,5,-10,10,-20,20,-35,35)):
 choices.append(tuple(reference[i]+math.radians(v) for i,v in enumerate((a,z,c))))
choices.sort(key=lambda q:sum(math.atan2(math.sin(q[i]-reference[i]),math.cos(q[i]-reference[i]))**2 for i in range(3)))
selected=None
for pose in choices:
 if not any(eval_pose(pose).values()):selected=pose;break
if selected is None:raise RuntimeError('No actual collision-free free-sleeve withdrawal found; HOLD')
arm.rotation_euler=selected;arm.keyframe_insert('rotation_euler',frame=126);b.context.view_layer.update()
d=b.context.evaluated_depsgraph_get();vv,pp=pts(mesh,d)
actual={q.name:count(vv,pp,tree(*pts(q,d))) for q in obs}
assert not any(actual.values()),actual
S.frame_set(0);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
out.with_suffix('.single-clearance.json').write_text(json.dumps({'scope':'one actual unowned Redhead right sleeve source release ordinal126; next full actual164 independent physical QA required','prior_actual_intersection_counts':prior,'after_actual_intersection_counts':actual,'reference_clear_next_frame':127,'selected_rotation_deg':[round(math.degrees(x),5) for x in selected],'old_rotation_deg':[round(math.degrees(x),5) for x in before]},indent=2)+'\n')
print('Actual source release f126 sleeve overlap',prior['Mom | Left Arm'],'->',actual['Mom | Left Arm'],'all actual Mom/gift obstacles zero')
