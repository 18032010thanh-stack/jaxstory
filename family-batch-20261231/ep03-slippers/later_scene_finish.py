"""Later coherent V1.1 scenes S02–S06: source gift subjects and full-range contact repairs.
Independently author only later-scene state; opening S01 reviewed native remains separate. No renderer."""
import bpy as b,math as m,sys,json
from pathlib import Path
from mathutils import Vector as V,Euler
S=b.context.scene;U=2.6;O=S.objects;out=Path(sys.argv[-1])
assert S.frame_end==1180 and not out.exists()
def u(x):return V(x)*U
def setf(f):S.frame_set(f);b.context.view_layer.update()
def key(o,f,p,val):
 if isinstance(o,str):o=O[o]
 setattr(o,p,val);o.keyframe_insert(data_path=p,frame=f)
def remove(o,p,a,z):
 if isinstance(o,str):o=O[o]
 if not o.animation_data or not o.animation_data.action:return
 for fc in o.animation_data.action.fcurves:
  if fc.data_path!=p:continue
  for i in reversed(range(len(fc.keyframe_points))):
   if a<=fc.keyframe_points[i].co[0]<=z:fc.keyframe_points.remove(fc.keyframe_points[i],fast=True)
  fc.update()
def vis(o,ranges):
 if o.animation_data:
  for fc in list(o.animation_data.action.fcurves):
   if fc.data_path=='hide_render':o.animation_data.action.fcurves.remove(fc)
 for f in sorted({0,*[q for a,z in ranges for q in (a,z+1) if q<=1180]}):
  key(o,f,'hide_render',not any(a<=f<=z for a,z in ranges))
 for fc in o.animation_data.action.fcurves:
  if fc.data_path=='hide_render':
   for p in fc.keyframe_points:p.interpolation='CONSTANT'
def empty(n,p,parent=None):
 o=b.data.objects.new(n,None);S.collection.objects.link(o);o.parent=parent;o.location=u(p);return o
def block(n,p,d,mat,parent=None,bev=.005):
 pts=[u((a*d[0]/2,b*d[1]/2,c*d[2]/2)) for c in (-1,1) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
 fs=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)];me=b.data.meshes.new(n);me.from_pydata(pts,[],fs);me.materials.append(mat)
 o=b.data.objects.new(n,me);S.collection.objects.link(o);o.parent=parent;o.location=u(p);o['ep03_solid']=True
 if bev:
  q=o.modifiers.new('Craft tiny finished boundary','BEVEL');q.width=bev*U;q.segments=2
 return o
def smooth(a,z,f):
 x=max(0,min(1,(f-a)/(z-a)));return x*x*(3-2*x)
def aim(id,side,t,f):
 j=O[id+' '+side+' Arm'];P=j.parent
 vv=V((.5 if side=='Right' else -.5,0,-1.437));w=P.matrix_world.inverted()@t-j.location
 if w.length<1e-6:return j.matrix_world@vv
 key(j,f,'rotation_euler',vv.rotation_difference(w).to_euler('XYZ',j.rotation_euler));b.context.view_layer.update();return j.matrix_world@vv
# Stable opening parcel remains untouched. Same wrapping roll is used on additional Christmas days.
w=O['Gift wrapping-paper roll']
for o in (w,*w.children_recursive):vis(o,[(0,333)])
colors={c:b.data.materials[c] for c in ['Gift wrap Evergreen','Gift wrap Purple','Gift wrap Copper','Gift wrap Carmine','Satin ribbon Gold','Gift wrap Cobalt']}
proof=[]
tests=[
 ('Mom','Mint knit scarf Mom folds',164,190,1.48,-.22,.51,.32,'Gift wrap Evergreen',178,184),
 ('Grandma','Grandma knit socks in actual hand',191,230,1.49,1.02,.40,.30,'Gift wrap Purple',211,222),
 ('Brother','Brother unexpected real sandwich',231,264,1.46,.08,.39,.29,'Gift wrap Copper',248,256)
]
# Each distinct gift is already an actual CC0 imported object. Add ordinary tangible boxes and lid;
# the authentic held mesh follows the user's canonical limb until it's physically over the open carton.
for role,item,fa,fz,y,x,ww,dd,color,lower,release in tests:
 setf(fa);T=O['Family wrapping table top'];base_z=max((T.matrix_world@V(k)).z for k in T.bound_box)/U
 hh=.205;t=.035;root=empty(role+' actual gift-wrap parcel',(x,y,base_z));root['ep03_story_purpose']='specific actor wraps that same authentic licensed object'
 boxmat=colors[color];gold=colors['Satin ribbon Gold']
 block(role+' gift physical base board',(0,0,t/2),(ww,dd,t),boxmat,root,.006)
 for n,loc,dim in [('front',(0,-dd/2+t/2,hh/2),(ww,t,hh)),('back',(0,dd/2-t/2,hh/2),(ww,t,hh)),('left',(-ww/2+t/2,0,hh/2),(t,dd,hh)),('right',(ww/2-t/2,0,hh/2),(t,dd,hh))]:
  block(role+' gift box '+n,loc,dim,boxmat,root,.005)
 hinge=empty(role+' gift-box lid hinge',(0,dd/2,hh),root)
 block(role+' gift actual hinged lid',(0,-dd/2,.017),(ww+.014,dd+.012,.04),boxmat,hinge,.008)
 band=block(role+' gift front satin ribbon',(0,-dd/2-.004,hh/2),(.056,.008,hh),gold,root,.001)
 block(role+' gift lid satin ribbon',(0,-dd/2,.043),(.057,dd+.018,.008),gold,hinge,.001)
 for o in (root,*root.children_recursive):vis(o,[(fa,fz)])
 for f,ang in [(fa,-101),(release,-101),(fz,0)]:
  key(hinge,f,'rotation_euler',(m.radians(ang),0,0))
 prop=O[item];remove(prop,'location',lower,fz)
 arm=O[role+' Right Arm'];remove(arm,'rotation_euler',lower,fz)
 for f in range(lower,fz+1):
  setf(f)
  if f<=release:
   r=smooth(lower,release,f)
   target=u((x,y+.035,base_z+hh+.057+.12*(1-r)))
   palm=aim(role,'Right',target,f)
   key(prop,f,'location',palm)
   if f==release:
    loc=palm.copy()
    proof.append({'frame':f,'role':role,'property':item,'actual_palm_target_gap_m':(palm-target).length/U,'box_pivot':list(root.matrix_world.translation/U)})
  else:
   # Item lands in its real open box. Allow slight source-stylized cloth overlap against paper,
   # not any hand/body penetration through the furniture itself.
   q=smooth(release,fz,f);stop=u((x,y,base_z+.12))
   p=loc.lerp(stop,q);key(prop,f,'location',p)
   if f==fz:key(arm,f,'rotation_euler',(m.radians(-34),m.radians(11),0))
