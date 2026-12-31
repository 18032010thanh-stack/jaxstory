'''Two targeted director changes only. Maintains every original V1 frame, V2 prior geography, and the native vehicle paths/parking impact.''' 
import bpy as b,math
from mathutils import Vector as V

def route_and_print(s):
 # Independent clean-reopen diagnosis found geometry intersections in the old
 # entry: brother and toy crossed at the same time. Change only the spectator
 # route, leaving both the car's path, wheels and cart physics undisturbed.
 f=lambda t:round(t*60)+1;son=b.data.objects['Son']
 for t,x,y in [(0,0,0),(37.90,0,0),(38.33,.95,.55),(38.82,2.55,1.18),(39.26,3.71,1.32),(39.58,4.27,1.10),(40.01,3.88,.56),(40.50,2.87,.18),(40.87,1.94,.04),(41.30,1.28,0),(44.18,1.28,0),(44.82,1.39,0),(46.18,1.39,0)]:
  son.delta_location=(x,y,0);son.keyframe_insert('delta_location',frame=f(t),group='Outside-right bay spectator route')
 for g in son.animation_data.action.fcurves:
  if g.data_path=='delta_location':
   for k in g.keyframe_points:k.interpolation='BEZIER';k.handle_left_type='AUTO_CLAMPED';k.handle_right_type='AUTO_CLAMPED'
 # Printed matte ink, not thick glossy extruded type on a tiny ID badge.
 matte=b.data.materials.new('Printed small type / near-black matte');matte.diffuse_color=(.009,.012,.017,1);matte.use_nodes=True;bs=matte.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=matte.diffuse_color;bs.inputs['Roughness'].default_value=.92;bs.inputs['Specular IOR Level'].default_value=.12
 for name in ('ID issuer','Credential holder','Permit number'):
  ob=b.data.objects[name];ob.data.offset=.0008;ob.data.extrude=.00045
  if name!='ID issuer':ob.data.materials[0]=matte
 s.frame_set(1)

def apply(s):
 F=lambda t:1+int(round(60*t))
 toy=b.data.objects['Coupe • suspension'];tag=b.data.objects['ID card • wrist-held origin'];grip=b.data.objects['Existing right palm / ID contact'];assert tag.constraints[0].target==grip
 markers={m.frame:m for m in s.timeline_markers};assert F(39.32) in markers and F(40.78) in markers and F(43.08) in markers
 s.timeline_markers.remove(markers[F(39.32)]);markers[F(40.78)].frame=F(41.20);s.timeline_markers.remove(markers[F(43.08)])
 def shot(name,start):
  opt=b.data.cameras.new(name);cam=b.data.objects.new(name,opt);s.collection.objects.link(cam);opt.lens=35;opt.sensor_fit='VERTICAL';opt.sensor_height=32;opt.clip_start=.06;opt.clip_end=320;m=s.timeline_markers.new(name,frame=F(start));m.camera=cam;return cam
 def pose(cam,fr,pos,aim):
  cam.location=V(pos);cam.rotation_euler=(V(aim)-V(pos)).to_track_quat('-Z','Y').to_euler();cam.keyframe_insert('location',frame=fr);cam.keyframe_insert('rotation_euler',frame=fr)
 def cubic(ob):
  for g in ob.animation_data.action.fcurves:
   for k in g.keyframe_points:k.interpolation='BEZIER';k.handle_left_type='AUTO_CLAMPED';k.handle_right_type='AUTO_CLAMPED'
 cam=shot('V2 final bay • overhead stays until four wheels settle',37.90)
 # Opening frame still contains the turn and empty original bay. The camera
 # eases toward its painted dividers, never through the brother or pickup.
 for t,pos,aim in [(37.90,(-3.5,-7.3,25.8),(-1.9,.05,.20)),(38.55,(-3.35,-6.35,24.60),(-1.35,1.35,.24)),(39.52,(-2.77,-5.0,23.20),(-.60,2.76,.23)),(40.18,(-2.25,-4.1,21.7),(-.13,3.98,.22)),(40.93,(-1.91,-3.68,21.05),(0,4.69,.22)),(41.20,(-1.80,-3.53,20.99),(0,4.83,.25))]:pose(cam,F(t),pos,aim)
 cubic(cam)
 # Wrist turns the document out of the shadow of the dash before facing it
 # towards the camera. Translation remains constrained to the actual palm.
 tag.rotation_mode='XYZ'
 for t,xx,yy,zz in [(0,-67,-9,-14),(42.64,-67,-9,-14),(42.85,-60,-7,-11),(43.03,-39,-4,-8),(43.25,-9,1,-3),(43.44,1,1,2),(43.64,0,0,0),(44.48,-1,-1,-1),(44.8,-5,0,2),(45.5,-15,0,5),(46.18,-18,0,4)]:
  tag.rotation_euler=[math.radians(x) for x in (xx,yy,zz)];tag.keyframe_insert('rotation_euler',frame=F(t))
 cubic(tag)
 cam=shot('V2 wrist reveal • real hand raises credential into focus',42.69);cam.data.lens=36
 def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
 for fr in list(range(F(42.69),F(44.79),4))+[F(44.79)-1]:
  s.frame_set(fr);t=(fr-1)/60;w=smooth((t-42.83)/.72);plate=tag.matrix_world@V((-.43,-.15,.25));seat=toy.matrix_world@V((.02,-.45,1.94));ctr=seat.lerp(plate,.19+.67*w);rel=V((.52-.32*w,-1.55,.36+.01*w)).normalized();orient=toy.matrix_world.to_quaternion()@rel;dist=(4.94-1.61*w)*cam.data.lens/cam.data.sensor_height;pose(cam,fr,ctr+orient*dist,ctr)
 cubic(cam);s.frame_set(1);s['parking_v2_patch']='R06: same bay / four wheels visible; credential lifted from the wrist'

if __name__=='__main__':
 import sys
 args=sys.argv[sys.argv.index('--')+1:];s=b.context.scene;apply(s);s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=args[0],compress=True)
