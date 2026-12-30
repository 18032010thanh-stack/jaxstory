"""S03 bathroom source context and private singing visual gag F400–511. Whole S03 combines classroom speaker/reaction; no cut approval."""
from pathlib import Path
import sys,json,math,random,bmesh
import bpy as b
from mathutils import Vector as V,Quaternion as Q
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
D=Path(__file__).resolve().parent;T=D.parent;sys.path[:0]=[str(T),str(T/'scene01_work'),str(D)]
from sets_and_cast import init,st,empty,piece,word,ellipse,cyl,tube,simple_mesh,tex_material
from use_cast_c6 import load_cast,authentic_faces
from sh01_solid_guard import Solid
from containment import enclosed,inside
from singing_fx import signs,show
args=sys.argv[sys.argv.index('--')+1:];mode=args[0] if args else 'keys';O=D/(args[1] if len(args)>1 else 'scene03_r1');O.mkdir(exist_ok=True);N=O/'native';N.mkdir(exist_ok=True)
S,C,panel=init({'Davis':[59]})
for o in tuple(S.objects):
 if o!=C:b.data.objects.remove(o,do_unlink=True)
S.frame_start=401;S.frame_end=512
sl=b.context.preferences.studio_lights.load(str(T/'ClassScreenSoft.sl'),type='STUDIO');S.display.shading.studio_light=sl.name;S.display.shading.show_shadows=True;S.display.shading.shadow_intensity=.095;S.display.shading.show_cavity=True;S.display.shading.cavity_type='WORLD';S.display.shading.cavity_valley_factor=.28;S.view_settings.exposure=-.15
G=empty('Westview bathroom self-built geometry')
# Actual checkerboard tiles and full physical room. Bathroom and later classroom are separate spaces.
Floor=piece('Bathroom physical underfloor',(1.55,-3.25,-.046),(19.6,14.5,.098),'91a39f',G,0)
vv=[];ff=[];ix=[]
for i in range(-9,12):
 for j in range(-11,5):
  x=i*.94;y=j*.94;k=len(vv);vv.extend([(x-.468,y-.468,.004),(x+.468,y-.468,.004),(x+.468,y+.468,.004),(x-.468,y+.468,.004)]);ff.append((k,k+1,k+2,k+3));ix.append((i+j)%2)
simple_mesh('Bathroom gray ivory checker tile courses',vv,ff,G,mats=('657e81','deded2'),ids=ix)
for n,pos,dim in [('Bathroom teal rear wall',(1.55,4.04,5.6),(19.6,.22,11.2)),('Bathroom teal right wall',(11.28,-3.25,5.6),(.22,14.5,11.2)),('Bathroom teal left wall',(-8.18,-3.25,5.6),(.22,14.5,11.2)),('Bathroom teal front wall',(1.55,-10.52,5.6),(19.6,.22,11.2)),('Warm white bathroom ceiling',(1.55,-3.25,11.2),(19.6,14.5,.20))]:
 piece(n,pos,dim,'9bd5c5' if 'wall' in n else 'eee9df',G,.003)
for n,pos,dim in [('Rear plain white tile rail',(1.55,3.91,1.20),(19.2,.09,.20)),('Right plain white tile rail',(11.13,-3.25,1.20),(.09,14.1,.20)),('Left plain white tile rail',(-8.03,-3.25,1.20),(.09,14.1,.20))]:piece(n,pos,dim,'ecede1',G,.004)
# Source blue stall doors, steel door jambs and tiny red occupied marks. Actual partitions leave camera-safe stall interior.
CENTERS=(-5.08,0,5.08);front=-1.70;H=6.15
for x in (-7.62,-2.54,2.54,7.62):
 piece('Bathroom deep blue stall side partition',(x,1.07,H/2+.10),(.11,5.54,H-.28),'416baf',G,.013)
 piece('Bathroom silver vertical door support',(x,front-.055,H/2),(.14,.18,H+.10),'aab4b4',G,.008)
piece('Bathroom straight silver upper door rail',(0,front-.06,H+.05),(15.4,.18,.16),'bfc8c7',G,.009)
for x in CENTERS:
 piece('Blue private bathroom stall door',(x,front,3.19),(4.77,.13,5.70),'648fc5',G,.015)
 for z in (1.23,4.90):piece('Door brushed steel hinge',(x-2.32,front-.089,z),(.14,.085,.26),'bac5c7',G,.006)
 piece('Door tiny red occupied latch',(x+1.91,front-.089,3.14),(.18,.08,.19),'eb241d',G,.006)
 # Floor support for stall partitions; closed doors never clip into actor/camera.
 for a in (-1,1):piece('Partition steel foot',(x+a*2.43,-1.66,.16),(.18,.22,.32),'9ca8ab',G,.009)
