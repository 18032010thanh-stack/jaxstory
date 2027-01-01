import bpy as b,math,json,hashlib,sys,time
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as PJ
S=b.context.scene;O=b.data.objects
actors=[O[n]for n in ('DAD | R6','Redhead','BabySister')]
prop=[O[n]for n in ('P01 unique carry-size fire engine','First claim sign','First gate sign')]
stage=O['SET Entry and stairless hall']
def chain(o):
 e=o.evaluated_get(b.context.evaluated_depsgraph_get())
 while e:
  if e.hide_render:return False
  e=e.parent
 return True
def children(o):return [x for x in [o,*o.children_recursive]if x.type in ('MESH','FONT')and chain(x)]
def geo(o):
 e=o.evaluated_get(b.context.evaluated_depsgraph_get());m=e.to_mesh()
 try:return [e.matrix_world@v.co for v in m.vertices],[tuple(p.vertices)for p in m.polygons]
 finally:e.to_mesh_clear()
def bounds(v):return tuple((min(x[i]for x in v),max(x[i]for x in v))for i in range(3))
def meet(a,b):return all(x<=d and c<=y for (x,y),(c,d)in zip(a,b))
def bb(o):return [o.matrix_world@V(x)for x in o.bound_box]
class BV:
 def __init__(self,objects):
  pts=[];tris=[];self.names=[]
  for ob in objects:
   v,f=geo(ob);i=len(pts);pts+=v;tris.extend(tuple(i+k for k in x)for x in f);self.names.extend([ob.name]*len(f))
  self.tree=BVHTree.FromPolygons(pts,tris)
 def ray(self,p,d,limit=160):
  v,n,i,z=self.tree.ray_cast(p,d,limit)
  return (self.names[i],v,n,z)if i is not None else ('VOID',None,None,None)
def raydir(cam,x,y):
 a,d,c=cam.data.view_frame(scene=S)[:3];v=V((c.x+(d.x-c.x)*x,d.y+(a.y-d.y)*y,d.z))
 return (cam.matrix_world.to_quaternion()@v).normalized()
def lowband(obj,ground):
 v,_=geo(obj);z=min(p.z for p in v);hits=[]
 for p in v:
  if p.z>z+.05:continue
  who,r,_,g=ground.ray(p+V((0,0,.30)),V((0,0,-1)),.85)
  if who!='VOID':hits.append((p.z-r.z,who))
 return {'min_z':z,'actual_floor_min_gap':min(x[0]for x in hits)if hits else None,'floor':min(hits)[1]if hits else None}
def light_incidence(target,normal,forest):
 ans={}
 for o in S.objects:
  if o.type!='LIGHT'or o.data.type!='AREA'or o.data.energy<=0 or o.hide_render:continue
  if not o.name.startswith(('R24 ','EP04 source','Distinct sequence key','Broad soft fill')):continue
  src=o.matrix_world.translation;d=src-target;dist=d.length
  cosI=max(0.,normal.dot(d.normalized()))
  local_dir=o.matrix_world.to_quaternion()@V((0,0,-1));cosL=max(0.,local_dir.dot(-d.normalized()))
  a=target+normal*.015;who,_,__,___=forest.ray(a,(src-a).normalized(),(src-a).length*.988)
  q=0 if who!='VOID'else o.data.energy*cosI*cosL/max(dist*dist,.001)
  ans[o.name]={'actual_direct_path_unblocked':who=='VOID','actual_blocker':who if who!='VOID'else None,
   'physical_area_light_orientation_dot':round(cosL,5),'actual_surface_incidence_dot':round(cosI,5),'relative_center_irradiance_proxy':round(q,5)}
 return ans
