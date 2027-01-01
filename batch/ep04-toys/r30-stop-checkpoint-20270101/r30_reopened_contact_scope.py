"""Actual cold native all186 relevant source A/B/C/E/F true geometry.
D/whole source motion remains physically unresolved and explicitly held.
No render or approval. Root/A5 independently review."
"""
import bpy as b,sys,time,json,hashlib,math,itertools
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree as BV
from bpy_extras.object_utils import world_to_camera_view as PJ
import numpy as np
S=b.context.scene;O=b.data.objects;A=[O[k]for k in ('DAD | R6','Redhead','BabySister')];P=O['P01 unique carry-size fire engine'];M=O[P.name+' mesh 0'];stage=O['SET Entry and stairless hall'];signs=(O['First claim sign'],O['First gate sign'])
HANDS=('Left Hand | sculpt','Right Hand | sculpt');source=Path(b.data.filepath);t0=time.monotonic()
def geo(o):
 e=o.evaluated_get(b.context.evaluated_depsgraph_get());m=e.to_mesh()
 try:return np.asarray([list(e.matrix_world@v.co)for v in m.vertices],dtype='f'),[tuple(p.vertices)for p in m.polygons]
 finally:e.to_mesh_clear()
def active(o):
 e=o.evaluated_get(b.context.evaluated_depsgraph_get())
 while e:
  if e.hide_render:return False
  e=e.parent
 return True
def objs(rt):return [x for x in [rt,*rt.children_recursive]if x.type in ('MESH','FONT')and active(x)]
def box(o):
 e=o.evaluated_get(b.context.evaluated_depsgraph_get());v=np.array([list(e.matrix_world@V(x))for x in e.bound_box]);return v.min(0),v.max(0)
def overlap(a,z):return all(a[0]<=z[1])and all(z[0]<=a[1])
def tree(v,p):return BV.FromPolygons(v.tolist(),p)
def raygap(v,g):
 z=v[:,2].min();rows=[]
 for p in v[(v[:,2]-z)<.035][::max(1, int(len(v[(v[:,2]-z)<.035])/36))]:
  hh,_,__,___=g.ray_cast(V(tuple(p))+V((0,0,.25)),V((0,0,-1)),.75)
  if hh is not None:rows.append(float(p[2]-hh.z))
 return min(rows)if rows else None
