"""Actual evaluated BVH for active actor volumes and principal physical story assets; not an automatic PASS."""
import bpy as b,sys,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
S=b.context.scene
out=Path(sys.argv[-1])
A=['Redhead','Mom','Brother','Grandma','DAD | R6','stranger','neighborA','neighborB','neighborC']
K=('Family wrapping table top','Family wrapping table leg','Porch post','Cobalt porch door leaf','Closet matching folding door','Closet visible shelf','Lounge sofa cream two seat','Wrapped Dad front','Wrapped Dad left','Wrapped Dad right','Wrapped Dad back')
frames=[0,8,16,17,36,37,49,61,86,90,102,130,164,178,191,205,229,231,246,264,265,281,298,314,324,333,340,347,353,364,391,418,428,455,511,555,586,625,643,678,690,693,711,726,732,739,765,811,832,867,922,946,1032,1058,1083,1104,1149]
def tree(ob,d):
 e=ob.evaluated_get(d)
 mesh=e.to_mesh()
 if not mesh:raise ValueError(ob.name)
 try:
  pts=[e.matrix_world@v.co for v in mesh.vertices]
  lo=[min(v[i] for v in pts) for i in range(3)];hi=[max(v[i] for v in pts) for i in range(3)]
  return (BVHTree.FromPolygons(pts,[tuple(p.vertices) for p in mesh.polygons]),(lo,hi))
 finally:e.to_mesh_clear()
if S.frame_end!=1180:raise ValueError("Expected entire 1181 output ordinals")
frames=list(range(164,1181))
rows=[]
for f in frames:
 S.frame_set(f);d=b.context.evaluated_depsgraph_get()
 art=[(o,tree(o,d)) for o in S.objects if o.type=='MESH' and not o.hide_render and any(o.name.startswith(x) for x in K)]
 for r in A:
  root=S.objects[r]
  if root.hide_render:continue
  for ob in root.children_recursive:
   if ob.type!='MESH' or ob.hide_render:continue
   if not any(s in ob.name.lower() for s in ('head','torso','leg','arm','hand','sculpt')):continue
   tr,(lo,hi)=tree(ob,d)
   for a,(tv,(vlow,vhi)) in art:
    if any(lo[i]>=vhi[i] or hi[i]<=vlow[i] for i in range(3)):continue
    hit=tr.overlap(tv)
    if hit:rows.append([f,ob.name,a.name,len(hit)])
out.write_text(json.dumps({'status':'native evaluated material collision candidates, no visual PASS','frames':frames,'candidate_intersections':rows},indent=2)+'\n')
print('sampled active-geometry flags:',len(rows),len(frames),'frames')
for x in rows[:45]:print(x)
