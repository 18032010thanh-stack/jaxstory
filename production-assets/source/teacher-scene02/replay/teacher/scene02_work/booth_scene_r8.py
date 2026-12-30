"""Teacher S02 F240–399 one complete announcement scene; source PA off / wearable still ON. Immutable C6."""
from pathlib import Path
import sys,json,math,hashlib,bmesh
import bpy as b
from mathutils import Vector as V,Quaternion as Q,Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
D=Path(__file__).resolve().parent;T=D.parent;sys.path[:0]=[str(T),str(T/'scene01_work')]
from sets_and_cast import init,face,st,empty,piece,word,ellipse,cyl,tube,simple_mesh,tex_material
from use_cast_c6 import load_cast,authentic_faces
from sh01_solid_guard import Solid
from containment import enclosed,inside
args=sys.argv[sys.argv.index('--')+1:];mode=args[0] if args else 'keys';variant=args[1] if len(args)>1 else 'scene02_r1';O=D/variant;O.mkdir(exist_ok=True);N=O/'native';N.mkdir(exist_ok=True)
# Previous accepted S1 baseline immutable.
p=T/'scene01_work/scene01_r3/Teacher_S01_F000-239_C6_scene_mute_60fps.mp4'
if p.is_file():assert hashlib.sha256(p.read_bytes()).hexdigest()=='109848c6fbed7bb9d789cc1d3d202390f28365d68b4f96039c0197b2919f715f'
S,C,panel=init({'Davis':[1,59,24,47]});S.frame_start=241;S.frame_end=400
for o in tuple(S.objects):
 if o!=C:b.data.objects.remove(o,do_unlink=True)
sl=b.context.preferences.studio_lights.load(str(T/'ClassScreenSoft.sl'),type='STUDIO');S.display.shading.studio_light=sl.name;S.display.shading.show_shadows=True;S.display.shading.shadow_intensity=.09;S.display.shading.show_cavity=True;S.display.shading.cavity_type='WORLD';S.display.shading.cavity_valley_factor=.35;S.view_settings.exposure=.06
G=empty('S02 and S11 Westview same announcement booth geometry');A=D/'art'
def uv_box(o,mat,sc=.70):
 o.data.materials.clear();o.data.materials.append(tex_material(A/mat));u=o.data.uv_layers.new(name='Authored local physical surface axes')
 for p in o.data.polygons:
  n=p.normal
  for ix in p.loop_indices:
   co=o.data.vertices[o.data.loops[ix].vertex_index].co
   x,y,z=co
   if abs(n.z)>.6:u.data[ix].uv=(x*sc,y*sc*.8)
   elif abs(n.y)>.6:u.data[ix].uv=(x*sc,z*sc*.95)
   else:u.data[ix].uv=(y*sc,z*sc*.95)
 return o
# Entire room is enclosed and floor physically supports the original stock feet.
Floor=uv_box(piece('Booth actual blue carpet floor',(0,-4.8,-.047),(14,13,.10),'577ca3',G,.002),'booth_carpet.jpg',.48)
for nm,loc,dim in [('Cream acoustic rear wall',(0,1.55,4.65),(14,.22,9.3)),('Cream left booth wall',(-7,-4.75,4.65),(.22,13,9.3)),('Cream right booth wall',(7,-4.75,4.65),(.22,13,9.3)),('Cream front booth wall',(0,-11.20,4.65),(14,.22,9.3)),('Booth white ceiling',(0,-4.75,9.24),(14,13,.26))]:piece(nm,loc,dim,'e5dbca' if 'ceiling' not in nm else 'f3f1e8',G,.002)
piece('Cream booth floor skirting',(0,1.405,.10),(13.8,.10,.20),'ccc3b2',G,.008)
# Same black rectangular acoustic foam banks on each side of the central sign.
for side in (-1,1):
 for col in range(3):
  for row in range(6):
   x=side*(2.90+col*1.09);z=1.05+row*1.19
   uv_box(piece('Fitted navy acoustic foam',(x,1.33,z),(1.025,.18,1.09),'242c3a',G,.011),'booth_foam.jpg',.85)
