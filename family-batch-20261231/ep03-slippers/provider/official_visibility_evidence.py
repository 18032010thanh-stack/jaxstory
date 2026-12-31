"""Reopen exact provider native after official actual collector. Report actual visibility for every
official pair and corroborate every render-enabled candidate by actual evaluated BVH. No auto grade."""
import bpy as b,sys,json,hashlib,collections
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as view
P,inv,out=map(Path,sys.argv[-3:]);x=json.loads(P.read_text());I=json.loads(inv.read_text());S=b.context.scene
assert S.frame_start==0 and S.frame_end==163 and x['frame_range']==[0,163]
assert x['native_sha256']==hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest()
roles={p['object']:a for a,z in I['actors'].items() for p in z['parts']}
def root(o):
 while o.parent:o=o.parent
 return o.name
def tree(o,d):
 e=o.evaluated_get(d);m=e.to_mesh()
 try:return BVHTree.FromPolygons([e.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons])
 finally:e.to_mesh_clear()
def fr(o):
 pts=[view(S,S.camera,o.matrix_world@V(p)) for p in o.bound_box]
 valid=[p for p in pts if p.z>0]
 if not valid:return False,None
 x0,y0,x1,y1=min(p.x for p in valid),min(p.y for p in valid),max(p.x for p in valid),max(p.y for p in valid)
 return x0<1 and y0<1 and x1>0 and y1>0,[round(q,6) for q in (x0,y0,x1,y1)]
pairs=collections.defaultdict(lambda:{'active':[],'hidden':[],'both_intersect_camera_frustum':[],'active_count_disagreements':[],'first_active_anchors':None})
events=0
for f in range(164):
 S.frame_set(f);d=b.context.evaluated_depsgraph_get();trees={}
 for a,z,count in x['diagnostics'][str(f)]['intersection_candidates']:
  events+=1;row=pairs[(a,z)];o=S.objects[a].evaluated_get(d);m=S.objects[z].evaluated_get(d)
  if o.hide_render or m.hide_render:
   row['hidden'].append([f,count,bool(o.hide_render),bool(m.hide_render)]);continue
  row['active'].append([f,count])
  A,bb=fr(o);B,cb=fr(m)
  if A and B:row['both_intersect_camera_frustum'].append(f)
  if row['first_active_anchors'] is None:row['first_active_anchors']=[{'name':a,'projected_bbox':bb},{'name':z,'projected_bbox':cb}]
  for n in (a,z):
   if n not in trees:trees[n]=tree(S.objects[n],d)
  c=len(trees[a].overlap(trees[z]))
  if c!=count:row['active_count_disagreements'].append([f,count,c])
data={'status':'same exact actual loaded native every official candidate render visibility, all actual active pairs same-run BVH counts; no physical PASS','native_sha256':x['native_sha256'],'official_snapshot_sha256':hashlib.sha256(P.read_bytes()).hexdigest(),'ordinals':list(range(164)),'official_candidate_events':events,'pairs':[{'a':a,'b':z,'roles':[roles.get(a),roles.get(z)],'root_assemblies':[root(S.objects[a]),root(S.objects[z])],**v} for (a,z),v in sorted(pairs.items())]}
assert events==sum(len(z['active'])+len(z['hidden']) for z in data['pairs'])
out.write_text(json.dumps(data,indent=2)+'\n')
print('Exact same native official pair visibility:',events,'events',len(pairs),'pair types',sum(bool(q['active']) for q in data['pairs']),'active types',sum(len(q['active_count_disagreements']) for q in data['pairs']),'active local same-runtime BVH count diffs')
