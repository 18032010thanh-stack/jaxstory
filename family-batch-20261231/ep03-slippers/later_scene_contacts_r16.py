"""V1.1 later scene corrections using actual approved limb axes and delivered props.
No rendering. Preserve first approved R13 coherent scene untouched."""
import bpy as b,math as m,sys,json
from pathlib import Path
from mathutils import Vector as V,Euler
from bpy_extras.object_utils import world_to_camera_view as view
S=b.context.scene;O=S.objects;U=2.6;out=Path(sys.argv[-1])
assert S.frame_end==1180 and not out.exists()
def u(x):return V(x)*U
def setf(f):S.frame_set(f);b.context.view_layer.update()
def key(o,f,p,val):
 if isinstance(o,str):o=O[o]
 setattr(o,p,val);o.keyframe_insert(data_path=p,frame=f)
def rem(o,p,a,z):
 if isinstance(o,str):o=O[o]
 if not o.animation_data or not o.animation_data.action:return
 for fc in o.animation_data.action.fcurves:
  if fc.data_path!=p:continue
  for i in reversed(range(len(fc.keyframe_points))):
   if a<=fc.keyframe_points[i].co[0]<=z:fc.keyframe_points.remove(fc.keyframe_points[i],fast=True)
  fc.update()
def smooth(a,z,f):
 x=max(0,min(1,(f-a)/(z-a)));return x*x*(3-2*x)
def palm(a,side=1):return a.matrix_world@V((side*.5,0,-1.437))
def aim(a,t,f,side=1):
 j=a.parent.matrix_world.inverted()@t-a.location
 rot=V((side*.5,0,-1.437)).rotation_difference(j).to_euler('XYZ',a.rotation_euler)
 key(a,f,'rotation_euler',rot);b.context.view_layer.update();return palm(a,side)
def deg(a):return tuple(m.radians(x) for x in a)
def bounds(ob):return [o.matrix_world@V(v) for o in [ob,*ob.children_recursive] if o.type=='MESH' for v in o.bound_box]
proof=[]
# Physical package proportions match actual independent licensed prop. Fix rough R14 float/drop.
plans=[
 ('Mom','Mint knit scarf Mom folds',164,190,178,184,-.42,-.22,1.43,.51,.32,.205,.56,.35,.223,1.055),
 ('Grandma','Grandma knit socks in actual hand',191,230,211,222,.90,1.02,1.41,.40,.30,.205,.46,.44,.22,1.06),
 ('Brother','Brother unexpected real sandwich',231,264,248,256,-.12,.08,1.43,.39,.29,.205,.42,.32,.27,1.13)
]
for role,pname,fa,fz,low,release,rx,bx,by,oldw,oldd,oldh,neww,newd,newh,zgrip in plans:
 setf(fa);actor=O[role];a=O[role+' Right Arm'];prop=O[pname];box=O[role+' actual gift-wrap parcel']
 oldp=actor.location.copy();base=box.location.z/U;box.location.y=by*U
 # Resize real paper carton only (not the actor or original rig).
 fac=V((neww/oldw,newd/oldd,newh/oldh))
 for ob in box.children_recursive:
  ob.location=V(tuple(ob.location[i]*fac[i] for i in range(3)))
  if ob.type=='MESH':
   for v in ob.data.vertices:v.co=V(tuple(v.co[i]*fac[i] for i in range(3)))
 setf(release)
 # Position actor before the cut so wrist is naturally reachable at exact box opening.
 p=actor.location.copy();p.x=rx*U;actor.location=p;b.context.view_layer.update()
 shoulder=a.matrix_world.translation;L=V((.5,0,-1.437)).length*a.matrix_world.to_scale().x
 target=u((bx,by,zgrip));dx=target.x-shoulder.x;dz=target.z-shoulder.z
 assert L*L>dx*dx+dz*dz,(role,L,dx,dz)
 p.y+=target.y+ m.sqrt(L*L-dx*dx-dz*dz)-shoulder.y
 oldtranslations={}
 for f in range(fa,fz+1):
  setf(f);oldtranslations[f]=actor.location.copy()
 rem(actor,'location',fa,fz)
 for f in (fa,fz):
  q=oldtranslations[f];q.x=p.x;q.y=p.y;key(actor,f,'location',q)
 # Existing high pose is retained; actual held mesh tracks the palm.
 rem(prop,'location',fa,fz)
 rem(a,'rotation_euler',low,fz)
 setf(low-1);before=palm(a);rot0=a.rotation_euler.copy()
 setf(fa);q0=prop.rotation_euler.copy()
 q1=q0.copy()
 if role=='Grandma':
  q1.rotate(Euler((m.pi/2,0,0)))
  rem(prop,'rotation_euler',fa,fz)
 # Rotate the inherited upright socks to lie flat before placing in the real box.
 for f in range(fa,release+1):
  setf(f)
  if f>=low:
   r=smooth(low-1,release,f);t=before.lerp(target,r)
   pos=aim(a,t,f)
  else:pos=palm(a)
  key(prop,f,'location',pos)
  if role=='Grandma':
   key(prop,f,'rotation_euler',q0.copy().lerp(q1,smooth(low,release,f)) if hasattr(q0,'lerp') else tuple(q0[i]*(1-smooth(low,release,f))+q1[i]*smooth(low,release,f) for i in range(3)))
 setf(release);last=palm(a);prev=a.rotation_euler.copy();vs=bounds(prop);bottom=min(v.z-last.z for v in vs)
 stop=u((bx,by,base+.035*newh/oldh+.0007-bottom/U))
 # Two-three frames of a short physical descent and then supported stable custody.
 land=release+min(3,max(1,fz-release-2))
 for f in range(release+1,fz+1):
  setf(f)
  t=max(0,min(1,(f-release)/(land-release)));loc=last.lerp(stop,t*t);key(prop,f,'location',loc)
  if role=='Grandma':key(prop,f,'rotation_euler',q1)
  # Withdraw toward actor while retaining source rhythm; lifted arm clears box and table.
  r=smooth(release,fz,f)
  goal=deg((-52,28,0) if role=='Grandma' else (-44,26,0))
  key(a,f,'rotation_euler',tuple(prev[i]*(1-r)+goal[i]*r for i in range(3)))
 setf(release)
 proof.append({'role':role,'frame':release,'contact_gap_m':(palm(a)-target).length/U,'physical_target':list(target/U),'actor_y':p.y/U})
 setf(fz);vv=bounds(prop);bp=box.matrix_world.translation
 proof.append({'role':role,'frame':fz,'item_inside_box_xy':max(abs(v.x-bp.x) for v in vv)/U<=neww/2 and max(abs(v.y-bp.y) for v in vv)/U<=newd/2,'item_bottom_m':min(v.z for v in vv)/U,'item_top_m':max(v.z for v in vv)/U,'box_interior_bottom':base+.035*newh/oldh,'box_top':base+newh})
