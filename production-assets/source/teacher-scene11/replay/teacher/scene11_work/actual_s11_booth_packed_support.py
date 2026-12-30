"""Read-only actual same-revision Principal seating and unchanged source booth. No staging assumptions."""
from pathlib import Path
import sys,bpy as b,json,hashlib
from mathutils import Vector as V
D=Path(__file__).resolve().parent;T=D.parent;sys.path[:0]=[str(T),str(T/'scene01_work')]
from sh01_solid_guard import Solid
from misc_preflight import verify_saved
from use_cast_c6 import audit
O=D/sys.argv[sys.argv.index('--')+1];rig=json.loads((T.parent/'repo/assets/cast/jax/avatar.json').read_text())['parts']
def openp(p):b.ops.wm.open_mainfile(filepath=str(p),use_scripts=False);b.context.view_layer.update();return b.context.scene
def mat(o):return [list(v) for v in o.matrix_world]
def shape(o):return hashlib.sha256(repr((tuple(tuple(v.co) for v in o.data.vertices),tuple(tuple(p.vertices) for p in o.data.polygons))).encode()).hexdigest()
def group():
 G=b.data.objects['S02 and S11 Westview same announcement booth geometry'];return {o.name:(mat(o),shape(o)) for o in G.children_recursive if o.type=='MESH'}
def rect(x0,x1,y0,y1,N=41):return [(x0+(x1-x0)*(i+.5)/N,y0+(y1-y0)*(j+.5)/N) for i in range(N) for j in range(N)]
def surface_ray(body,support,xy):
 out=[]
 for x,y in xy:
  p,n,*_=body.tree.ray_cast(V((x,y,-.20)),V((0,0,1)),12)
  if p is None:continue
  q,nn,*_=support.tree.ray_cast(V((x,y,8.5)),V((0,0,-1)),10)
  if q is not None and nn.z>.30:out.append(float(p.z-q.z))
 return out
def metric(g):
 assert g
 return {'actual_rays':len(g),'actual_min_gap_m':min(g),'actual_max_gap_m':max(g),'actual_rays_near_012m':sum(-1e-5<=v<=.012 for v in g)}
def sole_xy(ob):
 raw=[v.co for v in ob.data.vertices];z=min(v.z for v in raw);xs=[p.x for p in raw if abs(p.z-z)<.001];ys=[p.y for p in raw if abs(p.z-z)<.001];pp=[ob.matrix_world@V((x,y,z)) for x,y in rect(min(xs),max(xs),min(ys),max(ys))];return [(q.x,q.y) for q in pp],sum(pp,V())/len(pp)
def bbox_ground(ob,floor):
 a=Solid(ob,ev=True);x0,x1=a.b[0];y0,y1=a.b[1];return metric(surface_ray(a,floor,rect(x0,x1,y0,y1,21)))
