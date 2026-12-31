"""Native physical companion to R24 true feature proof; no render or art QA."""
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
for f in range(112,172):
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
 for nam in reqbody:
  if O[nam].evaluated_get(b.context.evaluated_depsgraph_get()).hide_render:continue
  q=get(O[nam]);box=bb(q[0])
  if overlap(wb,box):
   z=len(toy.overlap(casting(inv,q)))
   if z:bad.append([nam,z])
 A[str(f)]={'same_palm_triangle_hits':n,'underside_vertex_contacts':support,
           'other_active_body_sign_contacts':bad,'toy_world_root':list(t.location)}
pr={}
for f in range(172,221):
 S.frame_set(f); inv=t.matrix_world.inverted(); r={}; 
 for n in prone:
  g=get(O[n]);r[n]={'sole_min_z':min(p.z for p in g[0]),'toy_tri_hit_count':len(toy.overlap(casting(inv,g)))}
 pr[str(f)]=r
flags=[]
for f,q in A.items():
 k=int(f)
 if q['same_palm_triangle_hits']<1 or q['other_active_body_sign_contacts'] or (k>=126 and q['underside_vertex_contacts']<25):
  flags.append([k,'same toy reciprocal support not proven',q])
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
 'source_cut_interpretation':'Actual source ord248 has the same toy exiting high above reach, ord250 introduces the wide excuse sign/location motif. No generated prop translation across an individual shot, the prior lift keys remain exactly; a newly motivated underhand support belongs only to this explicit cut.'}
p.write_text(json.dumps(d,indent=2)+'\n')
print('R24 true same palm, chassis underside and other body; active cervical head/Pal clearance:',len(A),len(pr),flags[:10],flush=True)
if flags:raise SystemExit(1)
