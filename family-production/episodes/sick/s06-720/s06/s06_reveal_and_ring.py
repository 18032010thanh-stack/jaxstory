"""Lift the authentic four neighbors with their true platforms/raised living opening. Ring an inverted brass handbell using Dad's actual right hand, above blanket on the screen-right side. Data-only."""
import bpy as b,sys,math,json,itertools
from mathutils import Vector,Matrix,Euler
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as proj
from pathlib import Path
J=Path(sys.argv[-1]);J.mkdir(parents=True,exist_ok=True);s=b.context.scene;o=s.objects;vl=b.context.view_layer;dg=b.context.evaluated_depsgraph_get();c=s.camera;dad=o['DAD | R6'];P=o['Dad left gold handbell'];brass=o['bell flared brass'];hand=o['Right Hand | sculpt'];handle=o['handbell wood handle'];pb=dad.pose.bones['Right Arm'];neigh=['NightStripeFather','PolkaNeighbor','StripeNeighborKid','OldStarNeighbor'];r=[]
def key(z,prop,f,v):setattr(z,prop,v);z.keyframe_insert(prop,frame=f)
def geo(ob):
 e=ob.evaluated_get(dg);m=e.to_mesh();v=[e.matrix_world@p.co for p in m.vertices];ff=[tuple(u.vertices)for u in m.polygons];e.to_mesh_clear();return v,ff
def tree(ob):v,ff=geo(ob);return BVHTree.FromPolygons(v,ff)
def projected(ob):return [(lambda q:(q.x,1-q.y))(proj(s,c,p))for p in geo(ob)[0]]
def dir_at(u,v):
 z=c.data.view_frame(scene=s);mn=[min(q[i]for q in z) for i in [0,1]];mx=[max(q[i]for q in z) for i in [0,1]];return(c.matrix_world.to_quaternion()@Vector((mn[0]+(mx[0]-mn[0])*u,mx[1]-(mx[1]-mn[1])*v,z[0].z))).normalized()
# Preserve the full window height and opening while raising its sill and genuine four support decks. The new lower wall ends at the sill; it never occludes any actor behind the original aperture.
lift=2.58
for z in o:
 if z.name.startswith(('sash','curtain fold','curtain rod')) or z.name=='living high header':z.location.z+=lift
 if z.name.startswith('curtain fold'):
  if z.type=='MESH':z.data.materials[0]=b.data.materials['yellow']
z=o['green living sill'];height=z.dimensions.z;z.dimensions.z=height+lift;z.location.z+=lift/2
# Connect prior room lip to new high header; maintain real hole below new header.
z=o['continuous living upper green field'];z.location.z+=lift
for nm in ['green living left return','green living right return']:
 z=o[nm];h=z.dimensions.z;z.dimensions.z=h+lift;z.location.z+=lift*.5
base={}
for k in range(1041,1201):
 s.frame_set(k-1040);base[k]={'bone':pb.matrix_basis.copy(),'locations':[o[z].location.copy()for z in neigh]}
for n in neigh:
 z=o['window porch level for '+n];h=z.dimensions.z;z.dimensions.z=h+lift;z.location.z+=lift*.5
for k in range(1041,1201):
 f=k-1040;s.frame_set(f)
 if k>=1079:
  for z,ori in zip(neigh,base[k]['locations']):key(o[z],'location',f,ori+Vector((0,0,lift)))
 pb.matrix_basis=base[k]['bone'];vl.update();rw=dad.matrix_world.copy();mw=rw@pb.matrix;sh=mw.translation.copy();hh,ff=geo(hand);center=sum(hh,Vector())/len(hh);length=(center-sh).length;eye=c.matrix_world.translation
 if k<1117:
  u=.875 if k<1078 else .812;v=.545 if k<1078 else .518
 elif k<1147:u=.943;v=.548
 else:u=.711;v=.477
 # source head/shoulder rhythm: short pivoted ring, no arm-length stretching.
 v+=.014*math.sin((k-1041)*.57);line=dir_at(u,v);gg=(sh-eye).dot(line);perp=(eye+line*gg-sh).length;tt=gg-math.sqrt(max(0,length*length-perp*perp));sought=eye+line*tt;q=(center-sh).rotation_difference(sought-sh);pb.matrix=rw.inverted()@Matrix.Translation(sh)@q.to_matrix().to_4x4()@Matrix.Translation(-sh)@mw;pb.keyframe_insert('rotation_quaternion',frame=f);vl.update()
 now,ff=geo(hand);ht=BVHTree.FromPolygons(now,ff);center=sum(now,Vector())/len(now);front=(c.matrix_world.to_quaternion()@Vector((0,0,1)));right=(c.matrix_world.to_quaternion()@Vector((1,0,0)));up=Vector((0,0,1));front.z=0;front.normalize();best=None
 angle=math.radians(173+10*math.sin(f*.61));Q=Euler((angle,math.radians(-9+5*math.sin(f*.56)),math.radians(4)),'XYZ')
 key(P,'rotation_euler',f,Q);vk,fi=geo(handle);vb,fb=geo(brass);vl.update();P.location=Vector((0,0,0));vl.update();vk,fi=geo(handle);vb,fb=geo(brass)
 # Write only after direct handle-hand intersection and zero shell-hand intersection.
 for ou,fr,hi in itertools.product([.0,.20,-.20,.37,-.37],[.25,.37,.47,.55,.68,.14,.76],[.4,.53,.66,.79,.27,.13,.0]):
  origin=center+right*ou+front*fr+up*hi;kt=BVHTree.FromPolygons([v+origin for v in vk],fi);count=len(kt.overlap(ht))
  if not count:continue
  bt=BVHTree.FromPolygons([v+origin for v in vb],fb)
  if bt.overlap(ht):continue
  score=abs(math.log((count+1)/48))*.15+abs(fr-.4)*.55+abs(hi-.53)*.75+abs(ou)*.21
  if best is None or score<best[0]:best=score,origin.copy(),count
 if best is None:raise ValueError(('No actual held bell without palm entering cup',k))
 key(P,'location',f,best[1]);vl.update();h=len(tree(handle).overlap(ht));cu=len(tree(brass).overlap(ht));assert h and not cu,(k,h,cu);pars=projected(brass);r.append([k,h,cu,[round(min(v[i]for v in pars),4)for i in [0,1]]+[round(max(v[i]for v in pars),4)for i in [0,1]]])
 if k%20==0:print('source-supported',r[-1],flush=True)
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(J/'native.blend'),compress=True);(J/'bell-and-genuine-wrist-160.json').write_text(json.dumps(r))
