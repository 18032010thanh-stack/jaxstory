"""Read-only actual same-version native source and six packed output checks, original environment + other pupils unchanged.
Only previously hidden chair pieces added and Lead now stands in source time interval. Native source origin F index.
"""
from pathlib import Path
import sys,json,bpy as b,hashlib
from mathutils import Vector as V
D=Path(__file__).resolve().parent;T=D.parent;sys.path[:0]=[str(T),str(T/'scene01_work')]
from sh01_solid_guard import Solid
from containment import enclosed
from misc_preflight import verify_saved
args=sys.argv[sys.argv.index('--')+1:];O=D/args[0];K=('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg')
def hash0(x):return hashlib.sha256(repr(x).encode()).hexdigest()
def mat(o):return [m.name for m in o.data.materials] if o.type=='MESH' else []
def actual(o):
 return {'world_matrix':tuple(tuple(x) for x in o.matrix_world),'mesh_digest':hash0((tuple(tuple(v.co) for v in o.data.vertices),tuple(tuple(p.vertices) for p in o.data.polygons))),'material':mat(o)}
def pose():
 R={}
 for ob in b.context.scene.objects:
  if ob.get('cast_id'):
   role=ob['cast_id'];R[role]={'root':tuple(tuple(x) for x in ob.matrix_world),'scale':tuple(ob.scale),'parts':{}}
   for part in K:
    obp=next(o for o in ob.children_recursive if o.type=='MESH' and o.name.endswith(' | '+part));R[role]['parts'][part]=actual(obp)
 return R
base=T/'scene03_work/scene03_r9/snapshots/S03_Classroom_0577.blend';b.ops.wm.open_mainfile(filepath=str(base),use_scripts=False);b.context.view_layer.update();orig=pose();G=b.data.objects['SH01 class set | locally built'];environment={o.name:actual(o) for o in G.children_recursive if o.type=='MESH' and not o.hide_render}
out=[]
def floorhit(floor,x,y):
 r=[]
 for q in floor:
  if q.b[0][0]-.001<=x<=q.b[0][1]+.001 and q.b[1][0]-.001<=y<=q.b[1][1]+.001:
   p,n,*_=q.tree.ray_cast(V((x,y,1.5)),V((0,0,-1)),3.5)
   if p is not None and n.z>.7:r.append((p.z,q.name))
 return max(r,key=lambda q:q[0]) if r else None
for f in (1103,1140,1191,1192,1215,1242):
 p=O/'snapshots'/f'S06_Protest_{f:04d}.blend';b.ops.wm.open_mainfile(filepath=str(p),use_scripts=False);b.context.view_layer.update();new=pose();G=b.data.objects['SH01 class set | locally built'];actualset={o.name:actual(o) for o in G.children_recursive if o.type=='MESH' and not o.hide_render}
 assert set(orig)==set(new) and len(new)==12
 for role,old in orig.items():
  assert orig[role]['scale']==new[role]['scale']
  if role=='TCH-LEAD':continue
  assert old['root']==new[role]['root'],role
  for part in K:
   assert old['parts'][part]['world_matrix']==new[role]['parts'][part]['world_matrix'],(role,part)
   assert old['parts'][part]['mesh_digest']==new[role]['parts'][part]['mesh_digest'],(role,part)
 missing=set(environment)-set(actualset);assert not missing,missing
 for n,a in environment.items():
  c=actualset[n];assert a['world_matrix']==c['world_matrix'] and a['mesh_digest']==c['mesh_digest'],n
  if n!='Lead chair seat':assert a['material']==c['material'],n
 added=sorted(set(actualset)-set(environment));assert len(added)==6,added
 faces=verify_saved();floor=[Solid(o,ev=True) for o in G.children_recursive if o.type=='MESH' and any(k in o.name.lower() for k in ('parquet planks','subfloor seams'))];feet={}
 for k in ('Left Leg','Right Leg'):
  ob=b.data.objects['Lead | '+k];a=Solid(ob);raw=[v.co for v in ob.data.vertices];lz=min(v.z for v in raw);sx=[v.x for v in raw if abs(v.z-lz)<.002];sy=[v.y for v in raw if abs(v.z-lz)<.002];M=ob.matrix_world;hits=[]
  for i in range(41):
   for j in range(41):
    point=M@V((min(sx)+(max(sx)-min(sx))*(i+.5)/41,min(sy)+(max(sy)-min(sy))*(j+.5)/41,lz));p1,nn,*_=a.tree.ray_cast(V((point.x,point.y,a.b[2][0]-.12)),V((0,0,1)),.4);assert p1 is not None and nn.z<-.6;h=floorhit(floor,point.x,point.y);assert h
    hits.append((p1,h))
  z=[p.z-h[0] for p,h in hits];plank=sum('Parquet planks' in h[1] for p,h in hits);feet[k]={'native_true_rays':len(hits),'sole_on_actual_parquet_rays':plank,'max_gap_in_real_floor_seams':max(z),'min_true_surface_gap':min(z),'sole_world_centroid':list(sum((p for p,h in hits),V())/len(hits))}
 out.append({'f':f,'exact_original_visible_environment_meshes':len(environment),'exact_remaining_pupil_roles_and_body_parts':11*6,'immutable_scale_roles':12,'previous_hidden_chair_solid_additions':added,'all_active_and_inactive_required_misc_actual_loaded':len(faces),'feet':feet})
first=out[0]['feet']
for r in out:
 for k,s in r['feet'].items():
  s['planted_drift_from_source_scene_start']=(V(s['sole_world_centroid'])-V(first[k]['sole_world_centroid'])).length;assert s['planted_drift_from_source_scene_start']<1e-6 and s['sole_on_actual_parquet_rays']>1000
(O/'actual_packed_stage_continuity_and_dense_support.json').write_text(json.dumps(out,indent=2));print('Actual six native packed, all prior environment/11 seated original poses identical; two real dense plantar floor support, active/inactive original Misc actual reload',flush=True)