# School announcement title and separate ON AIR lightbox (only console toggles, not personal pack).
Sign=empty('Announcement illuminated wall sign',(0,1.305,6.92),G)
piece('ON AIR black frame',(0,0,0),(3.07,.20,1.05),'171314',Sign,.023)
red=piece('ON AIR red lens',(0,-.115,0),(2.86,.052,.84),'ff1011',Sign,.007)
letter=word('ON AIR lettering','ON AIR',(0,-.148,-.005),.83,'fff7e9',Sign)
b.context.view_layer.update();letter.scale.x*=2.48/max(letter.dimensions.x,.1)
Title=empty('Westview announcement blue plaque',(0,1.40,8.72),G)
piece('Blue school announcement board',(0,0,0),(4.46,.12,.85),'153b9d',Title,.008)
for t,z,sc in [('WESTVIEW HIGH SCHOOL',.18,.29),('ANNOUNCEMENTS',-.18,.31)]:
 o=word('School announcement title',t,(0,-.076,z),sc,'ffeb39',Title);b.context.view_layer.update();o.scale.x*=min(1,4.15/max(o.dimensions.x,.1))
# Wooden announcer desk; source front fascia is a complete solid, not floating top.
Desk=uv_box(piece('Hand-built announcement oak console desk',(0,-2.445,1.32),(4.95,1.85,2.64),'b36e37',G,.018),'booth_warm_wood.jpg',.67)
# White note paper correctly rests underneath right edge of mixer.
Paper=piece('White studio notes',(0.58,-2.26,2.650),(1.20,.87,.016),'fdf9ef',G,.002);Paper.rotation_euler.z=math.radians(-10)
# Mixer has dark actual body and sloped upper deck, source white sliders with black small switches.
Mix=empty('Fixed PA mixer',(-.55,-2.12,2.64),G)
base=piece('Mixer dark base',(0,0,.16),(2.92,.91,.30),'192234',Mix,.015)
w,dep=2.87,.88;v=[(-w/2,-dep/2,.24),(w/2,-dep/2,.24),(w/2,dep/2,.24),(-w/2,dep/2,.24),(-w/2,-dep/2,.43),(w/2,-dep/2,.43),(w/2,dep/2,.57),(-w/2,dep/2,.57)]
slab=simple_mesh('Mixer angled dark blue top',v,[(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],Mix,mats=('303b51',))
for i in range(6):
 x=-1.17+.44*i
 piece('Mixer fader black track',(x,.16,.535),(.10,.29,.023),'101723',Mix,.005)
 piece('Mixer fixed white slider',(x,.30,.573),(.13,.15,.107),'edeceb',Mix,.009)
 piece('Mixer fixed black button',(x,.02,.559),(.14,.19,.067),'10121a',Mix,.006)
# Real rounded gooseneck microphone, no detached parts. Curve meets rectangular body on desk.
Mic=empty('Desktop broadcast microphone',(1.62,-1.86,2.64),G);baseMic=piece('Desktop mic black base',(0,0,.08),(.88,.64,.16),'0b1119',Mic,.01)
micpts=[(0,0,.15),(-.02,.04,.39),(-.08,.12,.69),(-.17,.25,.93),(-.31,.43,1.16),(-.50,.60,1.35),(-.68,.73,1.46),(-.81,.75,1.49)]
cr=b.data.curves.new('Gooseneck mic continuous cable','CURVE');cr.dimensions='3D';cr.bevel_depth=.069;cr.bevel_resolution=3;sp=cr.splines.new('BEZIER');sp.bezier_points.add(len(micpts)-1)
for v,q in zip(sp.bezier_points,micpts):v.co=q;v.handle_left_type=v.handle_right_type='AUTO'
micbody=b.data.objects.new('Fixed flexible desktop mic stem',cr);S.collection.objects.link(micbody);micbody.parent=Mic;cr.materials.append(st.color('101318'))
cap=ellipse('Desktop mic capsule',(-.84,.75,1.49),(.15,.125,.135),'0b0e13',Mic,20,12);cap.rotation_euler.z=math.radians(18)
# Original same Davis role only. Root scale and original six body pivots remain exact; feet physically stand on carpet.
Davis,j=load_cast({'Davis':(0,0,3.003)})['Davis'];arm=j['Left Arm'];am=b.data.objects['Davis | Left Arm'];head=b.data.objects['Davis | Head']
Davis.rotation_mode='XYZ';Davis.rotation_euler=(0,0,0);arm.rotation_mode='QUATERNION'
lo=min(v.co.z for v in am.data.vertices);capv=am.matrix_local@V((0,0,lo));joint_center=arm.matrix_world.translation

def orient(v,tw=0.):
 # Original shoulder quaternion; no altered pose basis/limb length or geometry.
 n=V(v).normalized();return capv.normalized().rotation_difference(n)@Q(capv.normalized(),math.radians(tw))
def pitch(a):return Q((1,0,0),math.radians(a))
Qraised=pitch(-136);Qmid=pitch(-124);Qpress=pitch(-103);Qaway=pitch(-53);Qrest=pitch(-7)
# Build the switch based on the actual original pose's surface. No floating or hand penetration.
arm.rotation_quaternion=Qpress;b.context.view_layer.update()
def body_tree(o):
 v=[o.matrix_world@p.co for p in o.data.vertices];return BVHTree.FromPolygons(v,[tuple(p.vertices) for p in o.data.polygons])
# Tangency to the outside radial sweep of the untouched stock arm. Source hand cap depresses real dome.
# Pick source-facing end edge with positive local Y so it lies below shoulder at the press pose.
vloc=[am.matrix_local@p.co for p in am.data.vertices];rmax=max(math.hypot(v.y,v.z) for v in vloc)
edge=max((p for p in vloc if p.y>0 and p.z<0),key=lambda v:math.hypot(v.y,v.z));assert abs(math.hypot(edge.y,edge.z)-rmax)<.002
local=V((-.5,edge.y,edge.z));world=arm.matrix_world@local;org=arm.matrix_world.translation;radial=V((0,world.y-org.y,world.z-org.z)).normalized();BTN_R=.176
PRESSED=world+radial*(BTN_R+.002);INITIAL=PRESSED-radial*.045
# Red dome supported by a source gray rectangular block. Main desk top is real and rear clearance physically open.
Switch=empty('Fixed gray console switch housing',(PRESSED.x,PRESSED.y,2.64),G)
baseh=PRESSED.z-BTN_R*.39-2.64;assert baseh>.06,baseh
plate=piece('Gray console switch enclosure',(0,-.025,baseh/2),(.58,.26,baseh),'d3d1cd',Switch,.012)
button=ellipse('Console red dome button',INITIAL-V(Switch.location),(BTN_R,BTN_R,BTN_R),'ff1610',Switch,28,18)
# Correct sphere winding for smooth Source-like dome, actual geometric contact is sampled.
for ob in (button,cap):
 bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free()
# Genuine identical look plus source-timed expressions.
change=authentic_faces(panel,{'Davis':[(0,1),(284,59),(328,24),(357,47)]})

def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
def interp(keys,f):
 if f<=keys[0][0]:return keys[0][1]
 if f>=keys[-1][0]:return keys[-1][1]
 for (a,va),(z,vz) in zip(keys,keys[1:]):
  if a<=f<=z:return va*(1-smooth((f-a)/(z-a)))+vz*smooth((f-a)/(z-a))
def qinterp(keys,f):
 if f<=keys[0][0]:return keys[0][1]
 if f>=keys[-1][0]:return keys[-1][1]
 for (a,va),(z,vz) in zip(keys,keys[1:]):
  if a<=f<=z:return va.slerp(vz,smooth((f-a)/(z-a)))
def ctr(ob):return ob.matrix_world@(sum((V(p) for p in ob.bound_box),V())/8)
def look(E,P,xy,lens):
 C.location=E;C.data.lens=lens;C.rotation_mode='QUATERNION';q=(P-E).to_track_quat('-Z','Y');v=V(((xy[0]-270)/(lens*30),(480-xy[1])/(lens*30),-1)).normalized();C.rotation_quaternion=q@v.rotation_difference(V((0,0,-1)))
# Source exact four internal cuts; all one coherent room. Camera optics can be revised from actual native proof.
def camera(f):
 P=ctr(head)
 if f<284:
  u=interp([(240,0),(242,.65),(245,.96),(250,1),(283,1)],f);v=interp([(240,0),(245,0),(283,1)],f)
  E=V((2.8,-9.55,4.97)).lerp(V((1.62,-8.45,4.63)),u)+V((-.12,.37,-.10))*v;look(E,P,(270,450),34.5+.2*v)
 elif f<328:
  u=interp([(284,0),(327,1)],f);E=V((-2.92,-8.40,4.73)).lerp(V((-2.69,-7.43,4.82)),u);look(E,P,(277,394),35.6)
 elif f<364:
  u=interp([(328,0),(363,1)],f);E=V((-3.15,-8.44,7.10)).lerp(V((-2.85,-7.34,6.74)),u);look(E,P,(292,393-21*u),35.9)
 else:
  bodypack=b.data.objects.get('Personal mic LED stays ON');assert bodypack is not None
  q=bodypack.matrix_world.translation;u=interp([(364,0),(370,.9),(377,1),(399,1)],f)
  E=V((-.98,-1.37,3.28)).lerp(V((-.29,-1.29,3.22)),u);look(E,q,(320,480+g(u)),12.5)
def g(u):return 0
POSE=[(240,Qraised),(283,Qraised),(284,Qraised),(327,Qraised),(328,Qmid),(332,Qmid),(343,Qpress),(345,Qpress),(352,pitch(-67)),(360,Qaway),(364,Qaway),(370,Qrest),(399,Qrest)]
def frame(f):
 S.frame_set(f+1);arm.rotation_quaternion=qinterp(POSE,f)
 j['Right Arm'].rotation_euler.x=math.radians(interp([(240,-4),(328,-7),(353,-10),(360,-5),(399,-4)],f))
 j['Head'].rotation_euler.x=math.radians(interp([(240,0),(283,0),(284,-3),(327,-3),(328,16),(343,19),(352,24),(358,7),(364,4),(399,4)],f))
 j['Head'].rotation_euler.z=math.radians(interp([(240,-4),(283,-3),(284,8),(327,8),(328,4),(343,3),(352,1),(357,27),(363,37),(399,37)],f))
 j['Head'].rotation_euler.y=math.radians(interp([(240,-2),(283,-1),(284,3),(327,3),(328,0),(352,-2),(363,-1),(399,-1)],f))
 # Maintain actual exterior tangent to arm during approach; do not let the dome intersect the stock arm.
 b.context.view_layer.update();tr=body_tree(am)
 if f>=343:pos=PRESSED.copy()
 else:
  pos=INITIAL.copy();q0,n0,k0,dd0=tr.find_nearest(pos)
  if dd0<BTN_R+.002:
   l=0.;r=.045
   for _ in range(15):
    m=(l+r)/2;_,_,_,di=tr.find_nearest(INITIAL+radial*m)
    if di<BTN_R+.002:l=m
    else:r=m
   pos=INITIAL+radial*r
 button.location=pos-V(Switch.location)
 # PA red dome and wall light visibly dim together f343. Genuine wearable red light remains unmodified.
 for ob,idx in ((red,'ff1011' if f<343 else 'a42120'),(letter,'fff7e9' if f<343 else 'd18980'),(button,'ff1610' if f<343 else 'a51b18')):
  ob.data.materials.clear();ob.data.materials.append(st.color(idx))
 change(f);b.context.view_layer.update();camera(f);b.context.view_layer.update()

# Source-action proof and actual collision/contact observations. Intentional original one-piece stock shoulder attachment only.
STATIC=None
def guard(f):
 global STATIC
 bodies={k:Solid(b.data.objects['Davis | '+k]) for k in ('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg')}
 if STATIC is None:
  phys=[o for o in G.children_recursive if o.type in ('MESH','CURVE') and not o.hide_render and any(n in o.name.lower() for n in ('desk','floor','wall','ceiling','mixer','console switch enclosure','desktop mic capsule','desktop mic stem','acoustic foam','white studio notes'))]
  STATIC=[Solid(o,ev=True) for o in phys]
 env=[];selfparts=[];all_s=STATIC+[Solid(button,ev=True)]
 for k,part in bodies.items():
  for q in all_s:
   n,d,h=part.depth(q)
   if n:
    m,e,j=q.depth(part);env.append([k,q.name,n,max(d,e),h+j])
   elif enclosed(part,q):env.append([k,q.name,'enclosed'])
 for aa,kk in [('Left Arm','Head'),('Left Arm','Torso'),('Right Arm','Head'),('Right Arm','Torso'),('Left Arm','Right Arm')]:
  a,q=bodies[aa],bodies[kk];n,d,h=a.depth(q)
  if n:
   m,e,j=q.depth(a);selfparts.append([aa,kk,n,max(d,e),h+j])
 # Approved same-role wearable isn't a button the performer intends to touch. Check actual case and red LED against arm.
 wear=[]
 for ob in Davis.children_recursive:
  if ob.type=='MESH' and any(x in ob.name.lower() for x in ('mic pack rectangular','wearable live light','wearable red inset','silver cable pull tab')):
   q=Solid(ob,ev=True);a=bodies['Left Arm'];n,d,h=a.depth(q)
   if n:wear.append([q.name,n,d,h])
   elif enclosed(a,q):wear.append([q.name,'enclosed'])
 cent=button.matrix_world.translation;t=body_tree(am);v,nn,idx,dist=t.find_nearest(cent)
 camcollision=[]
 for q in all_s+list(bodies.values()):
  p=C.location
  if all(bb[0]+.001<p[i]<bb[1]-.001 for i,bb in enumerate(q.b)) and inside(q.tree,p):camcollision.append(q.name)
 return {'f':f,'environment_intersections':env,'self_body_contacts':selfparts,'wearable_intersections':wear,'button_surface_gap_to_actual_arm':float(dist-BTN_R),'button_center':list(cent),'button_is_off':f>=343,'camera_position':list(C.location),'camera_physically_inside_room':(-6.89<C.location.x<6.89 and -11.0<C.location.y<1.35 and .15<C.location.z<9.0),'camera_inside_solids':camcollision,'source_davis_stock_feet_min_z':{k:part.b[2][0] for k,part in bodies.items() if 'Leg' in k}}
frames=range(240,400) if mode in ('full','guard') else ([240,242,283,284,327,328,336,342,343,352,360,364,370,380,399] if mode!='snap' else [240,284,328,343,364,399])
rows=[];metrics=[]
for f in frames:
 frame(f)
 def xy(p):q=world_to_camera_view(S,C,p);return [q.x*540,(1-q.y)*960]
 metrics.append({'f':f,'source_pts':f/60,'camera_location':list(C.location),'camera_quat':list(C.rotation_quaternion),'lens':C.data.lens,'hero_head_xy':xy(ctr(head)),'button_xy':xy(button.matrix_world.translation),'sign_xy':xy(Sign.matrix_world.translation),'arm_cap_xy':xy(arm.matrix_world@capv),'source_misc':next(v for k,v in reversed([(0,1),(284,59),(328,24),(357,47)]) if k<=f)})
 if mode=='guard':rows.append(guard(f))
 elif mode=='snap':
  for im in b.data.images:
   if not im.packed_file and im.has_data and im.type not in ('RENDER_RESULT','COMPOSITING'):
    try:im.pack()
    except RuntimeError:pass
  dest=O/'snapshots';dest.mkdir(exist_ok=True);S.render.filepath='//S02_native.png';b.ops.wm.save_as_mainfile(filepath=str(dest/f'S02_Booth_{f:04d}.blend'),compress=True)
 else:
  S.render.filepath=str(N/f'render_{f:04d}.png');b.ops.render.render(write_still=True)
(O/f'{mode}_metrics.json').write_text(json.dumps(metrics,indent=2))
if mode=='guard':(O/'physical_all_native.json').write_text(json.dumps(rows,indent=2))
print('S02 announcement booth',mode,len(list(frames)), 'press point',list(PRESSED),'stock hand radius',capv.length,flush=True)
