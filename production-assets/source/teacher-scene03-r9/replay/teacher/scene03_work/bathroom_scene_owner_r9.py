"""S03 bathroom source context and private singing visual gag F400–511. Whole S03 combines classroom speaker/reaction; no cut approval."""
from pathlib import Path
import sys,json,math,random,bmesh
import bpy as b
from mathutils import Vector as V,Quaternion as Q,Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
D=Path(__file__).resolve().parent;T=D.parent;sys.path[:0]=[str(T),str(T/'scene01_work'),str(D)]
from sets_and_cast import init,st,empty,piece,word,ellipse,cyl,tube,simple_mesh,tex_material
from use_cast_c6 import load_cast,authentic_faces
from sh01_solid_guard import Solid
from containment import enclosed,inside
from singing_fx import signs,show,heart,note
args=sys.argv[sys.argv.index('--')+1:];mode=args[0] if args else 'keys';O=D/(args[1] if len(args)>1 else 'scene03_r9');O.mkdir(exist_ok=True);N=O/'native';N.mkdir(exist_ok=True)
S,C,panel=init({'Davis':[59]})
for o in tuple(S.objects):
 if o!=C:b.data.objects.remove(o,do_unlink=True)
S.frame_start=401;S.frame_end=512
sl=b.context.preferences.studio_lights.load(str(T/'ClassScreenSoft.sl'),type='STUDIO');S.display.shading.studio_light=sl.name;S.display.shading.show_shadows=True;S.display.shading.shadow_intensity=.095;S.display.shading.show_cavity=True;S.display.shading.cavity_type='WORLD';S.display.shading.cavity_valley_factor=.28;S.view_settings.exposure=-.15
G=empty('Westview bathroom self-built geometry')
# Source room layout: two actually visible private stalls, orthogonal corner, high actual ceiling. Keep same real floor level/actor source position.
FIT=json.loads((D/'bathroom_owner_true_corner_fit.json').read_text());XL=FIT['physical']['left_wall_x'];XR=10.22;YB=FIT['physical']['back_wall_y'];YF=-10.52;CEIL=FIT['physical']['ceiling_z'];cx=(XL+XR)/2;cy=(YF+YB)/2;LX=XR-XL;LY=YB-YF
Floor=piece('Bathroom physical underfloor',(cx,cy,-.046),(LX,LY,.098),'91a39f',G,0)
# Real larger source-proportion tiles, clipped against actual walls, not image projection.
vv=[];ff=[];ix=[];tile=1.65;nx=math.ceil(LX/tile);ny=math.ceil(LY/tile)
for i in range(nx):
 for j in range(ny):
  x0=XL+i*tile+.003;x1=min(XR,XL+(i+1)*tile)-.003;y0=YF+j*tile+.003;y1=min(YB,YF+(j+1)*tile)-.003;k=len(vv);vv.extend([(x0,y0,.004),(x1,y0,.004),(x1,y1,.004),(x0,y1,.004)]);ff.append((k,k+1,k+2,k+3));ix.append((i+j)%2)
simple_mesh('Bathroom gray ivory checker tile courses',vv,ff,G,mats=('788b8c','e9e9dd'),ids=ix)
for n,pos,dim in [('Bathroom teal rear wall',(cx,YB,CEIL/2),(LX,.22,CEIL)),('Bathroom teal right wall',(XR,cy,CEIL/2),(.22,LY,CEIL)),('Bathroom teal left wall',(XL,cy,CEIL/2),(.22,LY,CEIL)),('Bathroom teal front wall',(cx,YF,CEIL/2),(LX,.22,CEIL)),('Warm white bathroom ceiling',(cx,cy,CEIL),(LX,LY,.20))]:piece(n,pos,dim,'98d3c6' if 'wall' in n else 'f0ece4',G,.003)
for n,pos,dim in [('Rear plain white tile rail',(cx,YB-.13,1.20),(LX-.22,.09,.20)),('Right plain white tile rail',(XR-.15,cy,1.20),(.09,LY-.30,.20)),('Left plain white tile rail',(XL+.15,cy,1.20),(.09,LY-.30,.20))]:piece(n,pos,dim,'ecede1',G,.004)
# Real 3D stall geometry: darker full-height corner partitions, deep rectangular door surround, broad steel upright/upper frame and lighter inset doors.
CENTERS=(0,5.08);front=-1.70;H=6.15;depth=YB-front-.21
for x in (-2.54,2.54,7.62):
 piece('Bathroom deep blue stall side partition',(x,front+depth/2,H/2+.22),(.14,depth,H-.04),'416baf',G,.013)
 piece('Bathroom silver vertical door support',(x,front-.065,H/2),(.26,.23,H+.10),'aab4b4',G,.008)
