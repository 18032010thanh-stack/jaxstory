"""Real all-pose native mesh validation. Exact equivalent intersection test in each rigid actor's local frame; cache only proven immutable local surfaces."""
from pathlib import Path
import bpy as b,numpy as np,math,json,time,hashlib,os
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
p=Path(__import__('os').environ['FAMILY_EPISODE_WORK']).resolve();s=b.context.scene;d=b.context.evaluated_depsgraph_get();s.frame_set(1);t0=time.monotonic()
props=['Joinery right hand writing return','Desk actual desktop','Kenney keyboard','Kenney monitor','Dad chair support cushion','Chair curved back','Oak floor under family']
legs=['Left Leg | sculpt','Right Leg | sculpt','Redhead | Left Leg','Redhead | Right Leg'];arms=['Right Hand | sculpt','Left Hand | sculpt','Left Arm | sculpt','Right Arm | sculpt'];body=arms+legs+['Torso | sculpt'];geom={};pr={};signatures={}
def true_local(n):
 o=s.objects[n];ob=o.evaluated_get(d);m=ob.to_mesh();m.calc_loop_triangles();v=np.empty(3*len(m.vertices),np.float32);m.vertices.foreach_get('co',v);tr=np.empty(3*len(m.loop_triangles),np.int32);m.loop_triangles.foreach_get('vertices',tr);ob.to_mesh_clear();return v.reshape(-1,3).astype(np.float64),tr.reshape(-1,3)
def T(v,tr):return BVHTree.FromPolygons(v,tr,all_triangles=True)
def apply(v,M):return v@M[:3,:3].T+M[:3,3]
for n in body+props:
 o=s.objects[n];assert not o.data.shape_keys and not o.data.animation_data
 if n in body:
  assert all(m.type=='SUBSURF' for m in o.modifiers)
  if o.animation_data:
   assert not len(o.animation_data.drivers) and (not o.animation_data.action or not any(x.data_path.startswith(('modifiers','data'))for x in o.animation_data.action.fcurves))
 v,tr=true_local(n);signatures[n]=hashlib.sha256(v.tobytes()+tr.tobytes()).hexdigest();A=np.array(o.evaluated_get(d).matrix_world)
 if n in body:geom[n]=(v,tr,T(v,tr))
 else:
  w=apply(v,A);pr[n]=[w,tr,w.min(0),w.max(0),T(w,tr),A]
def fresh_static(f):
 for name in body:
  v,tr=true_local(name);assert hashlib.sha256(v.tobytes()+tr.tobytes()).hexdigest()==signatures[name],(f,name)
rows=[];sole=[];est=[];seat=[];back=[];palm={};nd=0;nk=0
for f in range(1,s.frame_end+1):
 s.frame_set(f)
 if f in [1,71,75,100,151,191]:fresh_static(f)
 for n in props:assert np.allclose(np.array(s.objects[n].evaluated_get(d).matrix_world),pr[n][5],rtol=0,atol=1.e-6),(f,n)
 r={};cache={}
 for n in body:
  A=np.array(s.objects[n].evaluated_get(d).matrix_world);v,tr,B=geom[n];w=apply(v,A);cache[n]=(A,w);lo=w.min(0);hi=w.max(0);iv=np.linalg.inv(A)
  def compare(prop,broad=True):
   global nd,nk
   fixed,tt,fl,fh,_,_=pr[prop];sep=float(np.maximum(fl-hi,lo-fh).max())
   if sep>0 and broad:return sep,0
   F=T(apply(fixed,iv),tt);pairs=B.overlap(F);nd+=1;nk+=len(pairs);return sep,len(pairs)
  if n in legs:
   z=w[np.argmin(w[:,2])];hit=pr['Oak floor under family'][4].ray_cast(V((z[0],z[1],1)),V((0,0,-1)),3)[0] is not None;h=round(float(z[2]),6);r[n]=[h,hit];sole.append(h)
   if n in legs[:2]and f in [1,56,70,85,117,136,151,169,191]:r['leg-'+n]=[compare(prop)[1]for prop in props[4:6]]
  if n=='Torso | sculpt'and f in [1,56,70,85,117,136,151,169,191]:
   ra=[compare(k)[1]for k in props[4:6]];r['torso_seat']=ra;seat.append(ra[0]);back.append(ra[1])
  if n in arms:
   checks=[compare(k)for k in props[:4]];est.append(min(q[0]for q in checks))
   if min(q[0]for q in checks)<.03:r[n+' against desk/kb/screen']=[q[1]for q in checks]
 if f in [152,156,160,165,170,178,185,191]:
  A,v=cache['Left Arm | sculpt'];w=cache['Right Hand | sculpt'][1];B=geom['Left Arm | sculpt'][2];sc=np.linalg.norm(A[:3,:3],axis=0);assert max(sc)-min(sc)<1e-5;wl=apply(w,np.linalg.inv(A));palm[f]=round(min(B.find_nearest(V(x))[3]for x in wl)*sc.mean(),6)
 rows.append(r)
 if f in [1,48,74,75,76,120,151,191]:print('true rigid contacts',f,'wall',round(time.monotonic()-t0,1),'tested',nd,flush=True)
res={'scope':'True all 191 current evaluated transforms; moving native actor local vertices, triangles and static modifier graph proven rigid and reverified at six key poses. Body vs furniture intersected in each body local space using real triangular fixtures, not proxy shapes. No image or full official approval.','native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'frames':len(rows),'ground_z_extrema':[min(sole),max(sole)],'all_four_on_actual_floor':all(all(r[n][1]for n in legs)for r in rows),'min_aabb_separation_true_table_and_return':min(est),'actual_arms_to_desk_intersections':[[i+1,n,x]for i,r in enumerate(rows)for n,x in r.items()if 'against desk' in n and sum(x)],'seated_torso_cushion_pairs':seat,'torso_back':back,'thigh_chip':[[i+1,n,x]for i,r in enumerate(rows)for n,x in r.items()if n.startswith('leg-')and sum(x)],'opposite_palm_vs_bicep':palm,'tested_actual_overlapping_bounds_pairs':nd,'time_s':time.monotonic()-t0,'rows':rows};(p/os.getenv('REPORT','current-physics.json')).write_text(json.dumps(res,separators=(',',':')));print({k:v for k,v in res.items()if k!='rows'},flush=True)
