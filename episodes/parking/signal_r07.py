"""Original in-engine cutaway. The baby, parked rows and cue come from the live native scene; at this one V1 insert the crossing sedan's foreground sedan render visibility is excluded for this insert alone, avoiding its hard rectangular shadow in the close shot. The original physical vehicle/trajectory persists and all other views remain normal."""
import bpy as b
from mathutils import Vector as V
def apply(scene,version):
 if version!='V1':return
 mark,=tuple(x for x in scene.timeline_markers if x.frame==385);assert mark.camera and next((x for x in scene.timeline_markers if x.frame==422),None)
 c=b.data.cameras.new('Parking signal | isolated live hood insert');cam=b.data.objects.new('R07 • V1 visible pink left indicator',c);scene.collection.objects.link(cam);cam.parent=b.data.objects['Coupe • suspension']
 eye=V((.61,-4.06,1.92));focus=V((.54,-1.91,1.35));cam.location=eye;cam.rotation_euler=(focus-eye).to_track_quat('-Z','Y').to_euler()
 c.lens=20;c.sensor_fit='VERTICAL';c.sensor_height=30;c.clip_start=.025;c.clip_end=120;mark.camera=cam
 sedan=b.data.objects['Donor • sedan'];assert sedan.parent.name=='Departing compact • opens original space'
 for fr,val in [(1,True),(384,True),(385,False),(421,False),(422,True)]:
  sedan.hide_render=not val;sedan.keyframe_insert('hide_render',frame=fr,group='V1 insert • foreground matte')
 for fc in sedan.animation_data.action.fcurves:
  if fc.data_path=='hide_render':
   for k in fc.keyframe_points:k.interpolation='CONSTANT'
 lamp=b.data.objects['Blink • left signal'];orig=tuple(lamp.location)
 for fr,y in [(1,orig[1]),(384,orig[1]),(385,-2.068),(421,-2.068),(422,orig[1])]:
  lamp.location.y=y;lamp.keyframe_insert('location',index=1,frame=fr,group='V1 indicator • seated in lens')
 for fc in lamp.animation_data.action.fcurves:
  if fc.data_path=='location':
   for k in fc.keyframe_points:k.interpolation='CONSTANT'
 scene['r07_camera_scope']='V1 only native f385..421. Hood detail, fixed on the real suspension; foreground sedan excluded only within that insert; the lit lens remains seated on its real housing (native Y offset -0.078). All other viewpoints, state, scene staging, collisions, animation, lights and V2 unchanged.';scene.frame_set(1)
if __name__=='__main__':
 import os,sys
 s=b.context.scene;apply(s,'V1');out=sys.argv[sys.argv.index('--')+1];b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=os.path.abspath(out),compress=True,relative_remap=False)