# Cabinet: release at f349 at last reachable genuine exterior handle. Withdraw naturally only after that.
arm=O['Mom Right Arm'];rem(arm,'rotation_euler',350,356)
setf(349);last=arm.rotation_euler.copy()
for f,v in [(350,(-45,-19,-22)),(351,(-21,10,-22)),(352,(-13,24,-14)),(353,(-9,27,-8)),(356,(-17,22,0))]:
 setf(f);key(arm,f,'rotation_euler',deg(v))
# Shock gesture folds inside her own chest silhouette instead of sweeping into opened heavy cabinet.
arm=O['Mom Left Arm'];rem(arm,'rotation_euler',404,415)
for f,v in [(404,(-62,-7,6)),(408,(-78,13,10)),(412,(-75,14,7)),(415,(-70,8,3))]:
 setf(f);key(arm,f,'rotation_euler',deg(v))
# Recenter live cabinet reveals, accommodating the grounded backwards door-opening motion.
cam=O['Camera mom_opens_closet'];setf(334);eye=cam.location.copy();pts=[]
for f in (334,340,346,348,350,353,363):
 setf(f)
 for n in ('Mom | Head','Closet cabinet pull','Walnut dressing cupboard datum'):
  ob=O[n];pts += [ob.matrix_world@V(p) for p in ob.bound_box] if ob.type=='MESH' and n!='Walnut dressing cupboard datum' else [ob.matrix_world.translation.copy()]
mid=(V([min(p[i] for p in pts) for i in range(3)])+V([max(p[i] for p in pts) for i in range(3)]))/2
oldlens=cam.data.lens;cam.location=eye;cam.rotation_quaternion=(mid-eye).to_track_quat('-Z','Y');b.context.view_layer.update()
q=[view(S,cam,p) for p in pts];k=min(1,.41/max(max(abs(j.x-.5),abs(j.y-.5)) for j in q));cam.data.lens=max(18,oldlens*k)
rem(cam,'rotation_quaternion',334,363)
for f in (334,363):setf(f);key(cam,f,'rotation_quaternion',(mid-cam.location).to_track_quat('-Z','Y'))
# Dad wrapped-gift gag: exterior right wrist follows real left panel. Hold same side before/after cut.
arm=O['Mom Right Arm'];wall=O['Wrapped Dad left'];rem(arm,'rotation_euler',1051,1088)
for f in range(1051,1089):
 setf(f);vv=bounds(wall);x=min(v.x for v in vv)-.32*U;z=max(v.z for v in vv)+.10*U;y=sum(v.y for v in vv)/len(vv)+.03*U
 if f>1082:
  # Clear physical wrapping wall once lifting action finishes.
  r=smooth(1082,1088,f);x-=.13*U*r;z-=.40*U*r
 t=V((x,y,z));pos=aim(arm,t,f)
 if f in (1051,1058,1066,1073,1079,1082,1088):proof.append({'role':'Mom','frame':f,'wrapped_box_wrist_target_gap_m':(pos-t).length/U,'external_margin_m':(min(v.x for v in vv)-pos.x)/U})
S.frame_set(0);b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True,relative_remap=False)
out.with_suffix('.later-proofs.json').write_text(json.dumps({'status':'native R16 later-scene contact geometry diagnostics only','proofs':proof},indent=2)+'\n')
