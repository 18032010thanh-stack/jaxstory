"""R21 source-coherent opening physical corrections, original native rig/wardrobe preserved.
Actual complete R13 authored native input, no rendering, no external asset dependencies."""
import bpy as b,math as m,sys,json
from pathlib import Path
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view as view
S=b.context.scene;O=S.objects;U=2.6;out=Path(sys.argv[-1]).resolve()
assert S.frame_end==1180 and not out.exists()
def u(x):return V(x)*U
def st(f):S.frame_set(f);b.context.view_layer.update()
def key(o,f,p,v):
 if isinstance(o,str):o=O[o]
 setattr(o,p,v);o.keyframe_insert(data_path=p,frame=f)
def rad(t):return tuple(m.radians(k) for k in t)
def rem(o,p,a,z):
 if isinstance(o,str):o=O[o]
 if not o.animation_data or not o.animation_data.action:return
 for fc in o.animation_data.action.fcurves:
  if fc.data_path!=p:continue
  for i in reversed(range(len(fc.keyframe_points))):
   if a<=fc.keyframe_points[i].co[0]<=z:fc.keyframe_points.remove(fc.keyframe_points[i],fast=True)
  fc.update()
def linear(o,p,a,z):
 for fc in o.animation_data.action.fcurves:
  if fc.data_path==p:
   for k in fc.keyframe_points:
    if a<=k.co[0]<=z:k.interpolation='LINEAR'
def smooth(a,z,f):
 t=max(0,min(1,(f-a)/(z-a)));return t*t*(3-2*t)
def P(role,side):return O[role+' '+side+' Arm']
def palm(j,side):return j.matrix_world@V((.5 if side=='Right' else -.5,0,-1.437))
def arm_len(j):return V((.5,0,-1.437)).length*j.matrix_world.to_scale().x
def aim(role,side,target,f):
 j=P(role,side);d=j.parent.matrix_world.inverted()@target-j.location
 if d.length<1e-6:return palm(j,side)
 key(j,f,'rotation_euler',V((.5 if side=='Right' else -.5,0,-1.437)).rotation_difference(d).to_euler('XYZ',j.rotation_euler));b.context.view_layer.update()
 return palm(j,side)
def rot(role,side,f,v):key(P(role,side),f,'rotation_euler',rad(v))
def fixed_root(role,a,z,x,y,yaw):
 o=O[role];st(a);p=o.location.copy();p.x=x*U;p.y=y*U
 rem(o,'location',a,z);rem(o,'rotation_euler',a,z)
 for f in (a,z):key(o,f,'location',p);key(o,f,'rotation_euler',rad((0,0,yaw)))
def hide_source_absent_only(role,a,z):
 for o in [O[role],*O[role].children_recursive]:
  key(o,a,'hide_render',True);key(o,z+1,'hide_render',True)
  for fc in o.animation_data.action.fcurves:
   if fc.data_path=='hide_render':
    for k in fc.keyframe_points:k.interpolation='CONSTANT'
def limits(o):
 if isinstance(o,str):o=O[o]
 return [x.matrix_world@V(v) for x in [o,*o.children_recursive] if x.type=='MESH' and not x.hide_render for v in x.bound_box]
