"""Targeted no-render check for source-required exposure/occlusion, actual background depth and toddler eyeline."""
import bpy as b,json,sys,hashlib,time,math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
from pathlib import Path
S=b.context.scene;O=b.data.objects
start=time.monotonic()
actors=[O[s] for s in ('DAD | R6','BabySister','Redhead')]
prop=[O[s] for s in ('P01 unique carry-size fire engine','First gate sign','First claim sign')]
def live(objects,d):
 for o in objects:
  if o.type not in ('MESH','FONT'):continue
  e=o.evaluated_get(d)
  if not e.hide_render:yield e
def group(x):return [x,*x.children_recursive]
def bbox(o):return [(min(v[i] for v in o.bound_box),max(v[i] for v in o.bound_box)) for i in range(3)]
def shape(o):
 me=o.to_mesh()
 try:return [o.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]
 finally:o.to_mesh_clear()
class Tree:
 def __init__(self,objects):
  p=[];t=[];who=[]
  for o in objects:
   v,f=shape(o); k=len(p)
   p+=v;t.extend(tuple(x+k for x in face) for face in f);who += [o.name]*len(f)
  self.tree=BVHTree.FromPolygons(p,t,all_triangles=False);self.who=who
 def ray(self,p,v,lim):
  _,_,s,d=self.tree.ray_cast(p,v,lim)
  return (self.who[s],d) if s is not None else ('VOID',9999.)
def camera_ray(cam,x,y):
 v0,v1,v2=cam.data.view_frame(scene=S)[:3]; local=V((v2.x+(v1.x-v2.x)*x,v1.y+(v0.y-v1.y)*y,v1.z))
 return (cam.matrix_world.to_quaternion()@local).normalized()
def best(trees,p,v,maxdist=120):return min((t.ray(p,v,maxdist) for t in trees),key=lambda x:x[1])
stage=group(O['SET Entry and stairless hall'])
dyn=sum((group(r) for r in [*actors,*prop]),[])
landm={1:['Dad','BabyBack'],12:['Dad','BabyBack'],17:['Dad','BabyBack'],23:['Dad','BabyBack'],
       24:['Dad','BabyBack'],35:['Dad','BabyBack'],44:['Dad','BabyBack'],
       45:['Dad','Red','BabyBack'],68:['Dad','Red','BabyBack'],86:['Dad','Red','BabyBack'],91:['Dad','Red'],
       92:['Baby'],106:['Baby'],117:['Baby'],125:['Baby'],
       126:['Dad','Red','BabyBack'],138:['Dad','Red','BabyBack'],144:['Dad','Red','BabyBack'],155:['Dad','Red','BabyBack'],171:['Dad','Red','BabyBack'],
       172:['Dad','Red'],194:['Dad','Red'],219:['Dad','Red'],220:['Dad','Red']}
parts={
 'Dad':('R6 | Head',('R6 | Head','Pal Hair | 63690008')),
 'Red':('Redhead | Head',('Redhead | Head','Redhead hair')),
 'Baby':('BabySister | Head',('BabySister | Head','BabySister hair')),
 'BabyBack':('BabySister | Head',('BabySister | Head','BabySister hair')),
}
def landmarks(subject,e):
 x,y,z=bbox(e);axis=(1 if subject=='BabyBack' else 0)
 def lin(a,p):return a[0]+(a[1]-a[0])*p
 return [e.matrix_world@V((lin(x,p),y[axis],lin(z,q))) for p,q in ((.34,.52),(.50,.52),(.66,.52),(.43,.33),(.57,.33),(.5,.71))]
def projected(cam,o,verts=False):
 p=o.matrix_world; v=[world_to_camera_view(S,cam,p@V(x)) for x in o.bound_box]
 return [round(x,5) for x in (min(q.x for q in v),max(q.x for q in v),min(q.y for q in v),max(q.y for q in v),min(q.z for q in v))]
def rnd(xs):return [round(x,5) for x in xs]
# The source requires Dad's idle/prone smile through the whole push, not only selected stills.
for idx in range(172,221):
 landm.setdefault(idx,['Dad'])
