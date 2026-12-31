"""Restore the source's highly visible gift-wrapping action using new native 3-D props.
Stage-only V1.1; no render, no reuse of old environments or source imagery."""
import bpy as b,sys,math as m,json
from pathlib import Path
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
S=b.context.scene;U=2.6;O=S.objects
o=Path(sys.argv[-1]);assert not o.exists() and S.frame_end>=163
def u(v):return V(v)*U
def key(f,obj,path,val):
 setattr(obj,path,val);obj.keyframe_insert(data_path=path,frame=f)
def state(f):S.frame_set(f);b.context.view_layer.update()
def mesh_obj(n,vertices,faces,location,color,par=None):
 me=b.data.meshes.new(n);me.from_pydata(vertices,[],faces);me.materials.append(color)
 q=b.data.objects.new(n,me);S.collection.objects.link(q);q.parent=par;q.location=u(location);return q
def empty(n,p,par=None):
 ob=b.data.objects.new(n,None);S.collection.objects.link(ob);ob.parent=par;ob.location=u(p);return ob
def box(n,x,d,mt,p,bevel=.008):
 v=[u((a*d[0]/2,b*d[1]/2,c*d[2]/2)) for c in (-1,1) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
 f=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 q=mesh_obj(n,v,f,x,mt,p);q['ep03_solid']=True
 if bevel:
  z=q.modifiers.new('Small real box edge','BEVEL');z.width=bevel*U;z.segments=2;z.limit_method='ANGLE'
 return q
def tube(n,x,length,r,r0,mt,parent):
 # Solid hollow paper core with radial thickness and actual end rings.
 v=[];f=[];N=32
 for y,rad in ((-length/2,r),(length/2,r),(-length/2,r0),(length/2,r0)):
  for k in range(N):
   a=k*m.tau/N;v.append(u((rad*m.cos(a),y,rad*m.sin(a))))
 for i in range(N):
  j=(i+1)%N
  f.extend([(i,j,j+N,i+N),(i+2*N,i+3*N,j+3*N,j+2*N),(i,i+2*N,j+2*N,j),(i+N,j+N,j+3*N,i+3*N)])
 return mesh_obj(n,v,f,x,mt,parent)
def vis(obj,ranges):
 for f in sorted({0,*[i for a,z in ranges for i in (a,z+1) if i<=S.frame_end]}):
  state(f);key(f,obj,'hide_render',not any(a<=f<=z for a,z in ranges))
 for fc in obj.animation_data.action.fcurves:
  if fc.data_path=='hide_render':
   for p in fc.keyframe_points:p.interpolation='CONSTANT'
def mat(name,c):
 q=b.data.materials.new(name);q.diffuse_color=c;q.use_nodes=True
 p=q.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=c;p.inputs['Roughness'].default_value=.67
 return q
gift_red=b.data.materials['Gift wrap Carmine']
gift_green=b.data.materials['Gift wrap Evergreen']
gift_purple=b.data.materials['Gift wrap Purple']
gift_orange=b.data.materials['Gift wrap Copper']
gold=b.data.materials['Satin ribbon Gold']
cardboard=mat('Original red carton inner card',(.31,.018,.022,1))
paper=mat('Original warming botanical wrap pattern',(.86,.73,.53,1))
ns=paper.node_tree.nodes;lk=paper.node_tree.links
coord=ns.new('ShaderNodeTexCoord');wave=ns.new('ShaderNodeTexWave');wave.wave_type='BANDS';wave.bands_direction='DIAGONAL';wave.inputs['Scale'].default_value=18.0
lk.new(coord.outputs['Generated'],wave.inputs['Vector'])
r=ns.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.16;r.color_ramp.elements[0].color=(.35,.038,.056,1);r.color_ramp.elements[1].position=.24;r.color_ramp.elements[1].color=(.92,.78,.59,1)
lk.new(wave.outputs[0],r.inputs[0]);lk.new(r.outputs[0],ns['Principled BSDF'].inputs['Base Color'])
# Calendar scene and gift hook use the SAME real object across cuts, not a new actor or screenshot.
table=O['Family wrapping table top'];state(37)
base_z=(max((table.matrix_world@V(v)).z for v in table.bound_box)/U)
assert .72<base_z<.78
root=empty('Narrator red wrapped gift',(0,1.475,base_z))
root['ep03_story_cause']='opening wrap rule, f37-61; red paper + gold ribbon around actual carton'
w,d,h=.46,.265,.235
box('Narrator gift carton actual red box',(0,0,h/2),(w,d,h),gift_red,root)
lid=empty('Narrator gift lid mechanical hinge',(0,d*.50,h-.005),root)
box('Narrator gift softened red lid',(0,-d*.50,.024),(w+.016,d+.018,.048),gift_red,lid,.010)
for f,deg in [(0,0),(37,-8),(41,-8),(48,-2),(50,0),(61,0)]:
 state(f);key(f,lid,'rotation_euler',(m.radians(deg),0,0))
# Real bands and bow. Partial wrap early, all bands lie flat on the carton after actual hand motion.
front=box('Narrator gift gold ribbon front',(0,-d/2-.004,h*.50),(.072,.008,h+.014),gold,root,.001)
top=box('Narrator gift gold ribbon top',(0,-d*.50,.054),(.073,d+.023,.006),gold,lid,.001)
band2=box('Narrator gift second gold ribbon',(0,-d*.50,.057),(w+.022,.052,.009),gold,lid,.001)
bow=empty('Narrator gift gold bow anchor',(0,-d*.50,.073),lid)
# A little actual folded satin bow, not a flat texture.
for side in (-1,1):
 msh=box('Narrator gift gold ribbon bow wing '+str(side),(side*.054,0,.034),(.08,.057,.04),gold,bow,.012)
 msh.rotation_euler.y=m.radians(-side*23)
box('Narrator gift knot',(0,0,.034),(.045,.049,.05),gold,bow,.010)
for f,v in [(0,1),(37,.01),(51,.02),(55,.66),(61,1)]:
 state(f);key(f,front,'scale',(1,1,v));key(f,front,'location',u((0,-d/2-.004,h-(h*v/2))))
 key(f,top,'scale',(1,v,1));key(f,band2,'scale',(v,1,1))
 key(f,bow,'scale',(v,v,v))
for obj in (root,*root.children_recursive):vis(obj,[(0,163)])
# A hollow real wrapping roll resting on the same actual table plane in foreground.
wr=empty('Gift wrapping-paper roll',(.23,.935,base_z+.082));wr.rotation_euler.z=m.radians(-14)
tube('Cream patterned outer gift wrapping roll',(0,0,0),.65,.082,.062,paper,wr)
core=mat('Gift paper roll warm brown cardboard core',(.22,.072,.031,1))
tube('Gift wrapping roll hollow brown core',(0,0,0),.654,.063,.057,core,wr)
for ob in (wr,*wr.children_recursive):vis(ob,[(0,163)])
# Additional real, already wrapped family parcels support visually silent setup in the brief opening hook.
for i,(x,y,h2,c) in enumerate([(.64,1.46,.22,gift_green),(-.68,1.43,.19,gift_orange),(.04,.83,.15,gift_purple)]):
 q=empty('Family hook table wrapped gift '+str(i),(x,y,base_z))
 box('Family hook table gift colored carton '+str(i),(0,0,h2/2),(.28,.24,h2),c,q)
 box('Family hook table gift gold vertical ribbon '+str(i),(0,-.124,h2/2),(.048,.008,h2+.005),gold,q,.002)
 box('Family hook table gift gold top ribbon '+str(i),(0,0,h2+.004),(.052,.251,.009),gold,q,.002)
 for ob in (q,*q.children_recursive):vis(ob,[(0,16),(37,61)])
# Actual rigid R6 palm trajectories; no fake fingers, bone length changes, or public render.
def remove(obj,path,f0,f1):
 if not obj.animation_data or not obj.animation_data.action:return
 for fc in obj.animation_data.action.fcurves:
  if fc.data_path!=path:continue
  for i in reversed(range(len(fc.keyframe_points))):
   if f0<=fc.keyframe_points[i].co[0]<=f1:fc.keyframe_points.remove(fc.keyframe_points[i],fast=True)
  fc.update()
red=O['Redhead']
remove(red,'location',37,61)
for f in (37,61):
 state(f);p=red.location.copy();p.x=0;p.y=2.055*U;p.z=3*red.scale.z+.014;key(f,red,'location',p)
def aim(actor,side,desired,frame):
 q=O[actor+' '+side+' Arm'];P=q.parent
 local=V((.5 if side=='Right' else -.5,0,-1.437))
 dlt=P.matrix_world.inverted()@desired-q.location
 key(frame,q,'rotation_euler',local.rotation_difference(dlt).to_euler('XYZ',q.rotation_euler))
 b.context.view_layer.update()
 return q.matrix_world@local
# Match palm exactly to near-facing edge height; choose physically reachable shoulder sphere solution
# for independent arms, so both wrists can press/pin the carton without separating or stretching the rig.
proof=[]
for name in ('Left','Right'):remove(O['Redhead '+name+' Arm'],'rotation_euler',37,61)
for f in range(37,62):
 state(f);r=O['Narrator red wrapped gift'];a=[]
 for side,sign in [('Left',-1),('Right',1)]:
  j=O['Redhead '+side+' Arm'];P=j.matrix_world.translation
  L=V((.5,0,-1.437)).length*j.matrix_world.to_scale().x
  xx=sign*(w/2+.045-(.026 if f>=53 else 0));zz=base_z+h-.02+(.045 if 47<=f<57 else .005)
  x=xx*U;z=zz*U;dist=L**2-(P.x-x)**2-(P.z-z)**2
  assert dist>0,(f,side)
  yy=P.y-m.sqrt(dist)
  target=V((x,yy,z))
  palm=aim('Redhead',side,target,f);a.append({'side':side,'target_gap_m':(palm-target).length/U,'target_m':[v/U for v in target],
     'box_side_depth_min':1.475-d/2,'box_side_depth_max':1.475+d/2})
 if f in (37,43,49,55,61):proof.append({'frame':f,'hands':a})
# Explicit close camera keeps face, real box and roll in view together; no old face-only crop.
c=O['Camera narrator_wraps'];eye=u((.10,-.28,1.63));aimp=u((.08,1.51,1.20))
c.data.lens=32.0
for f,dt in [(37,0),(61,.032)]:
 state(f);e=eye+u((0,dt,0));key(f,c,'location',e);key(f,c,'rotation_quaternion',(aimp-e).to_track_quat('-Z','Y'))
# Check actual local first/mid/end landmarks and preserve evidence; no projected image render.
points=[]
for f in (0,37,43,49,55,61):
 state(f)
 c=S.camera
 row=[]
 for n in ['Redhead | Head','Narrator red wrapped gift','Gift wrapping-paper roll']:
  q=O[n]
  xyz=q.matrix_world.translation.copy()
  if n.endswith('Head'):xyz=sum((q.matrix_world@V(v) for v in q.bound_box),V((0,0,0)))/8
  elif n=='Narrator red wrapped gift':xyz+=u((0,0,h*.5))
  pp=world_to_camera_view(S,c,xyz)
  row.append({'subject':n,'visible':not q.hide_render,'ndc':[float(v) for v in pp]})
 points.append({'frame':f,'camera':c.name,'landmarks':row})
S.frame_set(0);b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(o.resolve()),compress=True,relative_remap=False)
o.with_suffix('.wrap.json').write_text(json.dumps({'basis':'actual native grip and projection after original 3D wrapping action; no render or source image copy','samples':proof,'camera_samples':points},indent=2)+'\n')
print('Original red wrapping carton/ribbon/real paper roll added; native only.')
