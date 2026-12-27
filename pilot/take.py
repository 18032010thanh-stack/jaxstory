import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from motion import *
args=sys.argv[sys.argv.index('--')+1:]
scene=args[0]
sets={'offer':[(0,10,offer)],'pull':[(0,4.25,tug),(4.25,5.52,dave),(5.52,6.48,wave),(6.48,7,dave)],'snap':[(0,4,breakout)],'grief':[(0,9,grief)]}
for x,y,fun in sets[scene]:
 frames=[int(float(q)*24) for q in args[1:]] if len(args)>1 else range(round(x*24),round(y*24))
 frames=[i for i in frames if round(x*24)<=i<round(y*24)]
 if not frames:continue
 action=fun()
 for i in frames:
  action(i/24)
  if len(args)==1 and i%2 and not any(l<=i/24<=r for l,r in {"offer":[(.83,1.72),(5.5,6.8)],"pull":[(2.8,4.5)],"snap":[(1.1,2.45)],"grief":[(0,1.2),(3.5,5.2)]}[scene]):
   import shutil
   shutil.copy(base/"frames"/("%04d.png"%(i-1)),base/"frames"/("%04d.png"%i));continue
  if len(args)>1:
   st.S.render.resolution_percentage=45
  st.S.render.filepath=str(base/'frames'/('%04d.png'%i))
  b.ops.render.render(write_still=True)
