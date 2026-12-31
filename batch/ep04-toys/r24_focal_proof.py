"""Exact currently rendered-or-not native focal UV, unblocked room light and palm support.
No evaluation here substitutes for the two actual GH appearance witnesses.
"""
import bpy as b,json,sys,time,math,hashlib,itertools
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as PJ
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from r24_tight_light import R25_WATTS
start=time.monotonic()
S=b.context.scene;O=b.data.objects
H=O['R6 | Head'];troot=O['P01 unique carry-size fire engine'];truck=O[troot.name+' mesh 0'];palm=O['Right Hand | sculpt'];sign=O['First gate sign lacquered placard']
cast=[O[x] for x in ('DAD | R6','BabySister','Redhead')]
stage=[O['SET Entry and stairless hall'],*O['SET Entry and stairless hall'].children_recursive]
def walk(o):return [o,*o.children_recursive]
dynamic=sum([walk(o) for o in [*cast,troot,O['First gate sign'],O['First claim sign']]],[])
def live(os,g):
 for o in os:
  p=o.evaluated_get(g)
  if o.type in ('MESH','FONT') and not p.hide_render:yield p
def geo(o):
 m=o.to_mesh()
 try:return [o.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]
 finally:o.to_mesh_clear()
class BV:
 def __init__(self,os):
  pts=[];tris=[];keys=[]
  for o in os:
   v,t=geo(o);k=len(pts);pts+=v;tris.extend(tuple(i+k for i in face) for face in t);keys.extend([o.name]*len(t))
  self.tree=BVHTree.FromPolygons(pts,tris,all_triangles=False);self.keys=keys
 def first(self,point,v,maxdist):
  hit,normal,k,q=self.tree.ray_cast(point,v,maxdist)
  return (self.keys[k],q,hit) if k is not None else ('VOID',99999.,None)
def first(forest,p,v,x=130):return min((tree.first(p,v,x) for tree in forest),key=lambda q:q[1])
def bbox(v):
 return [(min(p[i] for p in v),max(p[i] for p in v)) for i in range(3)]
def framebounds(c,o):
 return bbox([PJ(S,c,o.matrix_world@V(x)) for x in o.bound_box])
def inframe(bounds):
 return min(bounds[0][0],1-bounds[0][1],bounds[1][0],1-bounds[1][1])>0
def uvcoords(a,b,c,p):
 x,y,z=b-a,c-a,p-a;n=x.x*y.y-x.y*y.x
 if abs(n)<1e-12:return None
 u=(z.x*y.y-z.y*y.x)/n;v=(x.x*z.y-x.y*z.x)/n;w=1-u-v
 return (w,u,v) if min(w,u,v)>-1e-8 else None
# These coordinates are feature-specific alpha samples of actual official Misc bitmaps (role texture proven separately).
S.frame_set(144); e=H.evaluated_get(b.context.evaluated_depsgraph_get()); m=e.to_mesh();m.calc_loop_triangles();uv=m.uv_layers.active.data
raw_marks={59:{'left_eye':(151,123),'right_eye':(262,128),'teeth':(209,281)},
           39:{'left_eye':(144,103),'right_eye':(265,99),'mouth':(212,330)}}
