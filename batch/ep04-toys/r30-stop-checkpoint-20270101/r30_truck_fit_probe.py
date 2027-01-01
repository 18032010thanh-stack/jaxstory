"""No-raster actual Blender CC0 mesh fit; no scene save in probe."""
import bpy as b,sys,math,json,itertools,hashlib,time
from pathlib import Path
from mathutils import Vector as V,Quaternion as Q,Matrix
from mathutils.bvhtree import BVHTree as BV
from bpy_extras.object_utils import world_to_camera_view as screen
import numpy as np
S=b.context.scene;O=b.data.objects;D=O['DAD | R6'];T=O['P01 unique carry-size fire engine'];M=O[T.name+' mesh 0']
P=D.pose.bones;L=O['Left Hand | sculpt'];R=O['Right Hand | sculpt']
ACTORS=('DAD | R6','Redhead','BabySister');asset,save=map(Path,sys.argv[sys.argv.index('--')+1:sys.argv.index('--')+3]);print('old root, mesh',T.parent,M.parent.name,M.matrix_basis,flush=True)
def update(f):S.frame_set(f);b.context.view_layer.update()
def data(o):
 e=o.evaluated_get(b.context.evaluated_depsgraph_get());m=e.to_mesh()
 try:
  v=np.array([list(e.matrix_world@p.co)for p in m.vertices],dtype='f');return v,[tuple(q.vertices)for q in m.polygons]
 finally:e.to_mesh_clear()
def vis(o):
 e=o.evaluated_get(b.context.evaluated_depsgraph_get())
 while e:
  if e.hide_render:return False
  e=e.parent
 return True
before=set(O);b.ops.import_scene.gltf(filepath=str(asset));b.context.view_layer.update();new=[o for o in O if o not in before and o.type=='MESH'];assert len(new)==1
obj=new[0];raw=np.array([list(obj.matrix_world@v.co)for v in obj.data.vertices],dtype='f');lo=raw.min(0);hi=raw.max(0);length=3.18
# One fixed actual scale source: engine roughly spans adult Dad shoulder width 3.27m; long axis Y, source side profile.
xyz=(raw-np.array([*((lo+hi)/2)[:2],lo[2]]))*(length/(hi[1]-lo[1]));faces=[tuple(p.vertices)for p in obj.data.polygons];mesh_lo=xyz.min(0);mesh_hi=xyz.max(0)
truck=BV.FromPolygons(xyz.tolist(),faces,all_triangles=True);dim=[float(q)for q in mesh_hi-mesh_lo];print('new canonical truck physical dims',dim,flush=True)
# Cache real world mesh arrays per sample. Candidate ground/actor relations come from new true triangle BVH, not a bounding-box surrogate.
def state(f):
 update(f);arms={};actors={};
 for rt in ACTORS:
  for o in O[rt].children_recursive:
   if o.type=='MESH'and vis(o):actors[o.name]=data(o)
 for o in (L,R):arms[o.name]=data(o)
 return arms,actors
corners=np.array(list(itertools.product(*zip(mesh_lo,mesh_hi))))
def transform(a,yaw,pos):
 c,s=math.cos(yaw),math.sin(yaw);M0=np.array([[c,-s,0],[s,c,0],[0,0,1]],dtype='f');return (a-pos)@M0

def check(arms,actors,yaw,p,required,checkbody=True):
 c,s=math.cos(yaw),math.sin(yaw);M0=np.array([[c,-s,0],[s,c,0],[0,0,1]],dtype='f');pos=np.array(p,dtype='f');results={};bad={};near={};
 def query(n,g):
  v,ff=g;local=(v-pos)@M0; a=local.min(0);z=local.max(0)
  if any(z<=mesh_lo)or any(a>=mesh_hi):return 0
  return len(truck.overlap(BV.FromPolygons(local.tolist(),ff)))
 for name in required:
  n=query(name,arms[name]);results[name]=n
  if n==0:return results,{'NO_REAL_HAND_CONTACT':name}
 if checkbody:
  for name,g in actors.items():
   if name in required:continue
   n=query(name,g)
   if n:bad[name]=n
 return results,bad

