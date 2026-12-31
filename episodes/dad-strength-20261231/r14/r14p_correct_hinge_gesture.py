import os
import bpy as B,math,json
from pathlib import Path
from mathutils import Vector as V,Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
P=Path(os.environ['DAD_ART_ROOT']);s=B.context.scene;D=B.data.objects['DAD | R6'];Son=B.data.objects['Son'];C=s.camera;door=B.data.objects['DS.opening fridge door'];gr=B.data.objects['DS.fridge grip'];rh=B.data.objects['R14.weak sculpt Right Hand'];lh=B.data.objects['R14.weak sculpt Left Hand']
# Real source refrigerator front hinges at left and both handles on right. Mirror the native episode door construction
# about its closed panel center (not a screen flip); same closed panel and prop continuity across first and last room shots.
door.location.x=1.27
for ob in door.children:ob.location.x*=-1
for fc in door.animation_data.action.fcurves:
 if fc.data_path=='rotation_euler' and fc.array_index==2:
  for p in fc.keyframe_points:p.co[1]*=-1;p.handle_left[1]*=-1;p.handle_right[1]*=-1
# Source top freezer also has the vertical silver handle, above lower door handle.
source=gr.copy();source.data=gr.data.copy();s.collection.objects.link(source);source.name='R14 true freezer vertical grip';s.frame_set(1);B.context.view_layer.update();source.parent=None;source.matrix_world=gr.matrix_world.copy();source.location.z=7.31;source.scale.z*=.62
# Source fridge has small red heart, not a bulb. Heart stays on same rigid left-hinged door.
old=B.data.objects.get('DS.magnet')
if old:
 old.hide_render=True;f=B.data.curves.new('R14 source red heart','FONT');f.body='♥';f.align_x='CENTER';f.align_y='CENTER';f.size=.43;f.extrude=.008;f.resolution_u=4;o=B.data.objects.new(f.name,f);s.collection.objects.link(o);o.parent=door;o.location=old.location.copy();o.location.y-=.035;o.rotation_euler=(math.pi/2,0,0);f.materials.append(old.data.materials[0])
# Source shelves warm pale cream, not dark cyan. Mark only cavity interior materials, no whole-scene tint.
for name,rgba in [('DS.icebox inlet',(.73,.68,.46,1)),('DS.shelf seafoam rim',(.65,.64,.57,1))]:
 m=B.data.materials.get(name)
 if m:m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=rgba
def center(o):
 e=o.evaluated_get(B.context.evaluated_depsgraph_get());q=[e.matrix_world@V(v) for v in e.bound_box];return sum(q,V((0,0,0)))/8
def exact(o):
 d=B.context.evaluated_depsgraph_get();e=o.evaluated_get(d);m=e.to_mesh();q=[e.matrix_world@v.co for v in m.vertices];f=[p.vertices[:] for p in m.polygons];e.to_mesh_clear();return q,f
def pc(o):q,_=exact(o);return sum(q,V((0,0,0)))/len(q)
def aim(pb,o,t):
 inv=D.matrix_world.inverted();p=pb.head.copy();a=inv@pc(o)-p;b=inv@t-p
 if a.length>.01 and b.length>.01:
  q=a.rotation_difference(b);pb.matrix=Matrix.Translation(p)@q.to_matrix().to_4x4()@Matrix.Translation(-p)@pb.matrix;pb.keyframe_insert(data_path='rotation_quaternion',frame=s.frame_current);B.context.view_layer.update()