marks={}
for id,rows in raw_marks.items():
 n=next(n for n in H.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE' and n.label=='Verified original Misc '+str(id))
 assert n.image and n.image.packed_file and not n.inputs['Vector'].links
 w,h=n.image.size
 pkbytes=bytes(n.image.packed_file.data); raw=n.image.pixels
 imgs={}
 for label,(x,y) in rows.items():
  valid=[];u=x/420; v=1-y/420
  for a,z in itertools.product(range(-6,7),repeat=2):
   q=(u+a/420,v+z/420); ix=min(w-1,max(0,int(q[0]*w))); iy=min(h-1,max(0,int(q[1]*h)))
   r,g,B,al=raw[(iy*w+ix)*4:(iy*w+ix)*4+4]
   if al<.75 or (min(r,g,B)<.6 if label=='teeth' else max(r,g,B)>.2):continue
   valid.append((a*a+z*z,V(q),[round(k,5) for k in (r,g,B,al)]))
  assert valid,(id,label,'No actual matched official facial ink')
  _,u,col=min(valid,key=lambda k:k[0]); p=[]
  for tri in m.loop_triangles:
   coeff=uvcoords(*(uv[i].uv for i in tri.loops),u)
   if coeff is None:continue
   l=sum((m.vertices[v].co*w for w,v in zip(coeff,tri.vertices)),V());p.append((l,tri.normal.copy(),tri.polygon_index))
  assert len(p)==1,(id,label,len(p))
  imgs[label]=(u,col,p[0])
 marks[id]={'atlas_sha256':hashlib.sha256(pkbytes).hexdigest(),'features':imgs}
e.to_mesh_clear()
static={}; obs={}; flags=[]
def light_samples(lo,point,norm,scene_tree):
 if lo.data.energy<=0 or lo.type!='LIGHT' or lo.data.type!='AREA':return []
 w=lo.matrix_world; q=w.to_quaternion();x=q@V((1,0,0));y=q@V((0,1,0));sc=lo.data.size
 lanes=[]
 for a,z in [(0,0),(.23,0),(-.23,0),(0,.23),(0,-.23)]:
  L=w.translation+x*(a*sc)+y*(z*sc); d=L-point
  n=d.normalized(); cosine=norm.dot(n)
  if cosine<.14:continue
  p=point+norm*.012; who,dis,h=first(scene_tree,p,(L-p).normalized(),.994*(L-p).length)
  if who=='VOID':
   lanes.append({'incidence_dot':round(cosine,5),'dist':round(d.length,5),'clear_from_real_face_feature':True,'energy_W':round(lo.data.energy,3)})
 return lanes
interval=sorted(set([126,137,144,155,171,*range(172,221)]))
for f in interval:
 S.frame_set(f);dg=b.context.evaluated_depsgraph_get();c=S.camera;origin=c.matrix_world.translation
 physical=tuple(live(stage,dg));stage_k=tuple(x.name for x in physical)
 if stage_k not in static:static[stage_k]=BV(physical)
 forest=(static[stage_k],BV(live(dynamic,dg)))
 h=H.evaluated_get(dg);q=h.matrix_world.to_quaternion()
 id=39 if f<=171 else 59
 for room in ('lounge','hall'):
  if room==('lounge' if f<=171 else 'hall'):
   lights=[o.evaluated_get(dg) for o in O if o.type=='LIGHT' and o.name.startswith('R24 '+room)]
   break
 energies={light.name:float(light.data.energy) for light in lights}
 expected={k:v for k,v in R25_WATTS.items() if k.startswith('R24 '+('lounge' if f<=171 else 'hall'))}
 if energies!=expected:
  flags.append([f,'exact R25 calibrated practical energy',energies,expected])
 line={}
 for lab,(uv,ink,(loc,N,pol)) in marks[id]['features'].items():
  pt=h.matrix_world@loc; n=q@N; p=origin-pt; aim=n.dot(p.normalized())
  seen,dist,v=first(forest,origin,(pt-origin).normalized(),(pt-origin).length+.045)
  vis=seen==H.name and v is not None and (v-pt).length<.045
  q0=PJ(S,c,pt)
  illum={l.name:light_samples(l,pt,n,forest) for l in lights};count=sum(len(x) for x in illum.values())
  line[lab]={'texture_uv':list(uv),'actual_atlas_ink_RGBA':ink,'actual_world_facial_polygon':pol,'project':list(q0),'front_dot':round(aim,5),
             'actual_feature_ray_first_hit':seen,'visible_correct_facial_point':vis,'clear_incident_light_samples':count,'active_below_ceiling_lights':illum}
  if f in (144,197) and not (vis and aim>.29 and count>0 and min(q0.x,q0.y,1-q0.x,1-q0.y)>.025):
   flags.append([f,'actual UV/room light hard focal gate',lab,seen,round(aim,3),count])
 if f>=172:
  def legible(x):return x['visible_correct_facial_point'] and x['front_dot']>.25 and x['clear_incident_light_samples']>=1
  if not legible(line['teeth']) or not (legible(line['left_eye']) or legible(line['right_eye'])):
   flags.append([f,'whole-prone real smile or both eyelids obscured'])
 x={'source_output_ordinal':f-1,'actual_source_ordinal':2*(f-1),'resolved_official_id':id,'official_atlas_sha256':marks[id]['atlas_sha256'],'true_features':line,'active_room_energies_watts':energies}
 bounds=framebounds(c,sign.evaluated_get(dg)); tv=framebounds(c,truck.evaluated_get(dg))
 if f<=171:
  poll=palm.evaluated_get(dg);v,_=geo(poll);ctr=sum(v,V())/len(v);pix=PJ(S,c,ctr)
  frac=(pix.x-tv[0][0])/(tv[0][1]-tv[0][0])
  x['visible_support_projection']={'palm_centre_in_truck_width_fraction':frac,'toy_full_bounds':tv,'sign_full_bounds':bounds,
                                  'sign_width_fraction':bounds[0][1]-bounds[0][0]}
  if f==144 and not(.25<=frac<=.75 and inframe(tv) and inframe(bounds) and bounds[0][1]-bounds[0][0]>=.37):
   flags.append([f,'visible support/sign hierarchy gate',x['visible_support_projection']])
 obs[str(f)]=x
p=Path(sys.argv[sys.argv.index('--')+1]);r={'schema':1,'native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),
 'mode':'actual exact expression UV geometry and unobstructed room lighting proxy, no raster or visual approval',
 'rows':obs,'hard_failures':flags,'elapsed_seconds':round(time.monotonic()-start,3)}
p.write_text(json.dumps(r,indent=2)+'\n')
print('actual R24 focal features',[(k,[(x,v['visible_correct_facial_point'],v['front_dot'],v['clear_incident_light_samples']) for x,v in obs[k]['true_features'].items()]) for k in ['144','197']],flush=True)
print('R24 UV/photon path failures',flags,'elapsed',r['elapsed_seconds'],flush=True)
if flags:raise SystemExit(1)