S=openp(T/'scene02_work/scene02_r8/snapshots/S02_Booth_0240.blend');oldset=group();floor_names=[n for n in oldset if 'floor' in n.lower() or 'carpet' in n.lower()]
assert floor_names,floor_names
S=openp(T/'scene07_work/scene07_r4/snapshots/S07_Office_1517.blend');prev=b.data.objects['Principal'];prior_scale=list(prev.scale);prior_local={n:[list(q) for q in b.data.objects['Principal | '+n].matrix_local] for n in ('Torso','Left Leg','Right Leg')};old_coffee={n:(b.data.objects[n].parent.name,[list(q) for q in b.data.objects[n].matrix_local],{o.name:shape(o) for o in b.data.objects[n].children_recursive if o.type=='MESH'}) for n in ('Coffee chest splash stains remain attached to genuine torso','Actual coffee mouth drip attached to original head')}
rows=[];base=None;feet0={}
for key in sorted((O/'snapshots').glob('S11_Booth_*.blend')):
 f=int(key.stem[-4:]);S=openp(key);cur=group();assert all(cur[n]==q for n,q in oldset.items()),[n for n,q in oldset.items() if cur[n]!=q]
 root=b.data.objects['Principal'];assert root['cast_id']=='TCH-PRINCIPAL' and root['immutable_look_sha256']==audit['Principal']['immutable_look_sha256'] and list(root.scale)==prior_scale
 for k,r in rig.items():
  ob=b.data.objects['Principal | '+k];xyz=lambda q:V((q[0],q[2],q[1]));assert ob.parent.parent==root and (ob.parent.location-xyz(r['pivot'])).length<1e-6 and len(ob.data.vertices)==len(r['verts']);assert [tuple(v.vertices) for v in ob.data.polygons]==[tuple(ff[::-1]) for ff in r['faces']];assert max((v.co-xyz(q)).length for v,q in zip(ob.data.vertices,r['verts']))<1e-6
 local_deltas={n:max(abs(x-y) for a,z in zip(b.data.objects['Principal | '+n].matrix_local,r) for x,y in zip(a,z)) for n,r in prior_local.items()};assert max(local_deltas.values())<3e-6,local_deltas
 for n,data in old_coffee.items():
  a=b.data.objects[n];assert a.parent.name==data[0] and max(abs(x-y) for r,s in zip(a.matrix_local,data[1]) for x,y in zip(r,s))<2e-6 and {o.name:shape(o) for o in a.children_recursive if o.type=='MESH'}==data[2]
 assert not any('PROP-TCH-COFFEE-01' in o.name for o in S.objects) and not len(b.data.libraries)
 assert verify_saved()
 seat=Solid(b.data.objects['Booth Principal supported upholstered seat'],ev=True);torso=Solid(b.data.objects['Principal | Torso'])
 g=metric(surface_ray(torso,seat,rect(seat.b[0][0]+.025,seat.b[0][1]-.025,seat.b[1][0]+.025,seat.b[1][1]-.025)))
 assert g['actual_rays_near_012m']>1500 and g['actual_min_gap_m']>=-.0001,(f,g)
 feet={}
 for k in ('Left Leg','Right Leg'):
  ob=b.data.objects['Principal | '+k];pad=Solid(b.data.objects['Booth Principal seated sole support '+k],ev=True);pts,c=sole_xy(ob)
  m=metric(surface_ray(Solid(ob),pad,pts));m['actual_world_sole_center']=list(c);old=feet0.setdefault(k,c.copy());m['actual_stationary_sole_drift']=(c-old).length
  assert m['actual_rays_near_012m']>1500 and m['actual_min_gap_m']>=-.0001 and m['actual_stationary_sole_drift']<1e-6,(f,k,m)
  feet[k]=m
 # Independently evaluate true chair supports and sole-wedge foundation on original actual booth ground.
 chair=b.data.objects['S11 physically supported black Principal booth chair'];actual_ground=[]
 for n in floor_names:
  q=Solid(b.data.objects[n],ev=True)
  if q.b[2][1]<.15:actual_ground.append(q)
 assert actual_ground
 foundations={}
 for o in chair.children:
  if o.type!='MESH' or not any(t in o.name for t in ('support block','support leg','rear support post')):continue
  opt=[]
  for q in actual_ground:
   try:opt.append((q.name,bbox_ground(o,q)))
   except AssertionError:pass
  assert opt,(o.name,[q.name for q in actual_ground]);n,m=min(opt,key=lambda r:abs(r[1]['actual_min_gap_m']))
  assert abs(m['actual_min_gap_m'])<.03,(o.name,n,m)
  foundations[o.name]={'actual_original_ground':n,**m}
 assert len(foundations)==6,(len(foundations),foundations)
 led=b.data.objects['ON AIR red lens'];color=list(led.active_material.diffuse_color);assert color[0]>.9 and color[1]<.05
 spark=b.data.objects['Original scalp star glint effect'];glint_gap=None
 if not spark.hide_render:
  hd=Solid(b.data.objects['Principal | Head']);glint_gap=hd.tree.find_nearest(spark.matrix_world.translation,.25)[3];assert glint_gap is not None and glint_gap<.10
 rows.append({'f':f,'immutable_original_booth_fixed_mesh_count':len(oldset),'new_physically_supported_booth_chair_meshes':len(cur)-len(oldset),'original_C6_principal_6_parts_exact':True,'same_original_prior_lower_local_pose_and_scale':True,'true_actual_seat_hip':g,'true_actual_stationary_foot_support':feet,'real_grounded_chair_foundations':foundations,'original_ON_AIR_red':color,'same_original_coffee_aftertaste_stain_and_absent_mug':True,'actual_scalp_glint_support_gap_m':glint_gap})
 print('Actual packed prior booth same original principal and true support',f,flush=True)
assert len(rows)==6
(O/'actual_S11_booth_packed_support_and_continuity.json').write_text(json.dumps(rows,indent=2))