# Actor moves only as physical source blocking to the correct handle on opposite side of same closed prop. Save original pose
# positions before altering F-curves to prevent accidental cumulative translation.
loc={}
for f in range(106):s.frame_set(f+1);loc[f]=D.location.copy()
grip_receipts=[]
for f in range(106):
 s.frame_set(f+1);D.location=loc[f]+V((3.35,-.65,0));D.keyframe_insert(data_path='location',frame=f+1);B.context.view_layer.update()
 if f<76:
  tar=center(gr);tar.y-=.07;tar.x-=.10;tar.z=max(tar.z-.55,min(tar.z+.55,pc(rh).z));pb=D.pose.bones['Right Arm']
  for n in range(4):
   aim(pb,rh,tar);delta=tar-pc(rh);D.location.x+=.85*delta.x;D.location.y+=.85*delta.y;B.context.view_layer.update()
  D.keyframe_insert(data_path='location',frame=f+1);v,_=exact(rh);q,faces=exact(gr);tree=BVHTree.FromPolygons(q,faces);gap=min(tree.find_nearest(p)[3] for p in v);grip_receipts.append({'ordinal':f,'actual_real_palm_to_handle_surface_gap':gap})
 else:
  # The failed pull leaves him seated, arms still reaching upward toward correct fridge face in source.
  pr=D.pose.bones['Right Arm'];pl=D.pose.bones['Left Arm'];p0=D.matrix_world@pr.head;p1=D.matrix_world@pl.head;aim(pr,rh,p0+V((2.10,.45,2.0)));aim(pl,lh,p1+V((1.90,.30,1.95)))