def digest(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def graph(o):
 out=[]
 for slot in o.material_slots:
  ma=slot.material
  if not ma or not ma.use_nodes:continue
  ns=ma.node_tree.nodes
  surface=next(n for n in ns if n.type=='OUTPUT_MATERIAL'and n.is_active_output).inputs['Surface']
  seen={}
  def traverse(n):
   if n.name in seen:return
   seen[n.name]=n.type
   for i in n.inputs:
    for link in i.links:traverse(link.from_node)
  traverse(surface.links[0].from_node)
  p=[n for n in ns if n.name in seen and n.type=='BSDF_PRINCIPLED']
  out.append({'material':ma.name,'active_shader_types':sorted(seen.values()),'principled_roughness':[n.inputs['Roughness'].default_value for n in p],
              'true_normal_bump_link':[n.inputs['Normal'].is_linked for n in p],'principled_self_emission':[n.inputs['Emission Strength'].default_value for n in p],
              'physical_camera_ray_shader_absent':not any(t=='LIGHT_PATH'for t in seen.values())})
 return out
rows={};flags=[];start=time.monotonic()
for f in (17,144,197):
 S.frame_set(f);b.context.view_layer.update();cam=S.camera
 aa=[x for r in actors for x in children(r)];pp=[x for r in prop for x in children(r)];arch=children(stage)
 floor_names=('Entry maple floor','Entry rug','R23 Entry exterior porch deck','R23 Entry exterior stone walk','R23 Entry exterior continuous lawn','R23 Lounge support matched rug','R23 Hall runner foreground extension','R23 Hall native maple floor extension','R30 Source hall continuous maple floor behind camera','R30 Source hall continuous rich red runner behind camera')
 floors=[x for x in arch if x.name in floor_names]
 assert floors
 ground=BV(floors);F=BV([*aa,*pp,*arch])
 camera={}
 for a,z in ((.09,.90),(.50,.90),(.91,.90),(.15,.72),(.86,.72),(.20,.60),(.50,.58),(.80,.60),(.12,.05),(.85,.05)):
  who,v,n,d=F.ray(cam.matrix_world.translation,raydir(cam,a,z));r={'first_visible':who,'distance':d}
  if who=='VOID':flags.append([f,'native camera visible region void',[a,z]])
  elif who in O:r['actual_native_material']=graph(O[who]);r['physical_incident_area_light_paths']=light_incidence(v,n,F)
  camera[f'{a},{z}']=r
 # Exact evaluated actual geometry and active visibility only.
 trees={}
 def T(x):
  if x.name not in trees:trees[x.name]=BVHTree.FromPolygons(*geo(x))
  return trees[x.name]
 a0={x.name:bounds(geo(x)[0])for x in [*aa,*pp]};s0={x.name:bounds(geo(x)[0])for x in arch}
 structural=[];pairs=[]
 for x in [*aa,*pp]:
  for y in arch:
   if meet(a0[x.name],s0[y.name]):
    n=len(T(x).overlap(T(y)))
    if n:structural.append([x.name,y.name,n])
 for x in aa:
  for y in pp:
   if meet(a0[x.name],a0[y.name]):
    n=len(T(x).overlap(T(y)))
    if n:pairs.append([x.name,y.name,n])
 if structural:flags.append([f,'actual target active structure collision',structural])
 for x,y,n in pairs:
  if x not in ('Left Hand | sculpt','Right Hand | sculpt'):flags.append([f,'non-grip active prop collision',[x,y,n]])
 support={}
 for a in actors:
  if not chain(a):continue
  actor_parts=[x for x in children(a)if x.type=='MESH']
  if a.name=='BabySister':
   q={x.name:lowband(x,ground) for x in actor_parts}
   supported=[(v['actual_floor_min_gap'],k,v['floor'])for k,v in q.items()if v['actual_floor_min_gap']is not None]
   support[a.name]={'all_visible_actual_mesh_floor':q,'actual_lowest_floor_gap':min(supported)if supported else None}
   if not supported or not -.004<=min(supported)[0]<=.020:flags.append([f,'actual seated BabySister ground uncertainty',support[a.name]['actual_lowest_floor_gap']])
  elif a.name=='DAD | R6' and f==197:
   q={n:lowband(O[n],ground)for n in ('Torso | sculpt','Left Arm | sculpt','Right Arm | sculpt','Left Hand | sculpt','Right Hand | sculpt')};support[a.name]=q
   gap=q['Torso | sculpt']['actual_floor_min_gap']
   if gap is None or not -.003<gap<.017:flags.append([f,'prone true belly not supported',gap])
  else:
   names=('Left Leg | sculpt','Right Leg | sculpt')if a.name=='DAD | R6'else('Redhead | Left Leg','Redhead | Right Leg')
   q={n:lowband(O[n],ground)for n in names};support[a.name]=q
   gs=[v['actual_floor_min_gap']for v in q.values()if v['actual_floor_min_gap']is not None]
   if not gs or not -.003<=min(gs)<=.025:flags.append([f,'actual standing/swing ground support absent',q])
 # Source-specific physical response: room paints and cloth must have actual
 # connected Principled response, true micro relief, no camera ray emitter.
 gs={}
 for x in arch:
  if x.name.startswith(('R23 Lounge ','R23 Hall ','Entry rug','Entry maple floor','Door clear stained casing','R23 Entry exterior continuous lawn','R23 Entry exterior teal sky','R30 Source ')):
   for mat in graph(x):
    if mat['material'].startswith('EP04 source material') or mat['material'].startswith('EP04 source warm frosted'):
     gs[x.name]=mat
     if not mat['physical_camera_ray_shader_absent']:flags.append([f,'camera-ray shader still active',x.name])
     if 'sky horizon'not in x.name and not x.name.startswith('R23 Hall shaded ceiling light box')and ('EMISSION'in mat['active_shader_types'] or any(q>1e-7 for q in mat['principled_self_emission'])):
      flags.append([f,'nonemissive source surface faked with emission',x.name])
 rows[str(f)]={'camera':cam.name,'actual_source_ordinal':2*(f-1),'actual_output_ordinal':f-1,'camera_deep_source_rays':camera,'active_geometry_collisions':structural,'active_actor_prop_pairs':pairs,'actual_ground_evidence':support,'actual_visible_source_materials':gs}
q=Path(sys.argv[sys.argv.index('--')+1]);q.write_text(json.dumps({'native_sha256':digest(Path(b.data.filepath)),'scope_output':[16,143,196],'no_render_or_art_approval':True,'rows':rows,'flags':flags,'seconds':round(time.monotonic()-start,3)},indent=2,allow_nan=False)+'\n')
print('Actual reopened source-style pose/geometry and real surface/ray evidence',len(rows),'flags',[(r[:2])for r in flags],flush=True)
if flags:raise SystemExit(1)