piece('Bathroom straight silver upper door rail',(2.54,front-.07,H+.05),(10.45,.23,.27),'bfc8c7',G,.009)
for x in CENTERS:
 # Real side infill panels without paper-thin overlays; door leaf inset in genuine opening.
 for sig in (-1,1):piece('Deep blue stall front side infill',(x+sig*1.99,front,3.16),(1.02,.16,5.96),'426ead',G,.009)
 piece('Deep blue stall top inset lintel',(x,front,5.94),(2.96,.17,.27),'426ead',G,.008)
 piece('Blue private bathroom stall door',(x,front-.042,3.17),(2.95,.15,5.42),'6d9bcd',G,.015)
 piece('Door brushed steel hinge',(x-1.44,front-.132,4.28),(.13,.09,.28),'bac5c7',G,.006);piece('Door brushed steel hinge',(x+1.44,front-.132,3.96),(.13,.09,.28),'bac5c7',G,.006)
 piece('Door tiny red occupied latch',(x-1.12,front-.134,2.89),(.21,.09,.24),'eb241d',G,.006)
 for sig in (-1,1):piece('Partition steel foot',(x+sig*2.43,front,.16),(.18,.22,.32),'9ca8ab',G,.009)
# A fully clothed performer in the rightmost private stall; generic toilet is behind actor and camera-safe, mostly unseen.
to=empty('Compact white ceramic toilet fixture',(5.08,3.68,0),G)
piece('Toilet floor base',(0,0,.21),(1.28,1.22,.42),'f5f3ed',to,.12)
ellipse('Toilet ceramic bowl silhouette',(0,-.13,.63),(.75,.64,.47),'f6f5f0',to,32,18)
piece('Toilet cistern',(0,.42,1.20),(1.35,.42,.86),'f5f6ee',to,.07)
piece('Toilet flush handle',(.48,.17,1.48),(.19,.10,.09),'b0b7b7',to,.012)
Davis,j=load_cast({'Davis':(5.08,2.16,3.003)})['Davis'];left=j['Left Arm'];right=j['Right Arm'];left.rotation_mode=right.rotation_mode='QUATERNION';Davis.rotation_euler.z=0.0
am=b.data.objects['Davis | Left Arm'];head=b.data.objects['Davis | Head'];lo=min(v.co.z for v in am.data.vertices)
# Real white paper roll: hollow, cardboard hub, concentric paper layers and end texture. Common locally constructed prop.
roll=empty('S03 toilet tissue held on original left endcap',(0,0,lo-.122),am)
# Roll axis follows the unmodified stock hand cap. Outer cap nearest actor by .005 scene units.
def annulus(n,parent,r0,r1,z0,z1,mat):
 k=48;pts=[(r*math.cos(i*math.tau/k),r*math.sin(i*math.tau/k),z) for z in (z0,z1) for r in (r0,r1) for i in range(k)]
 fs=[]
 for i in range(k):
  u=(i+1)%k;fs.extend([(i,u,k+u,k+i),(2*k+i,3*k+i,3*k+u,2*k+u),(k+i,k+u,3*k+u,3*k+i),(i,2*k+i,2*k+u,u)])
 ob=simple_mesh(n,pts,fs,parent,mats=(mat,));bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free();ob.data.update()
 for p in ob.data.polygons:p.use_smooth=abs(p.normal.z)<.5
 return ob
outer=annulus('Actual rolled white tissue layers',roll,.090,.245,-.115,.115,'f9f7ee')
hub=annulus('Hollow tan cardboard tube',roll,.067,.095,-.114,.114,'c7a66c')
for i in range(4):annulus('Subtle visible paper concentric edge',roll,.116+i*.031,.118+i*.031,-.117,-.114,'e5e5d9')
# Paper's short visible loose end is physically connected to cylinder side, not floating behind.
lip=simple_mesh('Fold of soft tissue paper',[(-.04,-.243,-.09),(.09,-.232,-.09),(.09,-.250,.11),(-.04,-.263,.11)],[(0,1,2,3)],roll,mats=('f1eee6',))
change=authentic_faces(panel,{'Davis':[(0,59)]})
FX=empty('Original bathroom decorative singing visual motif');icons=[]
cols=['148ded','7031d1','ffae17','e52990','145fe4','ff9f18','7532d9','ec1c70']
for i in range(17):
 icons.append(heart(f'Original rose-pink singing heart {i}',FX,'e71e63' if i%2 else 'f25599') if i>=13 else note(f'Original colored music icon {i}',FX,cols[i%len(cols)]))
def smooth(u):u=max(0,min(1,u));return u*u*(3-2*u)
def lerp(a,bv,u):return a*(1-u)+bv*u
def ctr(o):return o.matrix_world@(sum((V(v) for v in o.bound_box),V())/8)
def look(E,P,xy,lens):
 C.location=E;C.data.lens=lens;C.rotation_mode='QUATERNION';q=(P-E).to_track_quat('-Z','Y');v=V(((xy[0]-270)/(lens*30),(480-xy[1])/(lens*30),-1)).normalized();C.rotation_quaternion=q@v.rotation_difference(V((0,0,-1)))
