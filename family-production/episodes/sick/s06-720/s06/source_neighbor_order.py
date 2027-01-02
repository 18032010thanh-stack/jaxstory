"""Original real F2172 window: from left OldStar, smaller Stripe child, red-haired Polka, striped Father partially behind yellow bell. Own true foot-height decks under each, never through another role."""
import bpy as b,json,sys,math
from pathlib import Path
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view as proj
J=Path(sys.argv[-1]);J.mkdir(exist_ok=True,parents=True);s=b.context.scene;o=s.objects;d=b.context.evaluated_depsgraph_get()
# Values measured from F2172 source: window gap x≈.18..82. Height and free stagger preserve honest original face/torso proportions.
spots={'OldStarNeighbor':(.195,.423,11.8),'StripeNeighborKid':(.327,.447,9.35),'PolkaNeighbor':(.626,.432,9.93),'NightStripeFather':(.780,.416,12.10)}
def geometry(z):
 a=z.evaluated_get(d);m=a.to_mesh();ret=[a.matrix_world@q.co for q in m.vertices];a.to_mesh_clear();return ret
def point(p):
 q=proj(s,s.camera,p);return Vector((q.x,1-q.y))
s.frame_set(46);changes={};decks={};traject={}
for w,(ux,uy,y) in spots.items():
 rt=o[w];verts=geometry(o[w+' | Head']);ctr=sum(verts,Vector())/len(verts);shift=Vector((0,y-rt.location.y,0));goal=Vector((ux,uy))
 for _ in range(5):
  a=ctr+shift;uv=point(a);dx=(point(a+Vector((.02,0,0)))-uv)*50;dz=(point(a+Vector((0,0,.02)))-uv)*50;ds=Matrix(((dx.x,dz.x),(dx.y,dz.y))).inverted()@(goal-uv);shift+=Vector((ds.x,0,ds.y))
 changes[w]=shift
for k in range(1041,1207):
 s.frame_set(k-1040);traject[k]={w:o[w].location.copy()+v for w,v in changes.items()}
for k in range(1041,1207):
 f=k-1040;s.frame_set(f)
 for w,v in traject[k].items():o[w].location=v;o[w].keyframe_insert('location',frame=f)
# Fit each support under all 126 genuinely present evaluated footprints—not a large generic box that crosses an adjacent character.
box={w:[float('inf'),float('inf'),float('inf'),-float('inf'),-float('inf')]for w in spots}
for k in range(1075,1201):
 s.frame_set(k-1040)
 for w,bb in box.items():
  vs=geometry(o[w+' | Left Leg'])+geometry(o[w+' | Right Leg']);bb[0]=min(bb[0],min(z.x for z in vs));bb[1]=min(bb[1],min(z.y for z in vs));bb[2]=min(bb[2],min(z.z for z in vs));bb[3]=max(bb[3],max(z.x for z in vs));bb[4]=max(bb[4],max(z.y for z in vs))
for w,(lo,ly,bot,hi,hy) in box.items():
 z=o['window porch level for '+w];height=bot-.008;z.dimensions=(hi-lo+.10,hy-ly+.10,height);z.location=((lo+hi)/2,(ly+hy)/2,height/2)
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str((J/'native.blend').resolve()),compress=True);(J/'source-neighbor-silhouette-order.json').write_text(json.dumps({'clock':'F2150 first four, F2172 expanded window comparison (from original video)','target':spots,'changes':{k:list(v)for k,v in changes.items()},'true_foot_126':box},indent=1))
