import bpy as b,json,sys,math,itertools
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view as pc
s=b.context.scene;o=s.objects;d=b.context.evaluated_depsgraph_get();A=o['Dad couch stack ANCHOR'];top=o['Dad couch stack folded 07'];D=Path(sys.argv[-1]);D.mkdir(exist_ok=True,parents=True);r=[];cache={}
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

# Smallest true nonintersecting change to the second top layer; all other folds and the wrist/bell remain as authored.
for cost,dx,dy in sorted([(abs(dx-1)+abs(dy)*.8,dx,dy)for dx,dy in itertools.product([1.,.98,.96,.94,.92,.90,.88,.86],[0.,-.04,-.08,-.12,-.16,-.20,-.24,-.28,.04,.08,.12])]):
 vv=[Vector((ctr.x+(p.x-ctr.x)*dx,p.y+dy,p.z))for p in v];bb=bbox(vv);tr=BVHTree.FromPolygons(vv,f)
 if any(tr.overlap(t)for row in cache.values()for n,bx,t in row if crosses(bb,bx)):continue
 best=(dx,dy);break
assert best, 'unable to position folded row without remaining collisions'
dx,dy=best;top.scale.x*=dx;top.location.y+=dy/A.matrix_world.to_scale().y;b.context.view_layer.update();bc=bbox(mesh(top)[0]);neighbors=[bbox(mesh(o['Dad couch stack folded %02d'%n])[0])for n in (6,8)];over=[[min(bc[i][1],bb[i][1])-max(bc[i][0],bb[i][0])for i in [0,1]]for bb in neighbors];assert all(min(x)>.05 for x in over)
def extend_lounge_front():
 for nm in ['room subfloor']+['floorboard '+str(i)for i in range(6)]:
  z=o[nm];assert not z.parent and not z.animation_data and abs(z.rotation_euler.x)+abs(z.rotation_euler.y)+abs(z.rotation_euler.z)<1e-5
  y=[(z.matrix_world@Vector(x)).y for x in z.bound_box];lo,hi=min(y),max(y);assert -8.01<lo< -7.98 and hi>lo
  z.scale.y*=1+.75/(hi-lo);z.location.y-=.375
 b.context.view_layer.update()
extend_lounge_front()
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str((D/'native.blend').resolve()),compress=True);(D/'verified-second-row-and-wrist.json').write_text(json.dumps({'actual_all160_no_handbell_actor_contacts':True,'relative_dx':dx,'world_dy':dy,'connected_stack_support_xy':over}))
