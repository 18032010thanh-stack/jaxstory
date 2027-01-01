"""R28 timing-aware native physical companion; preserves the complete R24 post-latch/prone checks.
Source output 119 = Blender frame120 actual clamp on floor; output120 = Blender frame121 first lift.
The earlier R24 proof incorrectly required parent palm contact during native112–119.
Those actual frames precede the corrected source pickup, are inspected (not omitted),
and require grounded stationary toy, both original feet on real rig support, and zero contact.
No render, stage approval or provenance claims.
Inherited exact source SHA256 311c9088b4b2799dc61ec51995168412466fd469956120c680f04a329754160e.
"""
import bpy as b,math,json,sys,itertools,hashlib
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
S=b.context.scene;O=b.data.objects;t=O['P01 unique carry-size fire engine'];P=O['Right Hand | sculpt'];T=O[t.name+' mesh 0']
def get(o):
 e=o.evaluated_get(b.context.evaluated_depsgraph_get());m=e.to_mesh()
 try:return [e.matrix_world@v.co for v in m.vertices],[tuple(x.vertices) for x in m.polygons]
 finally:e.to_mesh_clear()
def B(g):return BVHTree.FromPolygons(*g)
def bb(q):return [(min(v[k] for v in q),max(v[k] for v in q)) for k in range(3)]
def overlap(a,d):return all(x<q1 and q0<y for (x,y),(q0,q1) in zip(a,d))
def casting(inv,g):return B(([inv@z for z in g[0]],g[1]))
S.frame_set(144); inv=t.matrix_world.inverted();p,q=get(T);p=[inv@x for x in p];toy=B((p,q));a0=bb(p);corners=[V(x) for x in itertools.product(*a0)]
reqbody=['R6 | Head','Pal Hair | 63690008','Torso | sculpt','Right Arm | sculpt','Left Arm | sculpt','BabySister | Head','BabySister hair','Redhead | Head','Redhead hair','First gate sign lacquered placard']
prone=['R6 | Head','Pal Hair | 63690008','Torso | sculpt','Left Arm | sculpt','Right Arm | sculpt']; A={}
legs=[O['Left Leg | sculpt'],O['Right Leg | sculpt']];rug=O['R23 Lounge support matched rug']
ground=None
def grounded_sole(o,ground):
 vv,_=get(o);lowest=min(p.z for p in vv);d=[]
 for p in vv:
  if p.z>lowest+.048:continue
  hit,_,__,___=ground.ray_cast(p+V((0,0,.30)),V((0,0,-1)),.80)
  if hit is not None:d.append(p.z-hit.z)
 assert d,(o.name,'no real floor sample')
 return min(d)
for f in range(92,172):
 S.frame_set(f); inv=t.matrix_world.inverted(); w=[t.matrix_world@x for x in corners];wb=bb(w)
 g=get(P);pe=B(([inv@x for x in g[0]],g[1]));n=len(toy.overlap(pe))
 support=0
 if f>=126:
  c=sum(g[0],V())/len(g[0])
  for w2 in g[0]:
   if w2.z<c.z:continue
   p0,n0,f0,d=toy.find_nearest(inv@w2)
   if d is not None and d<.065 and n0.z<-.25:support+=1
 bad=[]
 for nam in reqbody+(['Left Leg | sculpt','Right Leg | sculpt'] if f<=125 else []):
  if O[nam].evaluated_get(b.context.evaluated_depsgraph_get()).hide_render:continue
  q=get(O[nam]);box=bb(q[0])
  if overlap(wb,box):
   z=len(toy.overlap(casting(inv,q)))
   if z:bad.append([nam,z])
 A[str(f)]={'same_palm_triangle_hits':n,'underside_vertex_contacts':support,
           'other_active_body_sign_contacts':bad,'toy_world_root':list(t.location),'actual_toy_sole_min_z':min(p.z for p in get(T)[0])}
 if f<=125:
  # The same visible real rug supports each original sole independently throughout source pickup.
  ground=B(get(rug))
  A[str(f)]['true_parent_sole_gaps']={o.name:grounded_sole(o,ground)for o in legs}
pr={}
for f in range(172,221):
 S.frame_set(f); inv=t.matrix_world.inverted(); r={}; 
 for n in prone:
  g=get(O[n]);r[n]={'sole_min_z':min(p.z for p in g[0]),'toy_tri_hit_count':len(toy.overlap(casting(inv,g)))}
 pr[str(f)]=r
flags=[]
# Preserve at least the entire previous old 60-frame coverage and add the full early pickup.
assert set(map(int,A))==set(range(92,172))
for f,q in A.items():
 k=int(f);n=q['same_palm_triangle_hits']
 if q['other_active_body_sign_contacts']:
  flags.append([k,'unexpected actor/sign contact with same toy',q])
 if k<=125:
  if not all(.005<=v<=.011 for v in q['true_parent_sole_gaps'].values()):
   flags.append([k,'both original parent soles must be grounded independently',q])
  if k<=120:
   p=q['toy_world_root']
   if abs(q['actual_toy_sole_min_z']-.053)>.001 or math.dist(p,[.64,2.58,.053])>.002:
    flags.append([k,'original toy moved or lifted ahead of the real source clamp',q])
  elif q['actual_toy_sole_min_z']<=.10 or q['actual_toy_sole_min_z']<=A[str(k-1)]['actual_toy_sole_min_z']:
   flags.append([k,'actual raised toy lacks continuous correctly timed lift',q])
 if k<=119:
  if n!=0:flags.append([k,'parent grasp begins before source output119',q])
 elif k<=125:
  if not 7<=n<=180:flags.append([k,'source clamp/actual lift lacks a plausible true palm grasp',q])
 else:
  # Unchanged R24 positive palm hit and underside ≥25 requirements in the actual E excuse cut.
  if n<1 or q['underside_vertex_contacts']<25:
   flags.append([k,'same toy reciprocal support not proven at its unchanged post-cut cue',q])
for f,q in pr.items():
 for o,v in q.items():
  if o in prone[:2] and (v['sole_min_z']<.065 or v['toy_tri_hit_count']):
   flags.append([int(f),o,'native neck or Pal touched floor/toy unexpectedly',v])
  elif o=='Torso | sculpt' and not .036<v['sole_min_z']<.052:
   flags.append([int(f),o,'original grounded belly lost',v])
  elif v['sole_min_z']<.035:
   flags.append([int(f),o,'ground intersection',v])
p=Path(sys.argv[sys.argv.index('--')+1]); d={'schema':1,'scope':'Physical and numerical derived from actual target native, not render or QA.',
 'native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),
 'right_hand_frames':A,'prone_native_frames':pr,'physical_flags':flags,
 'source_cut_interpretation':'Grounded stationary same actual toy through source238/output119 with true parent clamp on that last floor frame (native120), then first rise source240/output120 (native121), and continued true grasp until source248. Prior post-cut underhand support starts source250/native126; previous exact ≥25 underside checks unchanged.'}
p.write_text(json.dumps(d,indent=2)+'\n')
print('R24 true same palm, chassis underside and other body; active cervical head/Pal clearance:',len(A),len(pr),flags[:10],flush=True)
if flags:raise SystemExit(1)
