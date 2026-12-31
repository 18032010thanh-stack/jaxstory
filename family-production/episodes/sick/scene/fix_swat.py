"""Provide a visible approach, one contact and a release on source clock. No render."""
import bpy as b,math,pathlib
from mathutils import Vector
s=b.context.scene;o=s.objects;j=pathlib.Path.cwd()/'job';sl=o['sick.pink-slipper.anchor'];g=o['sick.germ.callback']
# Source screen left hand carries the pink slipper in front, impacts the incoming germ at f54; its canonical mesh is named 'Left Arm'.
sl.parent=o['Mom Left Arm'];sl.location=(-.12,-.09,-1.87);sl.rotation_euler=(0,math.radians(-13),0)
for f in range(47,71):
 s.frame_set(f);u=min(1,max(0,(f-47)/14));e=u*u*(3-2*u)
 # World X thrust produced by rotation, not a translated limb.
 for side,angles in [('Left Arm',(-14-65*e,14+43*e,-8+15*e)),('Right Arm',(-5,-9,0))]:
  p=o['Mom '+side];p.rotation_euler=tuple(map(math.radians,angles));p.keyframe_insert('rotation_euler',frame=f)
 # Slightly anticipatory eye/head aim to see the inbound ball; retain front profile in camera.
 p=o['Mom Head'];p.rotation_euler=(math.radians(-3-3*e),0,math.radians(8-16*e));p.keyframe_insert('rotation_euler',frame=f)
 b.context.view_layer.update();sole=o['cream felt sole'].matrix_world.translation.copy()
 # Move germ from left, along a smooth confidence-increasing approach to the OUTER felt, and then away/out.
 if f<=54:
  t=(54-f)/7; offset=Vector((-.64-2.0*t,-.16-.50*t,.02+.76*t))
 else:
  t=(f-54)/6; offset=Vector((-.64-2.85*t,-.16-.35*t,.02+1.8*t+.23*t*t))
 g.scale=(.8,)*3;g.location=sole+offset;g.keyframe_insert('location',frame=f);g.keyframe_insert('scale',frame=f)
 # Source hit deflects and spins the cartoon projectile, not through Mom.
 g.rotation_euler=(.2,math.radians(13*(f-54)),.18);g.keyframe_insert('rotation_euler',frame=f)
# For the descending part turn her head towards camera slightly, keeping body side-on, for real exposed face pixels.
for f in range(1,47):
 s.frame_set(f);head=o['Mom Head'];head.rotation_euler.z+=math.radians(-13);head.keyframe_insert('rotation_euler',frame=f)
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(j/'native.blend'),compress=True)