def fitted(f):
 u=smooth((f-400)/13);a=FIT['cameras']['400'];b0=FIT['cameras']['415'];x,y,z,yaw,pitch,roll,lens=[lerp(v,w,u) for v,w in zip(a,b0)];cp,sp=math.cos(pitch),math.sin(pitch);cy,sy=math.cos(yaw),math.sin(yaw);r=V((cy,-sy,0));d=V((sy*cp,cy*cp,sp));up=r.cross(d);r,up=r*math.cos(roll)+up*math.sin(roll),up*math.cos(roll)-r*math.sin(roll);C.location=(x,y,z);C.data.lens=lens;C.rotation_mode='QUATERNION';C.rotation_quaternion=Matrix((r,up,-d)).transposed().to_quaternion()
def frame(f):
 S.frame_set(f+1);t=(f-462)/60
 # Stock shoulder pitching and long-axis roll produces genuinely diagonal visible endcap and supported original roll. Head sways into alternating source-like expressive leans, no mesh/rig edits.
 left.rotation_quaternion=Q((1,0,0),math.radians(-93.3+3.7*math.sin(t*6.5+.1)))
 right.rotation_quaternion=Q((1,0,0),math.radians(-153+4.2*math.sin(t*5+.9)))
 j['Head'].rotation_euler.y=math.radians(13*math.sin(t*4.7-.05));j['Head'].rotation_euler.z=math.radians(-25+3.8*math.sin(t*5.7)+3*smooth((f-462)/49));j['Head'].rotation_euler.x=math.radians(1.5+2.1*math.sin(t*4-.2))
 change(f);b.context.view_layer.update()
 if f<462:
  fitted(f)
 else:
  u=smooth((f-462)/49);E=V((3.15,-1.43,4.12)).lerp(V((3.32,-1.38,4.09)),u);look(E,ctr(head),(268,357-3*u),25.80+.95*u)
 # True multicolored 3D decorative icons rise from the rightmost occupied stall to near the actual room ceiling. No original video pixels, no melody.
 for i,o in enumerate(icons):
  if f<462:
   v=((f-415)*.015+i/17)%1;visible=f>=415
   # Hearts float above the notes at onset, and drift irregularly on later native frames.
   o.location=(5.08+.29*math.sin(i*2.1+v*5),2.16+.12*math.cos(i*1.9),6.17+v*3.83)
   k=.92+.22*math.sin(i*1.1)+.22*v;o.scale=(k,k,k);o.rotation_euler.z=math.radians(32+8*math.sin(i+v*4));o.rotation_euler.y=.22*math.sin(i+v*4)
  else:
   v=((f-462)*.031+i/17)%1.;visible=i<9
   o.location=(3.66-.18*math.sin(i+v*4),2.0-.16*math.cos(i*2),4.78+v*2.8)
   k=.64+.28*v;o.scale=(k,k,k);o.rotation_euler.z=math.radians(-8+10*math.sin(i+v*3));o.rotation_euler.y=.27*math.sin(i+v*4)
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
 return {'f':f,'environment':env,'self_body':selfx,'roll_stock_body':prop,'camera_inside_solid':cam,'sole_support':sole,'roll_actual_cap_gap':lo-(roll.location.z+.115)}
frames=range(400,512) if mode in ('full','guard','fullsnap','keyguard') else [400,415,437,461,462,479,495,511] if mode!='snap' else [400,437,462,511]
records=[];gg=[]
for f in frames:
 frame(f)
 records.append({'f':f,'pts':f/60,'camera':list(C.location),'lens':C.data.lens,'original_roll_attached_to':roll.parent.name,'visible_actual_Misc':59})
 if mode in ('guard','keyguard'):
  gg.append(guard(f))
  if mode=='keyguard' and f in (400,415,437,461,462,479,495,511):S.render.filepath=str(N/f'render_{f:04d}.png');b.ops.render.render(write_still=True)
 elif mode=='snap' or mode=='fullsnap':
  if mode=='snap' or f in (400,437,462,511):
   for im in b.data.images:
    if not im.packed_file and im.has_data and im.type not in ('RENDER_RESULT','COMPOSITING'):
     try:im.pack()
     except RuntimeError:pass
   out=O/'snapshots';out.mkdir(exist_ok=True);S.render.filepath='//S03_bathroom_native.png';b.ops.wm.save_as_mainfile(filepath=str(out/f'S03_Bathroom_{f:04d}.blend'),compress=True)
  if mode=='fullsnap':S.render.filepath=str(N/f'render_{f:04d}.png');b.ops.render.render(write_still=True)
 else:
  S.render.filepath=str(N/f'render_{f:04d}.png');b.ops.render.render(write_still=True)
(O/f'bathroom_{mode}_poses.json').write_text(json.dumps(records,indent=2))
if mode in ('guard','keyguard'):(O/'bathroom_guard.json').write_text(json.dumps(gg,indent=2))
print('S03 bathroom',mode,len(list(frames)),flush=True)
