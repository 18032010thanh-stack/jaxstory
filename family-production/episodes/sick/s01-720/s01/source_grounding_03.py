"""Keep rigid donor limb geometry; move an entire standing root to actual source-floor support. No pose bend or render."""
import bpy as b,sys
from pathlib import Path
s=b.context.scene;o=s.objects;dst=Path(sys.argv[-1]);assert s.frame_start==1 and s.frame_end==184
# Source family wide to end, stationary visible feet. Redhead both feet west of raised rug
# seam; younger Brother lowered to actual floor boards instead of inherited artificial rug height.
P={}
for k in range(61,184):
 s.frame_set(k+1);P[k]={n:o[n].location.copy()for n in ('Brother','Redhead')}
for k,vs in P.items():
 for n,v in vs.items():
  if n=='Brother':v.z-=.120
  else:v.x-=.43
  z=o[n];z.location=v;z.keyframe_insert(data_path='location',frame=k+1)
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(dst),compress=True);print('Source standing roots placed on true floor; no change to native parts, limb rotations or camera.')
