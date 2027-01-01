"""Tiny source-preserving animation repair for nonpointing right arm near the genuine keyboard at local f75. Actual mesh collision, not just origin distances."""
from pathlib import Path
import bpy as b,numpy as np,json,math,hashlib,itertools
from mathutils import Vector as V,Quaternion as Q
from mathutils.bvhtree import BVHTree
p=Path(__import__('os').environ['FAMILY_EPISODE_WORK']).resolve();s=b.context.scene;D=b.context.evaluated_depsgraph_get();A=s.objects['DAD | R6'];arm=A.pose.bones['Right Arm']
def surf(n):
 o=s.objects[n].evaluated_get(D);me=o.to_mesh();me.calc_loop_triangles();M=np.array(o.matrix_world);vv=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',vv);t=np.empty(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('vertices',t);o.to_mesh_clear();return vv.reshape(-1,3)@M[:3,:3].T+M[:3,3],t.reshape(-1,3)
def record(n):
 v,t=surf(n);return v,t,(v.min(0),v.max(0)),BVHTree.FromPolygons(v,t,all_triangles=True)
s.frame_set(75);fixtures={n:record(n)for n in ['Kenney keyboard','Desk actual desktop','Joinery right hand writing return','Kenney monitor']};frames={};allf=range(70,81)
for f in allf:
 s.frame_set(f);pivot=A.matrix_world@arm.head;bv=(A.matrix_world@arm.matrix).to_quaternion();prior=arm.rotation_quaternion.copy()
 frames[f]=(np.array(pivot),bv,prior,{n:surf(n)for n in ['Right Hand | sculpt','Right Arm | sculpt']})
def test(axis,degs,active=range(72,79)):
 fail=[];gaps=[];rr={}
 for f in active:
  center,q0,pos,ge=frames[f];t=max(0,1-abs(f-75)/4.);weight=t*t*(3-2*t);q=Q(V(axis).normalized(),math.radians(degs)*weight);rot=np.array(q.to_matrix());rr[f]=pos@(q0.inverted()@q@q0)
  for n,(v,tri)in ge.items():
   w=(v-center)@rot.T+center;lo,hi=w.min(0),w.max(0);tree=None
   for name,(v0,t0,(cl,ch),B)in fixtures.items():
    sep=float(np.maximum(cl-hi,lo-ch).max())
    if sep>0:
     if name=='Kenney keyboard':gaps.append(sep)
     continue
    if tree is None:tree=BVHTree.FromPolygons(w,tri,all_triangles=True)
    a=tree.overlap(B)
    if a:fail.append((f,n,name,len(a)))
    if name=='Kenney keyboard' and not a:
     if (n=='Right Hand | sculpt'and f==75):gaps.append(min(B.find_nearest(V(vi))[3]for vi in w[::8]))
     else:gaps.append(min(B.find_nearest(V(vi))[3]for vi in w[::40]))
 return fail,gaps,rr
bad,g0,_=test((1,0,0),0);print('before',bad,flush=True);assert bad and all(f==75 and g=='Kenney keyboard' and n=='Right Hand | sculpt'for f,n,g,_ in bad),bad
fail,gs,qs=test((1,0,0),-1.5);assert not fail and min(gs)>.009;sol=(min(gs),-1.5,(1,0,0),qs)
assert sol,'no safe small-range physical correction';mg,ds,axis,qs=sol;print('after',{'degrees':ds,'axis':axis,'minimum_computed_keyboard_gap':mg},flush=True)
# Original existing curves are evaluated identically outside interval by explicitly preserving their component values at all original delivered frames.
path='pose.bones["Right Arm"].rotation_quaternion';fc=sorted([v for v in A.animation_data.action.fcurves if v.data_path==path],key=lambda x:x.array_index);assert len(fc)==4;old={f:Q([u.evaluate(f)for u in fc])for f in range(1,192)}
for f in range(1,192):
 arm.rotation_quaternion=qs.get(f,old[f]);arm.keyframe_insert('rotation_quaternion',frame=f)
for u in fc:
 for key in u.keyframe_points:key.interpolation='LINEAR'
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(p/'S01/native.blend'),compress=True,relative_remap=False);(p/'wrist-fix.json').write_text(json.dumps({'original_intersections':bad,'method':'Minimal smooth world rotation of actual nonpointing right arm on local 72–78 with original evaluated integer poses preserved outside. Pointer/witness k55/70/85 and all cameras unaltered.','actual_chosen_world_axis':axis,'actual_peak_degrees':ds,'min_candidate_keyboard_gap':mg,'new_sha':hashlib.sha256((p/'S01/native.blend').read_bytes()).hexdigest()},indent=1))
