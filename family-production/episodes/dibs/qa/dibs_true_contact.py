import bpy,sys,json,hashlib,pathlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import Counter
s=bpy.context.scene;rows=[];out=pathlib.Path(sys.argv[sys.argv.index('--')+1])
def mesh(n,d):
 ob=s.objects[n].evaluated_get(d);m=ob.to_mesh();p=[ob.matrix_world@v.co for v in m.vertices];polys=[list(k.vertices) for k in m.polygons];tree=BVHTree.FromPolygons(p,polys);ob.to_mesh_clear();return p,tree
for f in range(1,115):
 s.frame_set(f);d=bpy.context.evaluated_depsgraph_get();cam=s.camera.evaluated_get(d);eye=cam.matrix_world.translation; h=s.objects['Mom | Head'].evaluated_get(d);hits=Counter()
 for x in [-.35,-.18,0,.18,.35]:
  for z in [-.20,0,.20]:
   dest=h.matrix_world@Vector((x,-.61,z));ray=(dest-eye).normalized();a=eye.copy();name=None
   for it in range(20):
    rem=(dest-a).dot(ray)+.3
    if rem<=0:break
    hit,pt,norm,face,target,_=s.ray_cast(d,a,ray,distance=rem)
    if not hit:break
    if not target.evaluated_get(d).hide_render:name=target.name;break
    a=pt+ray*.0005
   hits[str(name)]+=1
 p,t=mesh('SharedRemote.BodyAndKeys',d); grips={}; 
 for hand in ['Redhead | Left Arm','Brother | Right Arm']:
  q,u=mesh(hand,d);over=len(t.overlap(u));dist=min(min(u.find_nearest(x)[3] for x in p),min(t.find_nearest(x)[3] for x in q));grips[hand]={'surface_overlap_pairs':over,'min_vertex_surface_distance':round(dist,6)}
 supports={}; flo=mesh('Living.Floor',d)[1];rug=mesh('Living.Rug',d)[1]
 for actor in ['Redhead','Brother','Mom']:
  for leg in ['Left Leg','Right Leg']:
   n=actor+' | '+leg;v,tv=mesh(n,d); low=min(c.z for c in v);walls=[]
   for c in [v1 for v1 in v if v1.z<=low+.004]:
    hh=[tr.ray_cast(c+Vector((0,0,1)),Vector((0,0,-1)),5)[0] for tr in (flo,rug)];delta=[c.z-hit.z for hit in hh if hit is not None]
    if delta:walls.append(min(delta))
   supports[n]=round(min(walls),5) if walls else None
 rows.append({'k':f-1,'head15':hits,'grips':grips,'lowest_sole_gap':supports})
out.write_text(json.dumps({'native_sha':hashlib.sha256(pathlib.Path(bpy.data.filepath).read_bytes()).hexdigest(),'rows':rows,'rendered':False},indent=1))