def rank(f,arms,actors,mode):
 left=arms[L.name][0];right=arms[R.name][0];lc=left.mean(0);rc=right.mean(0);mid=(lc+rc)/2;cam=S.camera;cr=cam.matrix_world.to_quaternion()@V((1,0,0));ang=math.atan2(cr.y,cr.x)-math.pi/2
 old=np.array(T.matrix_world.translation);camold=V(tuple(old));req=[L.name,R.name] if mode in ('carry','prone')else[R.name];cands=[]
 if mode=='carry':
  for a,x,y,z in itertools.product((0.,-.10,.10,-.20,.20,-.35,.35),(0.,-.10,.10,-.22,.22),(.44,.52,.60,.68,.76,.84,.92,.36,1.0),(-.43,-.36,-.50,-.28,-.19,-.60,-.10,0.)):
   p=mid+np.array([x,-y,z]);cost=4*abs(x)+3*abs(a)+abs(y-.60)+abs(z+.35);cands.append((cost,ang+a,p))
 elif mode=='raised':
  for a,x,y,z in itertools.product((0.,-.12,.12,-.24,.24,-.40,.40),(0.,-.10,.10,-.22,.22,-.36,.36),(0.,-.10,.10,-.22,.22,-.34,.34),(.26,.32,.20,.38,.14,.44,.08,.50,.02)):
   p=rc+np.array([x,y,z]);cost=2.0*abs(x)+2.0*abs(y)+abs(a)+1.5*abs(z-.29);cands.append((cost,ang+a,p))
 elif mode=='prone':
  for a,x,y in itertools.product((0.,-.05,.05,-.1,.1,-.2,.2),(0.,-.05,.05,-.12,.12,-.20,.20),(1.15,1.22,1.29,1.36,1.43,1.50,1.57,1.64,1.71,1.78,.95,1.05)):
   p=np.array([mid[0]+x,mid[1]-y,.046]);cost=2*abs(x)+2*abs(a)+abs(y-1.50);cands.append((cost,a,p))
 opts=sorted(cands,key=lambda z:z[0]);good=[];fails=[];tested=0
 for cost,a,p in opts:
  tested+=1;touch,bad=check(arms,actors,a,p,req)
  if bad:
   if len(touch)==len(req) and all(touch.values()) and len(fails)<10:fails.append({'cost':cost,'root':p.tolist(),'yaw':a,'touch':touch,'bad':bad})
   continue
  # Count alone doesn't ensure readable palm support; real contact with both palm required, later direct support/ray and source review mandatory.
  proj=[screen(S,cam,V(tuple(p))+Q((0,0,1),a)@V(tuple(v)))for v in corners];x=[q.x for q in proj];y=[q.y for q in proj]
  o={'position':p.tolist(),'yaw':a,'contacts':touch,'screen_bounds':[min(x),max(x),min(y),max(y)],'tested':tested,'cost':cost};good.append(o)
  if len(good)>=5:break
 print('f',f,'mode',mode,'good',len(good),'tested',tested,'sample',good[:1],'fail',fails[:1],flush=True)
 return {'mode':mode,'camera_right':list(cr),'mid':mid.tolist(),'candidates':good,'near_invalid':fails,'tested':tested}
rows={}
for f,mode in ((1,'carry'),(17,'carry'),(24,'carry'),(44,'carry'),(126,'raised'),(144,'raised'),(171,'raised'),(172,'prone'),(197,'prone'),(220,'prone')):
 a,z=state(f);rows[str(f)]=rank(f,a,z,mode)
 save.write_text(json.dumps({'asset':asset.name,'length':length,'dimensions':dim,'samples':rows,'not_raster':True},indent=2)+'\n')
print('Done non-render actual new mesh fit probe',flush=True)
