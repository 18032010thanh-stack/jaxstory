"""Whole S01 actual render-enabled body, collision-marked art and actor-to-actor volumes.
Actual world AABB broad-phase + evaluated triangle BVH narrow-phase. No renderer or automatic QA grade.
Preserve both active and hidden official evidence separately; this checks active physical story/dressing.
"""
import bpy as b,sys,json,collections,hashlib
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
S=b.context.scene;invpath,out=map(Path,sys.argv[-2:]);I=json.loads(invpath.read_text());A=I['actors']
assert S.frame_start==0 and S.frame_end==163
names={p['object']:role for role,row in A.items() for p in row['parts'] if S.objects[p['object']].type=='MESH'}
art={n:r for n,r in I['art'].items() if r['collision_check'] and S.objects[n].type=='MESH'}
def aabb(o,d):
 e=o.evaluated_get(d);v=[e.matrix_world@V(p) for p in e.bound_box];return ([min(x[k] for x in v) for k in range(3)],[max(x[k] for x in v) for k in range(3)])
def narrow(a,z):return all(a[0][i]<=z[1][i]+1e-7 and z[0][i]<=a[1][i]+1e-7 for i in range(3))
def tree(o,d):
 e=o.evaluated_get(d);m=e.to_mesh()
 try:return BVHTree.FromPolygons([e.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons])
 finally:e.to_mesh_clear()
def root(n):
 o=S.objects[n]
 while o.parent:o=o.parent
 return o.name
def ndc(name,d):
 e=S.objects[name].evaluated_get(d);p=world_to_camera_view(S,S.camera,e.matrix_world.translation)
 return [round(v,6) for v in p]
rootmap={n:root(n) for n in [*names,*art]}
events=collections.defaultdict(lambda:{'frames':[],'first_active_camera_anchors':None})
roles_visible={}
for f in range(164):
 S.frame_set(f);d=b.context.evaluated_depsgraph_get()
 ac=[n for n in names if not S.objects[n].evaluated_get(d).hide_render]
 ar=[n for n in art if not S.objects[n].evaluated_get(d).hide_render]
 roles_visible[str(f)]=sorted(set(names[n] for n in ac))
 ab={n:aabb(S.objects[n],d) for n in ac+ar};trees={}
 def chk(a,z,kind):
  if not narrow(ab[a],ab[z]):return
  for n in (a,z):
   if n not in trees:trees[n]=tree(S.objects[n],d)
  n=len(trees[a].overlap(trees[z]))
  if not n:return
  row=events[(kind,a,z)]
  row['frames'].append([f,n])
  if row['first_active_camera_anchors'] is None:
   row['first_active_camera_anchors']=[{'object':q,'ndc':ndc(q,d),'world_aabb':ab[q]} for q in (a,z)]
 for a in ac:
  for z in ar:chk(a,z,'actor_art')
 for i,a in enumerate(ac):
  for z in ac[i+1:]:
   if names[a]!=names[z]:chk(a,z,'different_actors')
 # Distinct prop/solid assemblies only. Self-assembly ribbon/carton contact recorded separately,
 # not automatically accepted across independent narrative props.
 # Exact AABB X sweep replaces quadratic disjoint-pair iteration. Canonical original inventory
 # ordering retained for each real candidate; narrow axis and triangle tests unchanged.
 order={n:i for i,n in enumerate(ar)}
 by_x=sorted(ar,key=lambda n:(ab[n][0][0],order[n]))
 for i,x in enumerate(by_x):
  hi=ab[x][1][0]
  for y in by_x[i+1:]:
   if ab[y][0][0]>hi+1e-7:break
   a,z=(x,y) if order[x]<order[y] else (y,x)
   if art[a]['category']!='prop' and art[z]['category']!='prop':continue
   chk(a,z,'same_prop_assembly' if rootmap[a]==rootmap[z] else 'distinct_prop_art')
rows=[{'kind':k,'actor_or_prop':a,'other':z,'roles':[names.get(a),names.get(z)],'root_assemblies':[rootmap[a],rootmap[z]],'frames':v['frames'],'first_active_camera_anchors':v['first_active_camera_anchors']} for (k,a,z),v in sorted(events.items())]
out.write_text(json.dumps({'status':'actual render-enabled evaluated native collision candidates only; no artistic/physical PASS','native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'ordinals':list(range(164)),'actual_active_roles':roles_visible,'pairs':rows},indent=2)+'\n')
print('Whole actual active geometry pair types:',collections.Counter(x['kind'] for x in rows))
for x in rows:
 if x['kind'] in ('actor_art','different_actors','distinct_prop_art'):
  ff=x['frames'];print(x['kind'],x['actor_or_prop'],x['other'],len(ff),ff[0],ff[-1],max(n for f,n in ff))
