"""Actual grounded outer wrapping roll tangent/table contact each integer ordinal; no render."""
import bpy as b,sys,json,hashlib
from pathlib import Path
from mathutils.bvhtree import BVHTree
S=b.context.scene;O=S.objects;out=Path(sys.argv[-1]);U=2.6
assert S.frame_start==0 and S.frame_end==163
def points(o,d):
 e=o.evaluated_get(d);m=e.to_mesh()
 try:return [e.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]
 finally:e.to_mesh_clear()
rows=[];issues=[]
for f in range(164):
 S.frame_set(f);d=b.context.evaluated_depsgraph_get();A=O['Family wrapping table top'];B=O['Cream patterned outer gift wrapping roll']
 a,pa=points(A,d);z,pz=points(B,d);gap=(min(x.z for x in z)-max(x.z for x in a))/U
 footprint=all(min(x[i] for x in z)>=min(x[i] for x in a)-.003*U and max(x[i] for x in z)<=max(x[i] for x in a)+.003*U for i in (0,1))
 n=len(BVHTree.FromPolygons(a,pa).overlap(BVHTree.FromPolygons(z,pz)))
 rows.append({'ordinal':f,'actual_support_gap_m':gap,'footprint_on_table':footprint,'actual_bvh_tangent_pairs':n,'visible':not A.hide_render and not B.hide_render})
 if not (-.001<=gap<=.006) or not footprint or A.hide_render or B.hide_render:issues.append([f,'not actual supported roll tangent',gap,footprint])
out.write_text(json.dumps({'status':'actual roll/table support context only, independent physical QA required','native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'ordinals':list(range(164)),'issues':issues,'rows':rows},indent=2)+'\n')
print('Actual roll/table all164 tangent support:',len(issues),'issues',min(x['actual_support_gap_m'] for x in rows),max(x['actual_support_gap_m'] for x in rows))
