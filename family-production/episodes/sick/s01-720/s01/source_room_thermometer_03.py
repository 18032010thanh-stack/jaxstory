"""Source-grounded S01 whole room right-side extension. No changed actors or camera. Correct thermometer visibility at exact source hard cut F206. Native data authoring only."""
import bpy as b,sys
from mathutils import Vector
from pathlib import Path
s=b.context.scene;o=s.objects;dst=Path(sys.argv[-1]);assert s.frame_start==1 and s.frame_end==184
# The authentic Dad and younger-brother occupy world x through 10.8371. Move both actual
# right-wall skins +1.8 units (nearest x11.15), keeping source camera and bodies exactly.
DX=1.8
for n in ('bedroom side wall.001','outer bedroom side wall 1'):
 z=o[n];assert not z.parent and not z.animation_data;z.location.x+=DX
# Extend the real room shell and existing floor strips on this side only. Preserve every left edge.
def world_aabb(z):
 v=[z.matrix_world@Vector(p)for p in z.bound_box];return [min(t.x for t in v),max(t.x for t in v)]
def to_right(z,dx):
 assert not z.parent and not z.animation_data and abs(z.rotation_euler.x)+abs(z.rotation_euler.y)+abs(z.rotation_euler.z)<1e-5
 lo,hi=world_aabb(z);assert hi>9.3;z.scale.x*=1+dx/(hi-lo);z.location.x+=dx/2
fixed=('blue wall north','blue wall north crown','blue wall north skirting','back room return','upper blue wall','back crown','ceiling over entire bedroom','bedroom extended maple subfloor','room subfloor')
for n in fixed:to_right(o[n],DX)
boards=[]
for z in o:
 if z.name.startswith('floorboard '):
  lo,hi=world_aabb(z)
  if hi>9.45:
   assert lo>4 and hi<9.6;to_right(z,DX);boards.append(z.name)
assert len(boards)>=12,'missing real right-edge floor strips'
# Source F204/205 retain mouth thermometer during family wide. F206 initiates pillow cut;
# F206 onward it is absent. Keep exact object inventory/transform and alter only render visibility.
ther=[z for z in o if ('thermometer' in z.name.lower() and z.type=='MESH')];assert len(ther)>=7
for k in range(184):
 for z in ther:
  z.hide_render=k<32 or k>=103;z.keyframe_insert(data_path='hide_render',frame=k+1)
s.frame_set(1);b.context.view_layer.update();b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(dst),compress=True);print('Room extension complete with',len(boards),'native existing floor strips; corrected',len(ther),'thermometer mesh visibilities. No render.')
