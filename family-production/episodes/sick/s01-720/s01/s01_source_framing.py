"""Build closed physical room and fit five observed source actor/prop coverages; no images rendered. Actor topology, raw parent scale and source shot clock unchanged."""
from pathlib import Path
import bpy as b,numpy as np,json,sys,math,random
from mathutils import Vector
s=b.context.scene;o=s.objects;d=b.context.evaluated_depsgraph_get();dest=Path(sys.argv[sys.argv.index('--')+1]);dest.mkdir(exist_ok=True,parents=True);C=s.camera
def box(n,p,sc,m):
 b.ops.mesh.primitive_cube_add(size=1,location=p);a=b.context.object;a.name=n;a.scale=sc;a.data.materials.append(b.data.materials[m]);return a
def key(z,p,f,v):setattr(z,p,v);z.keyframe_insert(p,frame=f)
# Continuous source-blue bedroom with high back wall and complete floor/roof behind dolly. No cards hiding the cast.
for n,p,sz,m in [('bedroom extended maple subfloor',(0,-5.6,-.19),(19.35,27.4,.26),'oak'),('ceiling over entire bedroom',(0,-5.6,11.40),(19.4,27.5,.25),'cream'),('back room return',(0,-19.22,5.64),(19.4,.28,11.4),'sky'),('upper blue wall',(0,7.80,9.5),(19.4,.34,3.62),'sky'),('back crown',(0,7.56,10.96),(19.2,.22,.38),'cream')]:box(n,p,sz,m)
for sign in (-1,1):box('outer bedroom side wall '+str(sign),(sign*9.60,-5.6,5.60),(.24,27.4,11.5),'sky')
# Source wide room overhead reveals a light warm upper wall. Current clock was too small and concealed behind head.
for z in o:
 if z.name.startswith('clock ') or z.name=='pin':
  z.location.x*=1.90;z.location.z=7.63+(z.location.z-5.90)*1.90;z.scale*=1.90
world=s.world or b.data.worlds.new('daylight sky');s.world=world;world.use_nodes=True;nt=world.node_tree;bg=nt.nodes.get('Background')
if bg:bg.inputs[0].default_value=(.27,.69,.94,1);bg.inputs[1].default_value=.72
# Read entire already-authored transforms first to avoid interpolation changes feeding back as we keyframe.
people=['DAD | R6','Dad cotton pillow grip','Pillow released down','Brother','BabySister','Grandpa','Redhead'];locs={n:{} for n in people}
for n in range(32,184):
 s.frame_set(n+1)
 for name in people:locs[name][n]=o[name].location.copy()
for n in range(32,184):
 f=n+1;s.frame_set(f)
 for name in people:
  pp=locs[name][n].copy()
  if name in ['DAD | R6','Dad cotton pillow grip','Pillow released down']:pp+=Vector((1.,3.45,0))
  elif name=='Brother':pp.x=-4.0 if n<61 else 5.4;pp.y=1.65 # camera sees bedsides, not child's back in the isolated close-up
  elif name=='BabySister':pp.x=6.8;pp.y=3.2
  elif name=='Grandpa':pp.x=-5.9;pp.y=3.5
  elif name=='Redhead':pp.x=-5.0;pp.y=.9
  key(o[name],'location',f,pp)
# Face and full prop stay real. Distances below derive from actor pixels, no scaling Dad or replacing original rigid armature.
mem=json.loads((Path(b.data.filepath).parent/'members.json').read_text());by={n:w for w,ns in mem.items() for n in ns}
def role(n):
 if n.startswith('clock ') or n=='pin':return 'clock'
 if n.startswith(('Dad ivory duvet pillow','pillow hem','pillow corner')):return 'pillow'
 if n.startswith(('bed solid post','post cap','bed rails','mattress','apricot duvet','duvet welt','cushion headboard','headboard base')):return 'bed'
 return by.get(n)