floor_candidates=('Entry maple floor','Entry rug','R23 Entry exterior porch deck','R23 Entry exterior stone walk','R23 Entry exterior continuous lawn','R23 Lounge support matched rug','R23 Hall runner foreground extension','R23 Hall native maple floor extension','R30 Source hall continuous maple floor behind camera','R30 Source hall continuous rich red runner behind camera')
cache={};rows=[];flags=[];last=None
for f in [*range(1,92),*range(126,221)]:
 S.frame_set(f);b.context.view_layer.update();sc='AB'if f<=44 else'C'if f<=91 else'E'if f<=171 else'F';aa=[(r,x)for r in A for x in objs(r)];ss=[x for r in signs for x in objs(r)];arch=objs(stage);stkey=tuple(x.name for x in arch)
 if stkey not in cache:
  stat={};floor_v=[];floor_p=[]
  for x in arch:
   v,p=geo(x);stat[x.name]=(box(x),tree(v,p))
   if x.name in floor_candidates:
    off=len(floor_v);floor_v.extend(v.tolist());floor_p.extend(tuple(off+j for j in q)for q in p)
  assert floor_v;cache[stkey]=(stat,BV.FromPolygons(floor_v,floor_p))
 st,gr=cache[stkey];dd={};bounds={}
 for x in [*map(lambda k:k[1],aa),M,*ss]:
  v,p=geo(x);dd[x.name]=(v,p, None);bounds[x.name]=(v.min(0),v.max(0))
 def t(n):
  v,p,q=dd[n]
  if q is None:q=tree(v,p);dd[n]=(v,p,q)
  return q
 def pairs(n,m):return len(t(n).overlap(t(m)))if overlap(bounds[n],bounds[m])else 0
 active_contacts=[];unexpected=[];struct=[];actor_pairs=[]
 if not active(M):flags.append([f,'missing source P01 visibility'])
 for root,x in aa:
  n=pairs(x.name,M.name)
  if n:
   if x.name in HANDS and ((sc in ('AB','F'))or (sc=='E'and x.name==HANDS[1])):active_contacts.append([x.name,M.name,n])
   else:unexpected.append([x.name,M.name,n])
  for p in ss:
   n=pairs(x.name,p.name)
   if n:
    if x.name in HANDS and (sc=='C' or (sc=='E' and x.name==HANDS[0])):active_contacts.append([x.name,p.name,n])
    else:unexpected.append([x.name,p.name,n])
 for x in [*map(lambda k:k[1],aa),M,*ss]:
  for n,(bound,q)in st.items():
   if overlap(bounds[x.name],bound):
    i=len(t(x.name).overlap(q))
    if i:struct.append([x.name,n,i])
 if sc=='E':
  for (r,x),(z,o) in itertools.combinations(aa,2):
   if r==z or all(n.name!='BabySister' for n in (r,z)):continue
   n=pairs(x.name,o.name)
   if n:actor_pairs.append([x.name,o.name,n])
 required=[]
 if sc in ('AB','F'):required=[(h,M.name)for h in HANDS]
 elif sc=='C':required=[(h,'First claim sign lacquered placard')for h in HANDS]
 elif sc=='E':required=[(HANDS[0],'First gate sign lacquered placard'),(HANDS[1],M.name)]
 got={tuple(x[:2])for x in active_contacts};missing=[q for q in required if q not in got]
 ground={}
 if sc in ('AB','C','E'):
  g={n:raygap(dd[n][0],gr)for n in ('Left Leg | sculpt','Right Leg | sculpt')};ground['Dad_feet']=g
  if any(v is None for v in g.values())or min(g.values())<-.003 or min(g.values())>.025 or (sc in ('C','E')and max(g.values())>.019):flags.append([f,'actual source Dad support',g])
 else:
  g=raygap(dd['Torso | sculpt'][0],gr);ground['Dad_belly']=g
  if g is None or not -.003<=g<=.017:flags.append([f,'actual source Dad belly support',g])
 if sc!='F':
  child={q.name:raygap(dd[q.name][0],gr)for r,q in aa if r.name=='BabySister'};valid=[q for q in child.values()if q is not None];ground['Baby_lowest_actual_support']=min(valid)if valid else None
  if not valid or not -.006<=min(valid)<=.023:flags.append([f,'actual source toddler support',ground['Baby_lowest_actual_support']])
 if sc in ('C','F'):
  g=raygap(dd[M.name][0],gr);ground['actual_truck_wheel_ground_gap']=g
  if g is None or not -.003<=g<=.022:flags.append([f,'actual source grounded new wheels',g])
 cam=S.camera;loc=cam.matrix_world.translation;rot=cam.matrix_world.to_quaternion();tr=P.matrix_world.translation;Tq=P.matrix_world.to_quaternion()
 if last and last['cam']==cam.name and last['f']==f-1:
  angle=math.degrees(2*math.acos(min(1.,abs(rot.dot(last['rot'])))));shift=(loc-last['loc']).length;propShift=(tr-last['prop']).length;propAng=math.degrees(2*math.acos(min(1.,abs(Tq.dot(last['pr'])))))
  if angle>2.7501 or shift>.55 or propShift>.52 or propAng>8:flags.append([f,'source continuous camera/custody temporal spike',angle,shift,propShift,propAng])
 else:angle=shift=propShift=propAng=None
 last={'f':f,'cam':cam.name,'loc':loc.copy(),'rot':rot.copy(),'prop':tr.copy(),'pr':Tq.copy()}
 v=dd[M.name][0];proj=[PJ(S,cam,V(tuple(q)))for q in v[::max(1,len(v)//1700)]];screen=[min(q.x for q in proj),max(q.x for q in proj),min(q.y for q in proj),max(q.y for q in proj)]
 if unexpected or missing or struct or actor_pairs:flags.append([f,'unapproved actual new prop or structure/child contact',unexpected,missing,struct,actor_pairs])
 rows.append({'native_frame':f,'output_ordinal':f-1,'source_ordinal':2*(f-1),'source_segment':sc,'actual_actor_prop_contacts':active_contacts,'unexpected_actor_prop_intersections':unexpected,'missing_expected_actual_contact':missing,'actual_structure_intersections':struct,'E_baby_actor_intersections':actor_pairs,'ground':ground,'engine_real_geometry_projection':screen,'temporal':{'same_camera_turn_deg':angle,'camera_shift_m':shift,'same_prop_translation_delta_m':propShift,'same_prop_rotation_delta_deg':propAng}})
 if f in (44,91,171,220):print('Current reopened continuous proof',sc,'rows',len(rows),'flags',len(flags),flush=True)
# Verify actual assigned imported model graph and immutable local original authored mesh size.
materials=[]
for m in M.data.materials:
 nodes=m.node_tree.nodes;out=next(n for n in nodes if n.type=='OUTPUT_MATERIAL'and n.is_active_output);p=out.inputs['Surface'].links[0].from_node
 images=[{'name':n.image.name,'pack_sha256':hashlib.sha256(bytes(n.image.packed_file.data)).hexdigest(),'size':list(n.image.size)}for n in nodes if n.type=='TEX_IMAGE'and n.image and n.image.packed_file]
 materials.append({'name':m.name,'surface_shader':p.type,'packed_actual_textures':images})
assert M.data.polygons and len(M.data.polygons)==19140 and len(materials)==1 and len(materials[0]['packed_actual_textures'])==3
p=Path(sys.argv[sys.argv.index('--')+1]);p.write_text(json.dumps({'native_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'source_clock':'native n=>original 60fps ordinal2*(n-1), output n-1','scope_native':[list(range(1,92)),list(range(126,221))],'source_D_92_125_NOT_approved':True,'whole_motion_issues_015_016_017_open':True,'actual_unique_mesh':{'v':len(M.data.vertices),'triangles':len(M.data.polygons),'actual_materials':materials,'asset_sha256':M['EP04 CC0 exact source asset SHA256']},'rows':rows,'flags':flags,'elapsed_seconds':time.monotonic()-t0,'no_raster_approval':True},indent=2,default=float)+'\n');print('Current reopened all186 actual source contacts/room',[len(rows),len(flags)],'flags sample',flags[:6],flush=True)
if flags:raise SystemExit(1)
