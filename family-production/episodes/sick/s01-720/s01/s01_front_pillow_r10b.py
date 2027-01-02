"""Keep each hand's actual triangle mesh; solve two arm/corner pairs separately by inverse rigid transforms, then recapture and test each assigned Blender bone. No render."""
import bpy as b,math,sys,json,itertools
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
s=b.context.scene;o=s.objects;d=b.context.evaluated_depsgraph_get();vl=b.context.view_layer;J=Path(sys.argv[-1]);J.mkdir(exist_ok=True,parents=True);arm=o['DAD | R6'];P=o['Dad cotton pillow grip'];cloth=o['Dad ivory duvet pillow'];sides=['Left','Right']
def raw(obj):
 ev=obj.evaluated_get(d);me=ev.to_mesh();v=[ev.matrix_world@z.co for z in me.vertices];faces=[tuple(pp.vertices)for pp in me.polygons];ev.to_mesh_clear();return v,faces
def tree(obj):
 v,f=raw(obj);return BVHTree.FromPolygons(v,f)
def key(obj,n,f,val):setattr(obj,n,val);obj.keyframe_insert(n,frame=f)
orig={};aa={}
for k in range(103,141):
 s.frame_set(k+1);orig[k]=(P.location.copy(),P.rotation_quaternion.copy());aa[k]=[arm.pose.bones[z+' Arm'].matrix_basis.copy()for z in sides]
rec=[]
for k in range(103,141):
 f=k+1;s.frame_set(f);base,rot=orig[k];P.location=base
 for z,m in zip(sides,aa[k]):arm.pose.bones[z+' Arm'].matrix_basis=m.copy()
 vl.update();r=arm.matrix_world;cam=s.camera.matrix_world.to_quaternion();fore=cam@Vector((0,0,1));fore.z=0;fore.normalize();x=rot@Vector((1,0,0));up=rot@Vector((0,0,1));deep=rot@Vector((0,1,0));cv,cf=raw(cloth)
 occ=[tree(o[nm])for nm in ['Torso | sculpt','Left Leg | sculpt','Right Leg | sculpt','R6 | Head']if not o[nm].hide_render];info={}
 for z,sign in zip(sides,[-1,1]):
  pb=arm.pose.bones[z+' Arm'];mw=r@pb.matrix;sh=mw.translation.copy();v,ff=raw(o[z+' Hand | sculpt']);cen=sum(v,Vector())/len(v);mx=max((a-cen).length for a in v);info[z]=sh,mw,cen,BVHTree.FromPolygons(v,ff),sign,mx
 sol=None;maxstats={}
 for depth,dx,dy in itertools.product([.53,.77,.34,1.0,1.25,1.47,1.7,1.91,2.17],[0,-.14,.14], [0,.22,-.20]):
  off=fore*depth+x*dx+up*dy;cc=[v+off for v in cv];ct=BVHTree.FromPolygons(cc,cf)
  if any(ct.overlap(m)for m in occ):continue
  pp=base+off;dsol={};
  for z in sides:
   sh,mw,cen,ht,sign,mx=info[z];best=None
   for hor,relz,sideforward in itertools.product([.75,.86,1.0,.61,1.13,.48],[.78,.64,.93,.5,1.10,.34,0],[-.2,-.06,.12,-.38,.31]):
    tgt=pp+x*(sign*hor*P.scale.x)+up*(relz*P.scale.z)+deep*sideforward;q=(cen-sh).rotation_difference(tgt-sh);c2=sh+q@(cen-sh);targeterr=(c2-tgt).length
    if targeterr>mx+.25:continue
    q1=q.inverted();ict=BVHTree.FromPolygons([sh+q1@(v-sh)for v in cc],cf);hits=len(ict.overlap(ht))
    if not hits:continue
    cost=abs(math.log((hits+1)/130))*.19 + abs(relz-.8)*.35 +abs(hor-.9)*.13+targeterr*.09
    if best is None or cost<best[0]:best=cost,q,hits,tuple(c2)
   if best is None:break
   dsol[z]=best
  if len(dsol)==2:sol=pp,dsol,depth;break
 if sol is None:raise ValueError(('no dual actual reachable original palms free of forbidden meshes',k))
 pp,dsol,depth=sol;key(P,'location',f,pp)
 for z in sides:
  sh,mw,_,_,_,_=info[z];q=dsol[z][1];pb=arm.pose.bones[z+' Arm'];pb.matrix=r.inverted()@Matrix.Translation(sh)@q.to_matrix().to_4x4()@Matrix.Translation(-sh)@mw;pb.keyframe_insert('rotation_quaternion',frame=f)
 vl.update();ct=tree(cloth);true_hits=[len(ct.overlap(tree(o[z+' Hand | sculpt'])))for z in sides]
 if not min(true_hits) or any(ct.overlap(m)for m in occ):raise ValueError(('actual evaluated recapture differs',k,true_hits,[(a,round(v[0],3),v[2])for a,v in dsol.items()]))
 rec.append([k,depth,true_hits]);print('real solved',rec[-1],flush=True);end=pp.copy()
for k in range(141,184):s.frame_set(k+1);key(o['Pillow released down'],'location',k+1,end)
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(J/'native.blend'),compress=True);(J/'suspended-palm-true.json').write_text(json.dumps(rec))
