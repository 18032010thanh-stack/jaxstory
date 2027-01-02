"""Source-motivated same family/positions with actual anatomical separation, inside a whole 184-pose production scene, not an image preview."""
import bpy as b,sys,json
from pathlib import Path
s=b.context.scene;dest=Path(sys.argv[-1]);dest.mkdir(parents=True,exist_ok=True);w=['BabySister','Redhead','Brother'];src={}
for n in range(184):
 s.frame_set(n+1);src[n]={name:s.objects[name].location.copy()for name in w}
for n,vs in src.items():
 s.frame_set(n+1)
 for who,o in vs.items():
  p=o.copy();ob=s.objects[who]
  if n<=31 and who in ['Redhead','Brother']:
   # Original two boys recoil on either side AND behind Mom, not through her mouth/torso.
   p.x+=(.24 if who=='Brother' else -.18);p.y+=1.15 if who=='Brother' else .65
  elif n>=61 and who=='BabySister':
   # Visible white-headed baby is right beside Mom's right bedpost, left of Dad. Later she's hidden behind the side of bed, not put inside Dad.
   p.x=3.60;p.y=1.63 
  elif n>=103 and who=='Brother':
   # In Dad's close shot he stays at the right border; foreground still has the real pillow and both of Dad's hands.
   p.x=8.68;p.y=max(6.08,p.y)
  else:continue
  ob.location=p;ob.keyframe_insert('location',frame=n+1)
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str((dest/'native.blend').resolve()),compress=True)