# A fully clothed performer in the rightmost private stall; generic toilet is behind actor and camera-safe, mostly unseen.
to=empty('Compact white ceramic toilet fixture',(5.08,3.68,0),G)
piece('Toilet floor base',(0,0,.21),(1.28,1.22,.42),'f5f3ed',to,.12)
ellipse('Toilet ceramic bowl silhouette',(0,-.13,.63),(.75,.64,.47),'f6f5f0',to,32,18)
piece('Toilet cistern',(0,.42,1.20),(1.35,.42,.86),'f5f6ee',to,.07)
piece('Toilet flush handle',(.48,.17,1.48),(.19,.10,.09),'b0b7b7',to,.012)
Davis,j=load_cast({'Davis':(5.08,2.16,3.003)})['Davis'];left=j['Left Arm'];right=j['Right Arm'];left.rotation_mode=right.rotation_mode='QUATERNION';Davis.rotation_euler.z=0.0
am=b.data.objects['Davis | Left Arm'];head=b.data.objects['Davis | Head'];lo=min(v.co.z for v in am.data.vertices)
# Real white paper roll: hollow, cardboard hub, concentric paper layers and end texture. Common locally constructed prop.
roll=empty('S03 toilet tissue held on original left endcap',(0,0,lo-.177),am)
# Roll axis follows the unmodified stock hand cap. Outer cap nearest actor by .005 scene units.
def annulus(n,parent,r0,r1,z0,z1,mat):
 k=48;pts=[(r*math.cos(i*math.tau/k),r*math.sin(i*math.tau/k),z) for z in (z0,z1) for r in (r0,r1) for i in range(k)]
 fs=[]
 for i in range(k):
  u=(i+1)%k;fs.extend([(i,u,k+u,k+i),(2*k+i,3*k+i,3*k+u,2*k+u),(k+i,k+u,3*k+u,3*k+i),(i,2*k+i,2*k+u,u)])
 ob=simple_mesh(n,pts,fs,parent,mats=(mat,));bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free();ob.data.update()
 for p in ob.data.polygons:p.use_smooth=abs(p.normal.z)<.5
 return ob
outer=annulus('Actual rolled white tissue layers',roll,.102,.290,-.175,.170,'f9f7ee')
hub=annulus('Hollow tan cardboard tube',roll,.078,.107,-.174,.174,'c7a66c')
for i in range(4):annulus('Subtle visible paper concentric edge',roll,.133+i*.040,.135+i*.040,-.177,-.174,'e5e5d9')
# Paper's short visible loose end is physically connected to cylinder side, not floating behind.
lip=simple_mesh('Fold of soft tissue paper',[(-.05,-.287,-.13),(.11,-.269,-.13),(.11,-.300,.14),(-.05,-.315,.14)],[(0,1,2,3)],roll,mats=('f1eee6',))
change=authentic_faces(panel,{'Davis':[(0,59)]})
FX=empty('Original bathroom decorative singing visual motif');icons=signs(15,FX)
def smooth(u):u=max(0,min(1,u));return u*u*(3-2*u)
def lerp(a,bv,u):return a*(1-u)+bv*u
def ctr(o):return o.matrix_world@(sum((V(v) for v in o.bound_box),V())/8)
def look(E,P,xy,lens):
 C.location=E;C.data.lens=lens;C.rotation_mode='QUATERNION';q=(P-E).to_track_quat('-Z','Y');v=V(((xy[0]-270)/(lens*30),(480-xy[1])/(lens*30),-1)).normalized();C.rotation_quaternion=q@v.rotation_difference(V((0,0,-1)))
def frame(f):
 S.frame_set(f+1);t=(f-462)/60
 # Relaxed theatrical singing with independent upper-arm/head rhythm. No exact note/melody or arbitrary movement.
 left.rotation_quaternion=Q((1,0,0),math.radians(-88+4*math.sin(t*7.2+.2)))
 right.rotation_quaternion=Q((1,0,0),math.radians(-153+4.2*math.sin(t*5+.9)))
 j['Head'].rotation_euler.y=math.radians(6*math.sin(t*7-.4));j['Head'].rotation_euler.z=math.radians(-23+4.2*math.sin(t*5.7));j['Head'].rotation_euler.x=math.radians(1.5+1.6*math.sin(t*4-.2))
 change(f);b.context.view_layer.update()
 if f<462:
  u=smooth((f-400)/9);v=smooth((f-409)/52);E=V((10.55,-9.06,6.71)).lerp(V((10.40,-8.83,6.53)),u)+V((-.05,.06,-.07))*v
  look(E,V((4.68,-1.27,3.64)),(248,575),22.0)
 else:
  u=smooth((f-462)/49);E=V((3.32,-1.42,3.98)).lerp(V((3.40,-1.39,3.96)),u)
  look(E,ctr(head),(291,358-9*u),26.1+.55*u)
 # 3D original icons drift upward from singer, appear above stall F415 then close-up partial left border.
 for i,o in enumerate(icons):
  if f<462:
   u=((f-415)*.021+i/15)%1.0;visible=f>=415
   o.location=(4.99+.31*math.sin(i*2.7+u*6),.0+.15*math.cos(i*1.9),6.14+u*2.67)
   k=.58+.53*(1-u);o.scale=(k,k,k);o.rotation_euler.y=.35*math.sin(i+u*4)
  else:
   u=((f-462)*.032+i/15)%1;visible=i<7
   o.location=(3.74-.18*math.sin(i+u*5),1.52-.16*math.cos(i*2),4.56+u*2.4)
   k=.49+.30*u;o.scale=(k,k,k);o.rotation_euler.y=.35*math.sin(i+u*4)
  show(o,visible)
 b.context.view_layer.update()
 return
