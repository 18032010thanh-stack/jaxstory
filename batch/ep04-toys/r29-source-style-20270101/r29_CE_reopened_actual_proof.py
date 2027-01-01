"""Fresh actual loaded native C and E source cause/support/custody checks.
This is a numeric supplement, not a scene or rendered-motion approval.
"""
import bpy as b,hashlib,json,sys,time
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as PJ
S=b.context.scene;O=b.data.objects
root,legacy=map(Path,sys.argv[sys.argv.index('--')+1:])
def g(o):
 e=o.evaluated_get(b.context.evaluated_depsgraph_get());m=e.to_mesh()
 try:return [e.matrix_world@v.co for v in m.vertices],[tuple(p.vertices)for p in m.polygons]
 finally:e.to_mesh_clear()
def tv(o):return BVHTree.FromPolygons(*g(o))
def bounds(v):return tuple((min(p[i]for p in v),max(p[i]for p in v))for i in range(3))
def overlap(a,b):return all(x<d and c<y for (x,y),(c,d)in zip(a,b))
def live(o):
 e=o.evaluated_get(b.context.evaluated_depsgraph_get())
 while e:
  if e.hide_render:return False
  e=e.parent
 return True
def lowband(o,ground):
 v,_=g(o);z=min(x.z for x in v);gg=[]
 for p in v:
  if p.z>z+.032:continue
  h,_,__,___=ground.ray_cast(p+V((0,0,.30)),V((0,0,-1)),.80)
  if h is not None:gg.append(p.z-h.z)
 assert gg,o.name
 return min(gg)
def bbox(cam,o):
 e=o.evaluated_get(b.context.evaluated_depsgraph_get());v=[PJ(S,cam,e.matrix_world@V(x))for x in e.bound_box]
 return [min(p.x for p in v),max(p.x for p in v),min(p.y for p in v),max(p.y for p in v),min(p.z for p in v)]
start=time.monotonic()
ns={'__file__':str(legacy.resolve()),'__name__':'same_source_actual_uv'};sys.path[:0]=[str(legacy.resolve().parent)]
exec(compile(legacy.read_text().split('interval=sorted')[0],str(legacy),'exec'),ns)
H=O['R6 | Head'];B=O['BabySister | Head'];R=O['Redhead | Head'];T=O['P01 unique carry-size fire engine mesh 0'];P=O['First claim sign'];E=O['First gate sign']
stage=[o for o in S.objects if o.type in ('MESH','FONT') and o.name.startswith('R23 Lounge ')]
S.frame_set(45);ground=tv(O['R23 Lounge support matched rug'])
static=ns['BV']([x for x in ns['live'](stage,b.context.evaluated_depsgraph_get())if live(x)])
c=[];e=[];issues=[]
for f in [*range(45,92),*range(126,172)]:
 S.frame_set(f);b.context.view_layer.update();cam=S.camera;dad=O['DAD | R6'];dg=b.context.evaluated_depsgraph_get()
 active=[o for r in (dad,O['Redhead'],O['BabySister'])for o in r.children_recursive if o.type=='MESH'and live(o)]
 targets=[P] if f<=91 else [E,O['P01 unique carry-size fire engine']]
 part=[x for r in targets for x in r.children_recursive if x.type in ('MESH','FONT')and live(x)]
 hands={};cross=[]
 for o in part:
  v,p=g(o);bb=bounds(v);t=BVHTree.FromPolygons(v,p)
  for r in active:
   # exact evaluated world bounds only as broad phase
   q=r.evaluated_get(dg);box=bounds([q.matrix_world@V(z)for z in q.bound_box])
   if not overlap(bb,box):continue
   k=len(t.overlap(tv(r)))
   if not k:continue
   pair=(r.name,o.name)
   if f<=91 and r.name in ('Left Hand | sculpt','Right Hand | sculpt')and o.name==P.name+' lacquered placard':hands[r.name]=k
   elif f>=126 and pair in (('Left Hand | sculpt',E.name+' lacquered placard'),('Right Hand | sculpt',T.name)):hands[r.name]=k
   else:cross.append([*pair,k])
 feet={x:lowband(O[x],ground)for x in ('Left Leg | sculpt','Right Leg | sculpt')}
 if set(hands)!=set(('Left Hand | sculpt','Right Hand | sculpt'))or cross or not all(.005<=v<=.019 for v in feet.values()):issues.append([f,'ground or actual prop contact',hands,cross,feet])
 if f<=91:
  q=O[P.name+' lacquered placard'];parts={o.name:bbox(cam,o)for o in (q,H,B,R,T)}
  if not all(min(x[0],1-x[1],x[2],1-x[3],x[4])>=0 for k,x in parts.items()if k!=T.name):issues.append([f,'source role camera projected outside view',parts])
  toy=parts[T.name];width=parts[q.name][1]-parts[q.name][0]
  if not(width>.423 and min(toy[1],1)-max(toy[0],0)>.125 and min(toy[3],1)-max(toy[2],0)>.095):issues.append([f,'source claim or toy visible width',width,toy])
  liveobjs=[o for o in ns['live'](ns['dynamic'],dg)if live(o)]
  forest=(static,ns['BV'](list({o.name:o for o in liveobjs}.values())))
  eye=cam.matrix_world.translation;feat={}
  for k,(_,__,(loc,N,___))in ns['marks'][59]['features'].items():
   p=H.matrix_world@loc;r=p-eye;who,_,pt=ns['first'](forest,eye,r.normalized(),r.length+.025)
   feat[k]=who==H.name and pt is not None and (p-pt).length<.025
  if not all(feat.values()):issues.append([f,'real Dad source grin feature blocked',feat])
  c.append({'f':f,'source_ordinal':2*(f-1),'actual_support':feet,'actual_palm_contact':hands,'unexpected_active_body_contacts':cross,'source_claim_board_world_z':P.matrix_world.translation.z,'actual_visible_board_width':width,'actual_true_face':feat,'actual_projected_required_bounds':parts})
 else:
  e.append({'f':f,'source_ordinal':2*(f-1),'actual_support':feet,'actual_same_toy_and_sign_grips':hands,'unexpected_active_body_contacts':cross})
assert len(c)==47 and len(e)==46
if c[22]['source_claim_board_world_z']-c[0]['source_claim_board_world_z']<=.8:issues.append(['C source board rise still reversed'])
cuts={}
for f in (44,45,91,92,125,126,171,172,220,221):
 S.frame_set(f);cuts[str(f)]={'output_ordinal':f-1,'camera':S.camera.name,'source_frame':2*(f-1)}
assert cuts['44']['camera']!=cuts['45']['camera'] and cuts['91']['camera']!=cuts['92']['camera'] and cuts['125']['camera']!=cuts['126']['camera'] and cuts['171']['camera']!=cuts['172']['camera'] and cuts['220']['camera']!=cuts['221']['camera']
with Path(b.data.filepath).open('rb')as file:dig=hashlib.file_digest(file,'sha256').hexdigest()
d={'mode':'actual same-native reopened C/E physical supplemental source check; no raster or stage pass','native_sha256':dig,'C':c,'E':e,'source_cut_neighbors':cuts,'flags':issues,'seconds':round(time.monotonic()-start,3)}
(root/'source-style-CE-reopened-proof.json').write_text(json.dumps(d,indent=2,allow_nan=False)+'\n')
print('Actual source C/E re-opened checks',len(c),len(e),'flags',issues[:3],flush=True)
if issues:raise SystemExit(1)
