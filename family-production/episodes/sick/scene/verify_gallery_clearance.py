"""Independent broad separation witness between every visible actor mesh and authentic moved hallway finishes, all runner poses. A positive disjoint AABB gap mathematically excludes an intersecting triangle."""
import bpy as b,sys,json,hashlib
from pathlib import Path
from mathutils import Vector
s=b.context.scene;J=Path(b.data.filepath).parent;d=b.context.evaluated_depsgraph_get();iv=json.loads((J/'inventory.json').read_text());wall=json.loads((J/'physical-gallery-recess.json').read_text());names=[n['object'] for v in iv['actors'].values() for n in v['parts']];walls=[s.objects[n] for n in wall['moved']];h=hashlib.sha256((J/'native.blend').read_bytes()).hexdigest();out=[]
def limits(ob):
 z=ob.evaluated_get(d);return [ (z.matrix_world@Vector(v)).y for v in z.bound_box ]
for f in range(103,135):
 s.frame_set(f);near=min(min(limits(w)) for w in walls);far=max((max(limits(s.objects[n])),n) for n in names if s.objects[n].type=='MESH' and not s.objects[n].evaluated_get(d).hide_render);out.append([f,near,far[0],near-far[0],far[1]])
 # Oriented local boxes are conservative. At corner extremes the worst real polygon is always no farther.
assert min(p[3] for p in out)>.05
(J/'physical-gallery-all-actors-verify.json').write_text(json.dumps(dict(native_sha256=h,test='positive depth separation excludes triangle intersections for all visible character meshes × all attached gallery finishes across each run frame; actual whole-native BVH still required',rows=out),indent=1))
print('PASS minimum conservative evaluated depth gap',min(p[3] for p in out))