STATIC=None
def guard(f):
 global STATIC
 parts={k:Solid(b.data.objects['Davis | '+k]) for k in ('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg')}
 if STATIC is None:STATIC=[Solid(o,ev=True) for o in G.children_recursive if o.type=='MESH' and 'tile courses' not in o.name]
 env=[];selfx=[];prop=[];cam=[]
 for k,a in parts.items():
  for c in STATIC:
   if a.overlap(c) and a.tree.overlap(c.tree):env.append([a.name,c.name])
   elif enclosed(a,c):env.append([a.name,c.name,'full containment'])
 for a,k in [('Left Arm','Torso'),('Left Arm','Head'),('Right Arm','Torso'),('Right Arm','Head'),('Left Arm','Right Arm')]:
  aa=parts[a];cc=parts[k]
  # Stock shoulder at torso pivot is an intentional tangent (zero volume), not through-body geometry.
  if aa.overlap(cc) and aa.tree.overlap(cc.tree):selfx.append([a,k,aa.depth(cc),cc.depth(aa)])
  elif enclosed(aa,cc):selfx.append([a,k,'containment'])
 for ob in roll.children:
  if ob.type!='MESH' or ob==lip:continue
  solid=Solid(ob)
  for k,a in parts.items():
   if solid.overlap(a) and solid.tree.overlap(a.tree):prop.append([ob.name,k,'surface crossing'])
   elif enclosed(solid,a):prop.append([ob.name,k,'full containment'])
 for c in STATIC+list(parts.values()):
  if all(bb[0]+.001<C.location[i]<bb[1]-.001 for i,bb in enumerate(c.b)) and inside(c.tree,C.location):cam.append(c.name)
 # Ray true support in every native frame, foot XY consistent.
 ft=Solid(Floor,ev=True);sole={}
 for k in ('Left Leg','Right Leg'):
  aa=parts[k];z=aa.b[2][0];vs=[v for v in aa.v if abs(v.z-z)<.002];xx=sum(v.x for v in vs)/len(vs);yy=sum(v.y for v in vs)/len(vs);q=V((xx,yy,z));r=ft.tree.ray_cast(q+V((0,0,.12)),V((0,0,-1)),.5)[0];sole[k]={'gap':None if r is None else q.z-r.z,'xy':(xx,yy)}
 return {'f':f,'environment':env,'self_body':selfx,'roll_stock_body':prop,'camera_inside_solid':cam,'sole_support':sole,'roll_actual_cap_gap':lo-(roll.location.z+.170)}
frames=range(400,512) if mode in ('full','guard') else [400,415,437,461,462,479,495,511] if mode!='snap' else [400,437,462,511]
records=[];gg=[]
for f in frames:
 frame(f)
 records.append({'f':f,'pts':f/60,'camera':list(C.location),'lens':C.data.lens,'original_roll_attached_to':roll.parent.name,'visible_actual_Misc':59})
 if mode=='guard':gg.append(guard(f))
 elif mode=='snap':
  for im in b.data.images:
   if not im.packed_file and im.has_data and im.type not in ('RENDER_RESULT','COMPOSITING'):
    try:im.pack()
    except RuntimeError:pass
  out=O/'snapshots';out.mkdir(exist_ok=True);S.render.filepath='//S03_bathroom_native.png';b.ops.wm.save_as_mainfile(filepath=str(out/f'S03_Bathroom_{f:04d}.blend'),compress=True)
 else:
  S.render.filepath=str(N/f'render_{f:04d}.png');b.ops.render.render(write_still=True)
(O/f'bathroom_{mode}_poses.json').write_text(json.dumps(records,indent=2))
if mode=='guard':(O/'bathroom_guard.json').write_text(json.dumps(gg,indent=2))
print('S03 bathroom',mode,len(list(frames)),flush=True)