landm=dict(sorted(landm.items()))
static={};report={}
for f,sp in landm.items():
 S.frame_set(f); dg=b.context.evaluated_depsgraph_get();cam=S.camera; origin=cam.matrix_world.translation
 scene=tuple(live(stage,dg)); k=tuple(o.name for o in scene)
 if k not in static:static[k]=Tree(scene)
 geo0=static[k]; d=Tree(live(dyn,dg)); tr=(geo0,d)
 result={'cut':cam.name,'background':{},'face_rays':{},'family_pose':{}}
 grid=[(.09,.9),(.5,.9),(.91,.9),(.15,.72),(.86,.72),(.20,.6),(.5,.58),(.8,.60),(.12,.05),(.85,.05)]
 if f<=44:grid +=[(.26,.709),(.72,.707),(.23,.54),(.67,.57),(.46,.76),(.19,.44),(.80,.42),(.5,.77)]
 for x,y in grid:
  n,z=best((geo0,),origin,camera_ray(cam,x,y));result['background'][f'{x},{y}']=[n,round(z,3)]
 for sub in sp:
  name,ids=parts[sub];o=O[name].evaluated_get(dg)
  points=landmarks(sub,o); rays=[]
  for p in points:
   v=(p-origin);q=world_to_camera_view(S,cam,p)
   if q.z<=0 or not 0<=q[0]<=1 or not 0<=q[1]<=1:
    rays.append({'xy':rnd(q.xy),'visible':False,'first':'OUTSIDE'});continue
   hit,z=best(tr,origin,v.normalized())
   rays.append({'xy':rnd(q.xy),'visible':hit in ids,'first':hit})
  q=projected(cam,o);result['face_rays'][sub]={'hidden':o.hide_render,'camera_bounds':q,'visible_landmarks':sum(j['visible'] for j in rays),'face_mesh_first_hit_count':sum(j['first']==name for j in rays),'rays':rays}
 dh=O['R6 | Head'].evaluated_get(dg); bh=O['BabySister | Head'].evaluated_get(dg)
 front=bh.matrix_world.to_quaternion()@V((0,-1,0));dpos=dh.matrix_world.translation;bp=bh.matrix_world.translation
 v=(dpos-bp);fh=V((front.x,front.y,0)).normalized(); wh=V((v.x,v.y,0)).normalized()
 who=O['Redhead'].evaluated_get(dg)
 t=O['P01 unique carry-size fire engine'].evaluated_get(dg);tpos=t.matrix_world.translation
 tn=t.matrix_world.to_quaternion()@V((0,-1,0));q=origin-tpos
 # True long truck axis direction (mesh +/−Y profile); horizontal, lens-relative yaw.
 hq=V((q.x,q.y,0)).normalized(); ht=V((tn.x,tn.y,0)).normalized()
 broadness=math.degrees(math.acos(min(1,max(0,abs(hq.dot(ht))))))
 result['family_pose']={'baby_to_dad_horizontal_dot':round(fh.dot(wh),4),
  'baby_facing_camera_horizontal_dot':round(fh.dot(V(((origin-bp).x,(origin-bp).y,0)).normalized()),4),
  'redhead_role_visible':not who.hide_render,'toy_side_angle_from_frontal':round(broadness,3),
  'toy_3d_bounds':projected(cam,O[t.name+' mesh 0'].evaluated_get(dg))}
 report[str(f)]=result
flags=[]
for ff,d in report.items():
 f=int(ff);cut=d['cut'][:3]
 if any(n=='VOID' for n,z in d['background'].values()):
  flags.append([f,'unexpected rendered-space depth void',cut])
 for n,row in d['face_rays'].items():
  if row['hidden'] or row['visible_landmarks']<(5 if n=='Baby' else (4 if cut=='01F' and n=='Dad' else 6)):
   flags.append([f,'readability or unintentionally occluded story landmarks',n])
  if n in ('Dad','Red') and row['face_mesh_first_hit_count']<4:
   flags.append([f,'head/hair visible but focal face does not resolve',n])
 if 'BabyBack' in d['face_rays']:
  if d['family_pose']['baby_to_dad_horizontal_dot']<.90 or d['family_pose']['baby_facing_camera_horizontal_dot']>-.35:
   flags.append([f,'a required observing baby facing the viewer/away from Dad',cut])
 if f<=44 and d['family_pose']['redhead_role_visible']:
  flags.append([f,'source-absent older brother became a stray cropped body',cut])
 if cut=='01E':
  p=d['family_pose']['toy_3d_bounds']
  if d['family_pose']['toy_side_angle_from_frontal']<62 or min(p[0],1-p[1],p[2],1-p[3])<.035:
   flags.append([f,'same held toy lacks clear side or screen margin',p])

args=sys.argv[sys.argv.index('--')+1:];p=Path(args[0]); data={'native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'known_scope':'Numeric preflight of specific visually failed roles/locations; no render or artistic approval.', 'frame_rows':report,'material_visual_logic_flags':flags,'seconds':round(time.monotonic()-start,3)}
p.write_text(json.dumps(data,indent=2)+'\n')
for key,v in report.items():
 cam=v['cut'][:3]
 print(key,cam,'rays:',','.join(z+':'+str(x['visible_landmarks']) for z,x in v['face_rays'].items()), 'depth void',sum(n=='VOID' for n,_ in v['background'].values()),'distinct',len(set(n.split('.')[0] for n,_ in v['background'].values())), 'toy angle',v['family_pose']['toy_side_angle_from_frontal'],'baby aim',v['family_pose']['baby_to_dad_horizontal_dot'])
print('Targeted seconds',data['seconds'],flush=True)

print('Visual logic flags',flags,flush=True)
if flags:raise SystemExit('R23 actual native visual-logic quality gate held: see native proof, not a rendered visual verdict')