# Real source Son final arm gesture screen-left raised, screen-right pointing outward. Door now opens away to left.
def ep(name):return next(o for o in Son.children if o.type=='EMPTY' and name+' Arm' in o.name)
def pm(name):
 o=ep(name);h=B.data.objects['Son | '+name+' Arm'];a,_=exact(h);p=o.matrix_world.translation;q=sorted(a,key=lambda v:(v-p).length,reverse=True)[:max(1,len(a)//3)];return sum(q,V((0,0,0)))/len(q)
def to(name,t):
 o=ep(name);p=o.matrix_world.translation.copy();a=pm(name)-p;b=V(t)-p
 if a.length>.01 and b.length>.01:o.matrix_world=Matrix.Translation(p)@a.rotation_difference(b).to_matrix().to_4x4()@Matrix.Translation(-p)@o.matrix_world;o.keyframe_insert(data_path='rotation_quaternion',frame=s.frame_current);B.context.view_layer.update()
for f in range(236,297):
 s.frame_set(f+1);u=max(0,min(1,(f-236)/20));u=u*u*(3-2*u);turn=max(0,min(1,(f-260)/11));turn=turn*turn*(3-2*turn)
 Son.location=(5.63-.58*u,-1.0-2.7*u,2.76);Son.rotation_euler.z=math.radians(-62)*(1-turn);Son.keyframe_insert(data_path='location',frame=f+1);Son.keyframe_insert(data_path='rotation_euler',frame=f+1);B.context.view_layer.update()
 if f<258:
  to('Left',center(gr));p=ep('Right').matrix_world.translation;to('Right',p+V((.31,-.04,-1.45)))
 else:
  p=ep('Left').matrix_world.translation;q=ep('Right').matrix_world.translation;to('Left',p+V((-.38,-.34,1.45*turn-.1)));to('Right',q+V((1.48,-.26,.05+.15*turn)))
# New source-matched camera coordinates, show clock/empty cabinet/actor together. Source closed door camera shows long right
# foreground countertop and side pose; keep camera movement limited at real source cuts.
def pts(actor):
 dp=B.context.evaluated_depsgraph_get();q=[]
 for ob in actor.children_recursive:
  if ob.type=='MESH' and not ob.hide_render:
   eo=ob.evaluated_get(dp);q.extend(eo.matrix_world@V(v) for v in eo.bound_box)
 return q
def fit(g,actor,az,el,h,x,y,foc):
 s.frame_set(g+1);B.context.view_layer.update();q=pts(actor);mid=V([(min(p[i] for p in q)+max(p[i] for p in q))/2 for i in range(3)]);az,el=map(math.radians,(az,el));dv=V((math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),math.sin(el)));ro=(-dv).to_track_quat('-Z','Y');rt=ro@V((1,0,0));up=ro@V((0,1,0));lens=foc/36;dist=(max(up.dot(p) for p in q)-min(up.dot(p) for p in q))*lens/h;shift=V((0,0,0))
 for i in range(8):
  orig=mid+dv*dist+shift;z0=[p-orig for p in q];xy=[(.5+t.dot(rt)*lens*1.7777778/(-t.dot(dv)),.5-t.dot(up)*lens/(-t.dot(dv))) for t in z0];l,r,t,b=min(t[0] for t in xy),max(t[0] for t in xy),min(t[1] for t in xy),max(t[1] for t in xy);dist*=max(.6,min(1.5,(b-t)/h));s0=dist/lens;shift+=rt*((l+r)/2-x)*s0*.5625*.9+up*(y-(t+b)/2)*s0*.9
 return g+1,orig,ro.to_euler(),foc
# Keep distinct original camera cuts. Long marble counter naturally on right with camera facing from left.
args=[(0,D,-123,9,.64,.31,.48,27),(24,D,-123,9,.64,.31,.48,27),(49,D,-123,9,.64,.31,.48,27),(50,D,-130,20,.70,.40,.55,27),(74,D,-130,20,.70,.40,.55,27),(84,D,-130,20,.49,.41,.61,27),(105,D,-130,20,.47,.41,.61,27),(236,Son,-93,9,.45,.66,.55,25),(260,Son,-93,9,.45,.66,.55,25),(276,Son,-93,9,.45,.66,.55,25),(296,Son,-93,9,.45,.66,.55,25)]
keys=[fit(*a) for a in args]
for fc in C.animation_data.action.fcurves:
 if fc.data_path in ['location','rotation_euler']:
  for p in list(fc.keyframe_points)[::-1]:
   if p.co.x<=106 or 237<=p.co.x<=297:fc.keyframe_points.remove(p)
if C.data.animation_data:
 for fc in C.data.animation_data.action.fcurves:
  if fc.data_path=='lens':
   for p in list(fc.keyframe_points)[::-1]:
    if p.co.x<=106 or 237<=p.co.x<=297:fc.keyframe_points.remove(p)
for f,p,r,mm in keys:C.location=p;C.rotation_euler=r;C.data.lens=mm;C.keyframe_insert(data_path='location',frame=f);C.keyframe_insert(data_path='rotation_euler',frame=f);C.data.keyframe_insert(data_path='lens',frame=f)
for f in C.animation_data.action.fcurves:
 for p in f.keyframe_points:p.interpolation='LINEAR'
# Audit *every* source ordinal of Son final shot via head/torso physical ray; keep visibility solved through entire beat.
vis=[]
for f in range(236,297):
 s.frame_set(f+1);B.context.view_layer.update();ds=[]
 for name in ['Son | Head','Son | Torso','Son | Left Arm','Son | Right Arm']:
  t=center(B.data.objects[name]);d=t-C.location;orig=C.location.copy();length=d.length;g=B.context.evaluated_depsgraph_get();oc=None
  for nn in range(8):
   hit,p,n,i,o,m=s.ray_cast(g,orig,d.normalized(),distance=length+.10)
   if not hit:break
   if o.hide_render:distance=(p-orig).length+.014;length-=distance;orig=p+d.normalized()*.014;continue
   oc=o.name;break
  ds.append({'landmark':name,'visible_same_actor':oc is None or oc.startswith('Son') or (oc and B.data.objects.get(oc) in Son.children_recursive),'first_surface':oc})
 vis.append({'ordinal':f,'landmarks':ds})
s.frame_set(25);B.context.preferences.filepaths.save_version=0;B.ops.file.pack_all();B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R14P.blend'),compress=True,relative_remap=False)
(P/'qa/R14P_grip_and_outro_physical.json').write_text(json.dumps({'grip':grip_receipts,'source_outro_every_frame_ray':vis},indent=2))