# Last frame of calendar insert is not the first visible group-montage shot.
for o in (O['Redhead'],*O['Redhead'].children_recursive):
 key(o,313,'hide_render',True);key(o,314,'hide_render',False)
# Make the existing real cabinet pull mechanically attached; its genuine handle face is outside door.
pull=O['Closet cabinet pull'];h=pull.parent;steel=b.data.materials['Gunmetal gray']
xp=pull.location.x/U;yp=pull.location.y/U;zp=pull.location.z/U
for j in (-1,1):
 block('Closet handle actual attachment stem '+str(j),(xp+j*.018,(yp-.065)/2,zp),(0.022,abs(yp+.065)+.012,.027),steel,h,.002)
# Actual mother palm center follows the outside of the protruding handle instead of inside its door volume.
arm=O['Mom Right Arm'];mom=O['Mom']
remove(arm,'rotation_euler',337,353)
for f in range(337,353):
 setf(f)
 knob=pull.matrix_world.translation
 normal=h.matrix_world.to_quaternion()@V((0,-1,0))
 target=knob+normal*.106*U
 shoulder=arm.matrix_world.translation;L=V((.5,0,-1.437)).length*arm.matrix_world.to_scale().x
 dx=target.x-shoulder.x;dz=target.z-shoulder.z
 if L*L>dx*dx+dz*dz:
  p=mom.location.copy();p.y+=max(-.20*U,min(.23*U,target.y-shoulder.y-m.sqrt(L*L-dx*dx-dz*dz)))
  key(mom,f,'location',p);b.context.view_layer.update()
 actual=aim('Mom','Right',target,f)
 if f in (340,346,349,352):proof.append({'frame':f,'role':'Mom','property':'true external cabinet pull','actual_contact_center_gap_m':(actual-target).length/U})
# Reaction posture withdraws from the swung door, preserving her changed expression and location.
for f in (390,402,407,411,415):
 setf(f);p=mom.location.copy();p.y=.075*U;key(mom,f,'location',p)
# Already open cabinet wings in Dad's secret flashback. Physical hinge clearance is stable across that cut.
for side in (-1,1):
 q=O['Closet heavy hinge '+str(side)];remove(q,'rotation_euler',415,446)
 for f in (415,446):key(q,f,'rotation_euler',(0,0,m.radians(side*166)))
# Dad's unused right wrist must stay clear of the closet; left already follows actual slippers.
d=O['DAD | R6'];right=d.pose.bones['Right Arm'];Q=right.bone.matrix_local.to_quaternion()
for f in (416,422,428,434,445):
 setf(f);right.rotation_quaternion=Q.inverted()@Euler((m.radians(27),m.radians(9),0)).to_quaternion()@Q;right.keyframe_insert('rotation_quaternion',frame=f)
# The Mom hand during the wrapping-Dad gag remains outside the rising wall, never through the carton.
arm=O['Mom Right Arm'];remove(arm,'rotation_euler',1051,1082)
wall=O['Wrapped Dad left']
for f in range(1051,1083):
 setf(f);vv=[wall.matrix_world@V(v) for v in wall.bound_box]
 x=min(v.x for v in vv)-.16*U;z=max(v.z for v in vv)+.03*U;y=sum(v.y for v in vv)/8
 pos=arm.matrix_world.translation
 # Keep the contact goal in front of her shoulder and outside the carton.
 t=V((x,y,z));p=aim('Mom','Right',t,f)
 if f in (1058,1066,1073,1079,1082):proof.append({'frame':f,'role':'Mom','property':'outside wrapped Dad box','actual_contact_center_gap_m':(p-t).length/U})
S.frame_set(0);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True,relative_remap=False)
out.with_suffix('.later-proofs.json').write_text(json.dumps({'status':'native later-scene measurable contact attempts, not independent approval','proofs':proof},indent=2)+'\n')