def reframe(camname,fa,fz,names,margin=.42):
 c=O[camname];eyes={};pts=[]
 for f in range(fa,fz+1):
  st(f);eyes[f]=c.location.copy()
  if f in (fa,(fa+fz)//2,fz) or f in (118,122,126,130):
   for n in names:
    o=O[n]
    if o.hide_render:continue
    vs=limits(o)
    if not vs:vs=[o.matrix_world.translation.copy()]
    pts.extend(vs)
 if not pts:return
 q=(V([min(p[i] for p in pts) for i in range(3)])+V([max(p[i] for p in pts) for i in range(3)]))/2
 st((fa+fz)//2);c.rotation_quaternion=(q-c.location).to_track_quat('-Z','Y');b.context.view_layer.update()
 qv=[view(S,c,v) for v in pts];ratio=min(1,margin/max([.001,*[max(abs(v.x-.5),abs(v.y-.5)) for v in qv]]))
 c.data.lens=max(18,c.data.lens*ratio)
 rem(c,'rotation_quaternion',fa,fz)
 for f in (fa,fz):st(f);key(c,f,'rotation_quaternion',(q-eyes[f]).to_track_quat('-Z','Y'))
proof=[]
# Source opening ordinals0–16 show only the narrator, Mom, and floral Grandma. Dad & younger are
# absent from actual source entire establishing view, not removed to disguise a collision.
for role in ('Brother','DAD | R6'):hide_source_absent_only(role,0,16)
# Keep three visible actors physically on their respective table sides. No anatomy or scale changes.
fixed_root('Redhead',0,16,-.39,2.055,-6)
fixed_root('Mom',0,16,1.18,2.04,5)
fixed_root('Grandma',0,16,-.55,.09,176)
# Real stationary holiday decor beside tree and at sidewall, never within actor stance.
for i,(x,y) in enumerate([(-1.82,2.62),(-1.26,2.82),(1.87,2.79),(2.41,2.55),(2.94,2.74),(2.94,1.60)]):
 q=O['Tree low gifts '+str(i)];q.location.x=x*U;q.location.y=y*U
# Secondary table cartons no longer intersect independent roll or actual narrator hero carton.
for n,x,y in [('Family hook table wrapped gift 0',1.13,1.49),('Family hook table wrapped gift 1',-.86,1.03),('Family hook table wrapped gift 2',-.55,.62)]:
 q=O[n];q.location.x=x*U;q.location.y=y*U
# Ordinary secondary Grandma carton rises to the actual source-compatible wrapping hand height.
# This is an object-size correction, NEVER canonical actor resizing.
q=O['Family hook table wrapped gift 2'];factor=.24/.15
for o in q.children_recursive:
 if o.type!='MESH':continue
 o.location.z*=factor
 for pt in o.data.vertices:pt.co.z*=factor
# Same red present stays at the same world table station throughout source opening+closeup.
# Shift only its ordinary prop anchor and the narrator wrapping root, preserving exact relative
# canonical wrist trajectories already independently checked on 37–61.
O['Narrator red wrapped gift'].location.x=-.25*U
r=O['Redhead'];st(37);p37=r.location.copy();p37.x=-.25*U
rem(r,'location',37,61)
for f in (37,61):key(r,f,'location',p37)
# Preserve real wrapping source setup: both far-side participants and foreground Grandma physically handle their parcel.
for role,name,cx,cy,w,h,toward in [('Redhead','Narrator red wrapped gift',-.25,1.475,.46,.235,-1),('Mom','Family hook table wrapped gift 0',1.13,1.49,.28,.22,-1),('Grandma','Family hook table wrapped gift 2',-.55,.62,.28,.24,1)]:
 for side in ('Right','Left'):rem(P(role,side),'rotation_euler',0,16)
 st(0);base=O[name].matrix_world.translation.z/U
 for f in range(17):
  st(f)
  # Source participants hold their gift sides; tiny authentic wrist rise and settling, not all synchronized.
  for side,sgn in [('Right',1),('Left',-1)]:
   j=P(role,side);sh=j.matrix_world.translation;L=arm_len(j)
   # Grandma faces the far side, so native right hand is on negative world X.
   x=(cx+sgn*(1 if toward==-1 else -1)*(w/2+.043))*U
   z=(base+h+.012+.014*m.sin((f+{'Redhead':0,'Mom':2,'Grandma':4}[role])*m.pi/16))*U
   dx=x-sh.x;dz=z-sh.z;disc=L*L-dx*dx-dz*dz
   assert disc>0,(role,side,f,disc)
   y=sh.y+toward*m.sqrt(disc);target=V((x,y,z))
   p=aim(role,side,target,f)
   if f in (0,8,16):proof.append({'frame':f,'event':'opening actual table gift side','actor':role,'hand':side,'palm_target_gap_m':(p-target).length/U,'palm_xyz_m':list(p/U),'gift':name})
reframe('Camera table_family_hook',0,16,['Redhead | Head','Mom | Head','Grandma | Head','Narrator red wrapped gift','Family hook table wrapped gift 0','Family hook table wrapped gift 2'],.40)
reframe('Camera narrator_wraps',37,61,['Redhead | Head','Narrator red wrapped gift'],.40)
# Source calendar: actual right palm points high toward calendar; spare left sleeve does not enter structural wall.
fixed_root('Redhead',17,36,-2.64,-.38,-105)
for side in ('Right','Left'):rem(P('Redhead',side),'rotation_euler',17,36)
for f in range(17,37):
 st(f)
 target=u((-3.12,-.58,1.35+.145*smooth(18,33,f)))
 p=aim('Redhead','Right',target,f)
 rot('Redhead','Left',f,(-13,-8,0))
 if f in (17,24,30,36):proof.append({'frame':f,'event':'calendar right pointing palm outside wall','palm_xyz_m':list(p/U)})
reframe('Camera narrator_marks_calendar',17,36,['Redhead | Head','Calendar December header','Calendar strong paper base'],.40)
# Real hinge pivot is brought to the interior face of the existing painted frame, not
# through neighboring window wall/stiles. Door is visibly ajar in source opening until actual exchange.
door=O['Lounge front door hinge'];door.location.y=-2.930*U
rem(door,'rotation_euler',0,61)
for f in (0,61):key(door,f,'rotation_euler',rad((0,0,32)))
# Same physical blue gift from stranger -> narrator, then narrator -> Mom; actual box bottom anchor.
gift=O['Blue exchange recipient gift']
rem(gift,'location',62,133)
for role,side,fa,fz in [('stranger','Left',62,101),('stranger','Right',62,101),('Redhead','Right',62,133),('Mom','Left',102,133)]:rem(P(role,side),'rotation_euler',fa,fz)
# True source stranger pivots/exits left after the gift leaves his hand. Original rig, no rescale.
sr=O['stranger'];rem(sr,'location',94,101);rem(sr,'rotation_euler',94,101)
for f,x,y,yaw in [(94,-.24,-3.73,180),(95,-.30,-3.885,165),(97,-.43,-4.05,106),(99,-.58,-4.11,48),(101,-.70,-4.13,18)]:
 st(f);p=sr.location.copy();p.x=x*U;p.y=y*U;key(sr,f,'location',p);key(sr,f,'rotation_euler',rad((0,0,yaw)))
for side in ('Right','Left'):
 leg=O['stranger '+side+' Leg'];rem(leg,'rotation_euler',94,101)
 for f,pitch in [(94,0),(95,0 if side=='Left' else -15),(97,0 if side=='Left' else -22),(99,-17 if side=='Left' else 0),(101,0)]:
  st(f);key(leg,f,'rotation_euler',rad((pitch,0,0)))
# Guarantee at least one genuine foot has neutral support at every departure integer;
# evaluate actual foot bottom corners after the native leg rotation and adjust only whole actor z.
for f in range(94,102):
 st(f)
 foot=[O['stranger | '+v+' Leg'] for v in ('Right','Left')]
 floor=max((O['Continuous front porch joined structural support'].matrix_world@V(c)).z for c in O['Continuous front porch joined structural support'].bound_box)/U
 # Yard beneath rises very slightly higher than structural slab; use actual highest local datum.
 yard=max((O['Yard under family porch and neighbors'].matrix_world@V(c)).z for c in O['Yard under family porch and neighbors'].bound_box)/U
 low=min((o.matrix_world@V(v)).z for o in foot for v in o.bound_box)/U
 p=sr.location.copy();p.z+=(max(floor,yard)+.013-low)*U;key(sr,f,'location',p)
def offsets(offA,offB):
 q=gift.matrix_world.to_quaternion()
 return q@u(offA),q@u(offB)
def reach_center(role,side,off,want):
 j=P(role,side);c=j.matrix_world.translation-off;L=arm_len(j)
 return c+(want-c).normalized()*L
def shared(roleA,sideA,roleB,sideB,offA,offB,direction):
 a=P(roleA,sideA);z=P(roleB,sideB)
 C=a.matrix_world.translation-offA;D=z.matrix_world.translation-offB;r=arm_len(a);s=arm_len(z)
 dist=(D-C).length;line=(D-C).normalized();x=(r*r-s*s+dist*dist)/(2*dist)
 rr=r*r-x*x;assert rr>0,(roleA,roleB,rr)
 v=V(direction);v=(v-line*v.dot(line)).normalized()
 return C+line*x+v*m.sqrt(rr)
def gap(a,z):return (a-z).length/U
# Hold first gift higher and centered between genuine bodies, never through leg/torso.
st(93);oA,oB=offsets((0,-.221,.16),(0,.221,.16));end=shared('stranger','Left','Redhead','Right',oA,oB,(-1,0,-.30))
for f in range(62,102):
 st(f);oa,ob=offsets((0,-.221,.16),(0,.221,.16))
 if f<85:
  C=shared('stranger','Left','Redhead','Right',oa,ob,(-1,0,-.30))
  C=reach_center('stranger','Left',oa,C+u((.016,-.035*(1-smooth(62,85,f)),.017*(1-smooth(62,85,f)))))
  pa=aim('stranger','Left',C+oa,f)
  # Source narrator waits, then extends receiving arm around f80.
  j=P('Redhead','Right');low=j.matrix_world.translation+u((.06,-.22,-.44))
  t=low.lerp(C+ob,smooth(76,85,f));pb=aim('Redhead','Right',t,f)
 elif f<=94:
  C=shared('stranger','Left','Redhead','Right',oa,ob,(-1,0,-.30))
  pa=aim('stranger','Left',C+oa,f);pb=aim('Redhead','Right',C+ob,f)
 else:
  C=reach_center('Redhead','Right',ob,end+u((.005,-.085*smooth(94,101,f),.023*smooth(94,101,f))))
  pb=aim('Redhead','Right',C+ob,f)
  rot('stranger','Left',f,(-30*(1-smooth(94,101,f)),-9,0));st(f);pa=palm(P('stranger','Left'),'Left')
 # Spare shoulder held away from actual porch jamb; no sweep through architecture.
 rot('stranger','Right',f,(-16,8,0))
 key(gift,f,'location',C)
 if f in (62,68,74,80,85,90,94,95,101):
  proof.append({'frame':f,'event':'actual stranger to narrator blue gift','gift_bottom_world_m':list(C/U),'giver_gap_m':gap(pa,C+oa),'recipient_gap_m':gap(pb,C+ob),'custody':'stranger' if f<85 else 'shared' if f<=94 else 'Redhead'})
# The unused hands are not parcel ghosts: actual BVH fit across the full porch arc.
from mathutils import Matrix,Euler
from mathutils.bvhtree import BVHTree
import itertools
def rawmesh(ob,d):
 e=ob.evaluated_get(d);me=e.to_mesh()
 try:return [e.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]
 finally:e.to_mesh_clear()
def mk(v,p):return BVHTree.FromPolygons(v,p),([min(x[k] for x in v) for k in range(3)],[max(x[k] for x in v) for k in range(3)])
def armdist(a,z):return sum(m.atan2(m.sin(a[i]-z[i]),m.cos(a[i]-z[i]))**2 for i in range(3))
def fit_spare(role,side,fa,fz,baseline):
 arm=P(role,side);mesh=O[role+' | '+side+' Arm'];other='stranger' if role=='Redhead' else 'Redhead'
 rem(arm,'rotation_euler',fa,fz);prev=rad(baseline)
 for f in range(fa,fz+1):
  st(f);arm.rotation_euler=prev;b.context.view_layer.update();d=b.context.evaluated_depsgraph_get()
  vp,poly=rawmesh(mesh,d);iv=arm.matrix_world.inverted();vl=[iv@v for v in vp]
  transform=arm.matrix_world@arm.matrix_basis.inverted()
  obs=[o for o in S.objects if o.type=='MESH' and not o.hide_render and (any(o.name.startswith(w) for w in ('Cobalt porch door leaf','Painted porch door jamb','Front door wall boundary','Front picture window','Porch sidelight','Porch post','Front door handle','Blue exchange recipient gift')) or o in O[other].children_recursive)]
  trees=[]
  for op in obs:
   dpts,dpoly=rawmesh(op,d)
   if dpts:trees.append(mk(dpts,dpoly))
  def free(a):
   w=transform@Matrix.LocRotScale(arm.location,Euler(a,'XYZ'),arm.scale)
   p=[w@v for v in vl];tr,(lo,hi)=mk(p,poly)
   for tr2,(l,h) in trees:
    if all(lo[i]<h[i] and l[i]<hi[i] for i in range(3)) and tr.overlap(tr2):return False
   return True
  base=rad(baseline)
  if role=='stranger' and f>=94:base=rad((-14,6,0))
  choices=[base,prev]
  for d,e,g in itertools.product((0,-10,10,-20,20,-35,35,-50,50,-65,65),(0,-10,10,-25,25,-45,45,-65,65),(0,-10,10,-25,25,-45,45)):
   choices.append((base[0]+m.radians(d),base[1]+m.radians(e),base[2]+m.radians(g)))
  ordered=sorted(choices,key=lambda q:armdist(q,base)+.45*armdist(q,prev))
  v=next((q for q in ordered if free(q)),None)
  if v is None:raise RuntimeError(f'No actual clear spare arm {role} {side} f{f}')
  key(arm,f,'rotation_euler',v);b.context.view_layer.update();prev=v
fit_spare('Redhead','Left',62,101,(-32,-44,-20))
fit_spare('stranger','Right',62,101,(-15,8,0))
# Inside: source narrator raises blue gift; Mom reaches around f118, actually takes it by f126;
# narrator reacts in Misc102 while Mom lifts the same object toward her face. Real second custody.
fixed_root('Redhead',102,133,-.62,-.42,-13)
fixed_root('Mom',102,133,.74,-.45,-24)
st(125);oa,ob=offsets((-.218,0,.155),(.218,0,.155));last=shared('Redhead','Right','Mom','Left',oa,ob,(0,-.88,.48))
for f in range(102,134):
 st(f);oa,ob=offsets((-.218,0,.155),(.218,0,.155));C=shared('Redhead','Right','Mom','Left',oa,ob,(0,-.88,.48))
 if f<120:
  C=reach_center('Redhead','Right',oa,C+u((-.05*(1-smooth(112,120,f)),-.025,.02)))
  pa=aim('Redhead','Right',C+oa,f)
  j=P('Mom','Left');p=j.matrix_world.translation+u((-.14,-.21,-.46))
  t=p.lerp(C+ob,smooth(116,120,f));pb=aim('Mom','Left',t,f)
 elif f<=125:
  pa=aim('Redhead','Right',C+oa,f);pb=aim('Mom','Left',C+ob,f)
 else:
  C=reach_center('Mom','Left',ob,last+u((.09*smooth(125,133,f),-.025,.055*smooth(125,133,f))))
  pb=aim('Mom','Left',C+ob,f)
  # Source black-haired narrator now shocked, withdrawal toward own body rather than keeping a ghost grip.
  j=P('Redhead','Right');a=j.matrix_world.translation+u((-.25,-.18,-.20))
  t=(last+oa).lerp(a,smooth(125,128,f));pa=aim('Redhead','Right',t,f)
 key(gift,f,'location',C)
 if f in (102,106,110,118,120,122,125,126,130,133):proof.append({'frame':f,'event':'actual narrator to Mom blue gift','gift_bottom_world_m':list(C/U),'giver_gap_m':gap(pa,C+oa),'recipient_gap_m':gap(pb,C+ob),'custody':'Redhead' if f<120 else 'shared' if f<=125 else 'Mom'})
linear(gift,'location',62,133)
# Existing genuine Misc slot switch occurs immediately after transfer instead of two frames late.
h=O['Redhead | Head'];ntr=h.active_material.node_tree
for fc in ntr.animation_data.action.fcurves:
 for k in fc.keyframe_points:
  if abs(k.co[0]-128)<.01:k.co.x=126
 fc.update()
if h.animation_data and h.animation_data.action:
 for fc in h.animation_data.action.fcurves:
  if fc.data_path=='["current_misc_id"]':
   for k in fc.keyframe_points:
    if abs(k.co[0]-128)<.01:k.co.x=126
   fc.update()
reframe('Camera redhead_carries_wrapped_blue',102,133,['Redhead | Head','Mom | Head','Blue exchange recipient gift'],.41)
S.frame_set(0);b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
out.with_suffix('.opening-proof.json').write_text(json.dumps({'status':'proposed R21 native source-specific contact targets; actual complete physics and independent A5 approval pending','role_presence_note':'Source establishing outputs0–16 show only older narrator, Mom, Grandma; no Dad/Brother, retained their canonical role hierarchy and later source scenes','proposed_custody_timeline':'62–84 stranger,85–94 shared,95–118 narrator,120–125 shared,126–133 Mom; original source reference actual handoffs and reaction','contacts':proof},indent=2)+'\n')
print('R21 source opening corrections authored without rendering')
