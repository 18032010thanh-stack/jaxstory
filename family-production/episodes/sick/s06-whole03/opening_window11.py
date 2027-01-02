"""Final source-aligned group blocking, all 166 native poses. Real screen-bounds targets and frozen true feet, with no rendered images. No duplicate actors, new faces or overlaid cards."""
import bpy as b,sys,math,json
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view as cproj
from pathlib import Path
J=Path(sys.argv[-1]).resolve();J.mkdir(parents=True,exist_ok=True);s=b.context.scene;o=s.objects;vl=b.context.view_layer;d=b.context.evaluated_depsgraph_get();c=s.camera;rig=o['DAD | R6'];arm=rig.pose.bones['Left Arm'];h=o['Left Hand | sculpt'];nb=['OldStarNeighbor','StripeNeighborKid','PolkaNeighbor','NightStripeFather'];prof={};scores=[]
def key(z,n,f,v):setattr(z,n,v);z.keyframe_insert(n,frame=f)
def vtx(z):
 ev=z.evaluated_get(d);me=ev.to_mesh();vx=[ev.matrix_world@v.co for v in me.vertices];ev.to_mesh_clear();return vx
def xy(p):u=cproj(s,c,p);return Vector((u.x,1-u.y))
def ray(u,v):
 fr=c.data.view_frame(scene=s);x=[q.x for q in fr];y=[q.y for q in fr];return(c.matrix_world.to_quaternion()@Vector((min(x)+u*(max(x)-min(x)),max(y)-v*(max(y)-min(y)),fr[0].z))).normalized()
for k in range(1041,1201):
 f=k-1040;s.frame_set(f);prof[k]={'arm':arm.matrix_basis.copy(),'cap':o['Dad ice relief band'].location.copy(),'nb':{w:o[w].location.copy()for w in nb}}
# Move two central full-body observers slightly towards opposite sides, with only their own separate true porch support underneath; no changes to crowd order, root z or reveal.
sp={'OldStarNeighbor':-.15,'StripeNeighborKid':-.55,'PolkaNeighbor':.62,'NightStripeFather':.14}
for w,dx in sp.items():o['window porch level for '+w].location.x+=dx
# Source window is physically open below its header. The cruciform divider in the previous generated room ran through their eyes; lower its crossbar towards the sill, retaining true geometry and space rather than hiding actors.
s.frame_set(46);ss=[v for v in o if v.name.startswith('sash')and v.type=='MESH'];hx=sorted([v for v in ss if v.dimensions.x>2.0 and v.dimensions.z<.6],key=lambda v:v.location.z)
if len(hx)>=3:
 mid=hx[len(hx)//2];mid.location.z-=1.42
for k in range(1041,1201):
 f=k-1040;s.frame_set(f);z=prof[k];key(o['Dad ice relief band'],'location',f,z['cap']+Vector((-.10,-.15,-.12)))
 if k>=1075:
  for w,dx in sp.items():key(o[w],'location',f,z['nb'][w]+Vector((dx,0,0)))
 if k>=1117:continue
 arm.matrix_basis=z['arm'];vl.update();last=100;usable=[];goaluv=Vector((.050,.536));direct=ray(*goaluv);eye=c.matrix_world.translation;rw=rig.matrix_world
 # Choose radial sphere roots by applying the candidate to the REAL skinned mesh and reading resulting optical palm center, rather than extrapolating from bind origins.
 orig=arm.matrix_basis.copy();old=rw@arm.matrix;sh=old.translation;vx=vtx(h);hc=sum(vx,Vector())/len(vx);V=hc-sh;along=(sh-eye).dot(direct);off=(eye+direct*along-sh).length;root=math.sqrt(max(0,V.length_squared-off*off))
 for factor in [-1.,1.,-.8,.8,-.55,.55,0.]:
  arm.matrix_basis=orig;vl.update();goal=eye+direct*(along+factor*root);q=V.rotation_difference(goal-sh);arm.matrix=rw.inverted()@Matrix.Translation(sh)@q.to_matrix().to_4x4()@Matrix.Translation(-sh)@old;vl.update();vs=vtx(h);x=xy(sum(vs,Vector())/len(vs));bounds=[xy(p)for p in vs];bx=min(t.x for t in bounds),max(t.x for t in bounds);score=(x-goaluv).length+max(0,.08-bx[1])*3+max(0,bx[0]-.04)
  usable.append((score,arm.matrix_basis.copy(),list(x),list(bx)))
 score,mat,at,bounds=min(usable,key=lambda v:v[0]);arm.matrix_basis=mat;arm.keyframe_insert('rotation_quaternion',frame=f);vl.update();scores.append([k,at,bounds,score])
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(J/'native.blend'),compress=True);(J/'actual-opening-hand-projection.json').write_text(json.dumps(scores,separators=(',',':')))
