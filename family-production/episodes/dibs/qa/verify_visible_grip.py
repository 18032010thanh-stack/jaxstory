"""Actual native scene, true frontmost surface along the real remote centerline, not an image/simulated renderer. No frame render."""
import bpy as b,sys,math,json,hashlib
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
import numpy as np
s=b.context.scene;O=s.objects;P=Path(b.data.filepath);out=Path(sys.argv[sys.argv.index('--')+1]);rows=[];mesh=O['SharedRemote.BodyAndKeys'];zs=[v.co.z for v in mesh.data.vertices];lo,hi=min(zs),max(zs);names={'SharedRemote.BodyAndKeys':'p','Redhead | Left Arm':'A','Brother | Right Arm':'B'}
def by(n,d):
 e=O[n].evaluated_get(d);m=e.to_mesh();v=[e.matrix_world@x.co for x in m.vertices];p=[list(z.vertices)for z in m.polygons];tree=BVHTree.FromPolygons(v,p);e.to_mesh_clear();return tree,np.array(v)
def spans(flags):
 xs=[];a=None
 for i,v in enumerate([*flags,False]):
  if v and a is None:a=i
  if not v and a is not None:xs.append([a,i-1]);a=None
 return xs
for f in range(1,115):
 s.frame_set(f);d=b.context.evaluated_depsgraph_get();k=f-1;e=mesh.evaluated_get(d);cam=s.camera.evaluated_get(d);eye=cam.matrix_world.translation;first=[];tp,vp=by(mesh.name,d);rec={}
 for name in ['Redhead | Left Arm','Brother | Right Arm']:
  ob=O[name].evaluated_get(d);tt,_=by(name,d);n=len(tp.overlap(tt));iv=ob.matrix_world.inverted();m=np.array(iv);local=vp@m[:3,:3].T+m[:3,3];extent=np.array([.5,.5,1.]);depth=(extent-abs(local));inside=(depth>=0).all(axis=1)
  vmin=lo;vmax=hi
  if inside.any():
   at=np.array(mesh.data.vertices[0].co) if False else None;mp=np.array(e.matrix_world.inverted());vps=vp@mp[:3,:3].T+mp[:3,3];axis=(vps[:,2]-vmin)/(vmax-vmin);rec[name]=dict(polygon_overlaps=n,prop_vertices_in_palm=int(inside.sum()),max_palm_obb_depth=round(float(depth[inside].min(1).max()),6),inside_receiver_long_axis=[round(float(axis[inside].min()),5),round(float(axis[inside].max()),5)])
  else:rec[name]=dict(polygon_overlaps=n,prop_vertices_in_palm=0)
 if 38<=k<=77 or k in (0,14,15,37):
  for xx in np.linspace(.009,.991,81):
   end=e.matrix_world@V((0,0,lo+(hi-lo)*xx));di=(end-eye).normalized();org=eye+di*.0555
   for z in range(20):
    ok,loc,_,_,who,_=s.ray_cast(d,org,di,distance=50)
    if not ok:who=None;break
    if not who.hide_render:break
    org=loc+di*.001
   first.append(names.get(who.name,'o')if who else '.')
  groups=spans([t=='p'for t in first]);middle=next(([a,c]for a,c in groups if a<=40<=c),None)
 else:groups=[];middle=None
 rows.append(dict(k=k,camera=cam.name,first=''.join(first),continuous_through_center_ratio=0 if not middle else round((middle[1]-middle[0]+1)/81,5),spans=groups,actual_contacts=rec))
q={'native_sha256':hashlib.sha256(P.read_bytes()).hexdigest(),'scope':'Data-only actual contact and true nearest visible original-actor/receiver/scene surfaces along the existing remote centerline. Not rendered image/luma or independently approved appearance.','reference':'Actual R14 k45 PNG b4f87519… showed two disconnected dark scraps; only new GH witness can adjudicate.','rows':rows};out.write_text(json.dumps(q,indent=1));print('K45',rows[45]);print('C03 center fractions',min(r['continuous_through_center_ratio']for r in rows[38:78]),max(r['continuous_through_center_ratio']for r in rows[38:78]))
