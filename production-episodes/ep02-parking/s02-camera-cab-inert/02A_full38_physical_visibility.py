"""38 actual 02A loaded frames and direct surface witnesses plus preserved 02B.
No pixels, no stage permission; root motion and same-clock source review distinct."""
import bpy as b,sys,json,hashlib
from pathlib import Path
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view as uv
s=b.context.scene
rootnames={'Redhead':'Redhead','DadTank':'DAD | R6','Toy':'TOY | bubble coupe root','Blue':'Blue sedan'}
roles={k:s.objects[n]for k,n in rootnames.items()}
selected={'Redhead':['Redhead | Head','Redhead | Torso'],
 'DadTank':['R6 | Head','Torso | sculpt'],
 'Toy':['Warm ivory molded toy canopy','Toy blush front beam','Toy rounded pink outer threshold']}
meta=[];miss=[]
for f in range(148,186):
 s.frame_set(f);b.context.view_layer.update();d=b.context.evaluated_depsgraph_get();cam=s.camera
 assert cam.name.startswith('02A ')
 cam0=cam.matrix_world.translation
 def ray(q):
  dt=q-cam0;h,*_,o,_=s.ray_cast(d,cam0,dt.normalized(),distance=dt.length+.15)
  return o.name if h else None
 def tobox(m):
  Z=[uv(s,cam,v)for v in m]
  return [round(fn(x[k]for x in Z),6)for k in range(3)for fn in (min,max)]
 def pmesh(o):
  return [o.evaluated_get(d).matrix_world@V(q)for q in o.bound_box]
 def point(q):
  t=uv(s,cam,q);return t.z>.03 and .025<t.x<.975 and .025<t.y<.975
 def camera_inside(U):
  return U[4]>.03 and all(.03<q<.97 for q in U[:4])
 active={n:[x for x in root.children_recursive if x.type=='MESH' and not x.hide_render]for n,root in roles.items()}
 limits={n:tobox([q for o in A for q in pmesh(o)])for n,A in active.items()}
 hits={}
 for k,S in selected.items():
  group={o.name for o in active[k]}
  seen=set();tests=[]
  for n in S:
   o=s.objects.get(n)
   if not o:continue
   z=o.evaluated_get(d);m=z.matrix_world;c=V()
   for p in z.bound_box:c+=V(p)/8.0
   for p in ((0,0,0),(-.11,-.20,.12),(.12,-.16,.05),(0,.18,.13),(0,-.34,-.12)):
    t=m@(c+V(p));h=ray(t)
    if point(t)and h in group:seen.add(h)
    tests.append((h,point(t)))
  hits[k]={'actual_first_hit_own_geometry':sorted(seen),'samples':tests}
 c=s.objects['Cart 001  · linked prop'].matrix_world;model=b.data.objects['Cart CC0 fixed mesh'];box=tobox([c@(model.matrix_world@V(q))for q in model.bound_box])
 station=s.objects['Independent storefront wording BASKET MARKET'].matrix_world.translation
 hatch=s.objects['PARK | original stall center'].matrix_world.translation
 occupied=[o for o in s.objects if o.type=='EMPTY' and o.name.startswith('Occupied bay supporting car') and point(o.matrix_world.translation)]
 carts=[o for o in s.objects if o.instance_type=='COLLECTION' and o.name.startswith('Cart ') and point(o.matrix_world.translation)]
 if not all(camera_inside(v)for v in limits.values()) or sum(bool(q['actual_first_hit_own_geometry'])for q in hits.values())!=3:
  miss.append([f,limits,{n:z['actual_first_hit_own_geometry']for n,z in hits.items()}])
 meta.append({'f':f,'output_ordinal':f-1,'source_ordinal':2*(f-1),'role_vehicle_bounds':limits,'actual_direct_silhouette_rays':hits,
  'first_cart_box':box,'real_cart_instance_centers_in_frame':len(carts),'count_parked_cars_in_frame':len(occupied),
  'storefront_center_in_frame':point(station),'original_blue_bay_center_inside':point(hatch)})
assert len(meta)==38
Path(sys.argv[-1]).write_text(json.dumps({'method':'actual_loaded_02A_numeric_no_pixel_or_approval',
 'native_sha256':hashlib.file_digest(Path(b.data.filepath).open('rb'),'sha256').hexdigest(),'frames':meta,'unmet_total_silhouette_numeric':miss},indent=2)+'\n')
print('actual corrected whole f148–185 bounds/rays; failures',len(miss),'role ranges',[
 (z,min(r['role_vehicle_bounds'][z][0]for r in meta),max(r['role_vehicle_bounds'][z][1]for r in meta))for z in roles],flush=True)
