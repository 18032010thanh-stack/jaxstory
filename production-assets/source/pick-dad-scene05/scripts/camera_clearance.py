"""Evaluate actual stored frame/subframe camera through whole source whips, including unchanged endpoints."""
import bpy as b,json,sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from guard import world_polygon,inside
S=b.context.scene;D=Path(sys.argv[sys.argv.index('--')+1]);D.mkdir(parents=True,exist_ok=True);S.frame_set(1);b.context.view_layer.update();d=b.context.evaluated_depsgraph_get();T=[]
for ob in S.objects:
 if ob.type!='MESH' or not ob.name.startswith(('West wall','Overhead door infill','Window top infill','Window under infill','Window right infill','Warm ceiling','White door lintel','Recessed white door','Outer white door jamb','Inner white door jamb','Red stained oak','SC07 own window wall','SC07 cream side wall','SC07 far cream witness wall','SC07 witness window white','SC03 Back cream wall','SC05 built adjoining cream wall','Built solid table top','Blue cloth / hanging front','Blue cloth / left side','Blue cloth / right side','Own red padded swivel chair back','Sofa hardwood base','Sofa tall frame','SC07 bookcase upright','SC07 bookcase shelf','SC07 bookcase rear wood','SC07 black lamp base','SC07 slim black lamp pole','SC07 warm lamp shade','S03 own right window wall','S03 own white window vertical rail','S03 real white window horizontal rail','SC07 own source window exterior foliage','Picket','Fence rail','Built out-facing adjacent house wall')):continue
 v,p=world_polygon(ob,d);T.append((ob.name,BVHTree.FromPolygons(v,p),[(min(q[i]for q in v),max(q[i]for q in v))for i in range(3)]))
fail=[];checked=0
for first,last in ((1327,1335),(1454,1460)):
 for f in range(first,last+1):
  for sub in range(12):
   if f==last and sub:break
   S.frame_set(f-1179,subframe=sub/12);b.context.view_layer.update();pt=S.camera.matrix_world.translation.copy();checked+=1
   for name,Tb,bb in T:
    if all(a+.003<pt[i]<z-.003 for i,(a,z)in enumerate(bb)) and inside(Tb,pt):fail.append(dict(f=f,subframe=sub/12,solid=name))
(D/'actual_camera_sweep.json').write_text(json.dumps(dict(count=checked,fail=fail),indent=2)+'\n');print('ACTUAL native + subframe camera sweep',checked,'fail',fail[:10],flush=True);assert not fail
