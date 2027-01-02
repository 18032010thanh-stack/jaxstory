"""Fit the authentic top folded quilt in 3D to source width (about 75% of portrait at F2172), genuinely behind palms and in front of the couch, to remove latent intersections. Compare actual evaluated triangles over EVERY active pose, preserve a level stack supported on underlying layer."""
import bpy as b,json,sys,math,itertools
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view as pc
s=b.context.scene;o=s.objects;d=b.context.evaluated_depsgraph_get();A=o['Dad couch stack ANCHOR'];top=o['Dad couch stack folded 08'];D=Path(sys.argv[-1]);D.mkdir(exist_ok=True,parents=True);r=[];cache={}
def mesh(z):
 ev=z.evaluated_get(d);m=ev.to_mesh();vx=[ev.matrix_world@p.co for p in m.vertices];ff=[tuple(q.vertices)for q in m.polygons];ev.to_mesh_clear();return vx,ff
def bbox(v):return tuple((min(p[i]for p in v),max(p[i]for p in v))for i in (0,1,2))
def crosses(x,y):return all(a[0]<=b[1]and b[0]<=a[1]for a,b in zip(x,y))
actors=['Right Leg | sculpt','Left Leg | sculpt','Left Arm | sculpt','Right Arm | sculpt','Right Hand | sculpt','Left Hand | sculpt','Pal Hair | 63690008','Torso | sculpt','cough sign wood stick','handbell wood handle','bell flared brass']
for k in range(1041,1201):
 s.frame_set(k-1040);row=[]
 for n in actors:
  ob=o[n]
  if ob.hide_render:continue
  vx,ff=mesh(ob);bo=bbox(vx);row.append((n,bo,BVHTree.FromPolygons(vx,ff)))
 cache[k]=row
s.frame_set(46);v,f=mesh(top);ctr=sum(v,Vector())/len(v);old=bbox(v);fit=[];best=None;idx=0
for cost,x,y,sy,dy in sorted([(abs(x-.68)*2+abs(y-.60)*.22+abs(sy-.95)*.18+abs(dy)*2,x,y,sy,dy)for x,y,sy,dy in itertools.product([.60,.64,.68,.71,.75],[-1.0,-.7,-.4,.25,.5,.75,1.0,1.25,1.50],[.69,.85,1.0],[0.])]):
 vv=[Vector((ctr.x+(p.x-ctr.x)*x,p.y*sy+y+ctr.y*(1-sy),p.z+dy))for p in v];bb=bbox(vv);over={};tr=BVHTree.FromPolygons(vv,f)
 for k,row in cache.items():
  for n,bx,t in row:
   if crosses(bb,bx):
    z=tr.overlap(t)
    if z:over.setdefault(n,[]).append([k,len(z)])
 if len(fit)<6:fit.append([cost,x,y,sy,dy,{n:len(z) for n,z in over.items()}])
 if not over:
  shape=[pc(s,s.camera,p)for p in vv];u=[p.x for p in shape];vtop=[1-p.y for p in shape];best=[x,y,sy,dy,bb,cost,min(u),max(u),min(vtop),max(vtop)];break
if best is None:raise RuntimeError(('no clear source-fit top quilt',fit))
x,y,sy,dy,_,_,*_=best;top.scale.x*=x;top.scale.y*=sy;top.location.y+=y/A.matrix_world.to_scale().y;top.location.z+=dy/A.matrix_world.to_scale().z
# Mid rows taper gradually at the same support plane, like the progressively wider colored covers in the original. Leave their actual depth and true body clearance unchanged.
for i,v in [(7,.80),(6,.87),(5,.91),(4,.95),(3,.98)]:
 q=o['Dad couch stack folded %02d'%i];q.scale.x*=v
# Top may be shifted in depth but must remain supported: with the smaller prior folded footprint, roll top rearwards only while actual lower row touches it.
b.context.view_layer.update();bn=bbox(mesh(top)[0]);bn7=bbox(mesh(o['Dad couch stack folded 07'])[0]);overxy=[min(bn[i][1],bn7[i][1])-max(bn[i][0],bn7[i][0])for i in [0,1]]
assert min(overxy)>.05,('unsupported fabric fold',best,overxy,bn,bn7)
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str((D/'native.blend').resolve()),compress=True);(D/'true-160-fitted-top.json').write_text(json.dumps({'fit':best,'rejected':fit,'actual support XY':overxy,'old_bounds':old,'new_bounds':bn,'underlying':bn7}))