targets={40:{'Mom':[.138,.33,.81,.637],'clock':[.303,0,.753,.241]},78:{'Mom':[.35,.415,.60,.543],'clock':[.394,.267,.591,.37],'bed':[0,.453,.92,.86]},120:{'Mom':[0,.372,.342,.577],'clock':[.0,.166,.32,.323],'Dad':[.571,.347,.997,.761],'pillow':[.63,.46,.925,.675]},145:{'Mom':[0,.407,.326,.603],'Dad':[.594,.371,.981,.785]},177:{'Mom':[.302,.425,.642,.575],'clock':[.35,.223,.58,.348],'bed':[0,.49,.936,.908],'Dad':[.844,.391,1,.718]}}
# Sample complete visible rigid geometry with deterministic farthest mesh extrema; camera optimization uses only projected coordinates and source coverage.
def gather(k):
 s.frame_set(k+1);groups={}
 for raw in o:
  rr=role(raw.name)
  if not rr or raw.type not in {'MESH','CURVE','FONT'}:continue
  ob=raw.evaluated_get(d)
  if ob.hide_render:continue
  m=ob.to_mesh();v=np.array([list(ob.matrix_world@p.co) for p in m.vertices],dtype=float);ob.to_mesh_clear()
  if not len(v):continue
  sel=np.unique(np.r_[v.argmin(axis=0),v.argmax(axis=0),np.linspace(0,len(v)-1,min(28,len(v))).astype('i')]);groups.setdefault(rr,[]).append(v[sel])
 return {n:np.concatenate(z) for n,z in groups.items()}
fr=C.data.view_frame(scene=s); kx=-fr[0].z/(max(p.x for p in fr)-min(p.x for p in fr))/C.data.lens;ky=-fr[0].z/(max(p.y for p in fr)-min(p.y for p in fr))/C.data.lens
def project(v,var):
 x,y,z,gx,gz,le=var;E=np.array([x,y,z]);G=np.array([gx,1.0,gz]);fw=G-E;fw/=np.linalg.norm(fw);right=np.cross(fw,[0,0,1]);right/=np.linalg.norm(right);up=np.cross(right,fw);vs=(v-E);zs=vs@fw
 if np.min(zs)<=.1:return np.array([-5.,-5.,5.,5.])
 X=.5+(vs@right)/zs*kx*le;Y=.5-(vs@up)/zs*ky*le;return np.clip([np.min(X),np.min(Y),np.max(X),np.max(Y)],0.,1.)
bounds={40:([-.8,-15.5,2.7,-.55,3.85,23],[.8,-7.5,6.7,.55,5.7,57]),78:([-1.6,-18.0,3.1,-.8,3.10,18],[1.3,-12.0,7.5,.8,5.8,38]),120:([1.9,-15.0,3.0,1.40,3.15,17],[5.0,-8.0,7.3,4.0,5.9,39]),145:([1.9,-15.0,3.,1.40,3.15,17],[5.0,-8.0,7.3,4.0,5.9,39]),177:([-1.2,-18.,3.1,-.5,3.10,17],[2.0,-11.,7.1,1.4,5.8,43])}
rng=np.random.default_rng(52373);best={};rep={}
for k in targets:
 g=gather(k);t=targets[k];lb,ub=map(np.array,bounds[k]);fit=(lb+ub)*.5;score=1e9
 def cost(v):
  total=0;p={}
  for n,bx in t.items():
   if n not in g:continue
   p[n]=project(g[n],v);delta=p[n]-bx;total+=np.sum(delta*delta)*({'Mom':1.7,'Dad':1.5,'clock':1.05,'bed':.62,'pillow':.92}.get(n,1))
  if k==40:
   for n0 in ('Brother','Grandpa','BabySister','Redhead','Dad'):
    bx=project(g[n0],v);total+=.7*max(0,bx[2]-bx[0])*max(0,bx[3]-bx[1])
  return total,p
 for i in range(750):
  if i<130:q=rng.uniform(lb,ub)
  else:q=np.maximum(lb,np.minimum(ub,fit+rng.normal(0,1,6)*(ub-lb)*(0.125*(1-i/800)+.002)))
  zz,prj=cost(q)
  if zz<score:fit=q;score=zz
 best[k]=fit.tolist();rep[k]={'params':fit.tolist(),'projected_clipped_boxes_without_other_mesh_occlusion':{n:v.tolist() for n,v in cost(fit)[1].items()},'target':t,'error':score}
# Preserve the same source cut ordinals; physically continuous camera within each uncut take, slight forward motion.
for n in range(32,184):
 f=n+1
 if n<61:k=40
 elif n<103:k=78
 elif n<163:k=120 if n<=131 else 145
 else:k=177
 if 103<=n<163:
  t=max(0,min(1,(n-120)/25));vec=(1-t)*np.array(best[120])+t*np.array(best[145])
 else:vec=np.array(best[k])
 x,y,z,gx,gz,le=map(float,vec);y+=.008*(n-k);po=Vector((x,y,z));at=Vector((gx,1,gz));key(C,'location',f,po);key(C,'rotation_quaternion',f,(at-po).to_track_quat('-Z','Y'));key(C.data,'lens',f,le)
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(dest/'native.blend'),compress=True);(dest/'source-fit.json').write_text(json.dumps(rep,indent=2));print('Native S01 authored, still needs actual visibility, contacts and remote pictures.')
