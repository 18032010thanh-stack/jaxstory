"""Derive one authored contiguous S01 scope from the new full source stage.
No visibility or physics masking for reachable objects; only wholly irrelevant
sets are removed. No shot pixels are generated.
"""
import bpy as b, json, sys
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from pathlib import Path
S=b.context.scene
out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
src=Path(b.data.filepath)
meta=json.loads(src.with_suffix('.native.json').read_text())
assert meta['frames']==1386 and meta['variant']=='v11'
before={'objects':len(S.objects),'cameras':sum(x.type=='CAMERA' for x in S.objects)}
scope=1,147
cam=[x.camera for x in sorted(S.timeline_markers,key=lambda x:x.frame) if x.frame<=scope[1] and x.camera]
assert len(cam)==2
V=Vector
kept=set()
removed_proof={'future_cameras':[],'future_track_and_static_background':[]}
eyes=[]
for f in [1,19,36,55,69,70,90,110,129,147]:
 S.frame_set(f);b.context.view_layer.update();c=S.camera
 assert c in cam
 eyes.append((f,c,c.matrix_world.copy(),c.data.lens))
# Drop geometry only when independently outside both conservative moving camera
# volumes and outside walking/contact/illumination influence. Cast/support stay.
S.frame_set(1);b.context.view_layer.update()
def group(r):return [r,*r.children_recursive]
def world_points(g):
 pts=[x.matrix_world@V(v) for x in g if x.type=='MESH' and not x.hide_render for v in x.bound_box]
 for x in g:
  if x.instance_type=='COLLECTION' and x.instance_collection and not x.hide_render:
   cc=x.instance_collection
   for y in cc.all_objects:
    if y.type=='MESH' and not y.hide_render:
     pts.extend(x.matrix_world@(y.matrix_world@V(v)-cc.instance_offset) for v in y.bound_box)
 return pts
def beyond(g):
 pts=world_points(g)
 if not pts:return False
 lo=[min(v[i] for v in pts) for i in range(3)]
 hi=[max(v[i] for v in pts) for i in range(3)]
 # Active baby/family occupies x [-19,-7], y [12,19]. Margin 5m for
 # collision, cutoff avoidance, and support/cast shadow with our actual sun.
 if lo[0]<=-2 and hi[0]>=-24 and lo[1]<=24 and hi[1]>=7:return False
 for f,c,m,lens in eyes:
  inv=m.inverted()
  local=[inv@p for p in pts]
  # Far-behind check uses cone rather than UVs with negative depth. A >=4m
  # gap is conservative to permit between-key camera rotation and caster shadows.
  if all(q.z>4 for q in local):continue
  if any(q.z>=-.03 for q in local):return False
  h=c.data.sensor_height/lens
  w=h*1080/1920
  projected=[(.5+q.x/(-q.z*w),.5+q.y/(-q.z*h)) for q in local]
  if not any(all(fn(x,y) for x,y in projected) for fn in
   (lambda x,y:x<-.32,lambda x,y:x>1.32,lambda x,y:y<-.32,lambda x,y:y>1.32)):
   return False
 return True
def delete_group_if_safe(r):
 g=group(r)
 if not beyond(g):return
 removed_proof['future_track_and_static_background'].extend(x.name for x in g)
 for x in reversed(g):
  if x.name in b.data.objects:b.data.objects.remove(x,do_unlink=True)
for root in [x for x in S.objects if x.type=='EMPTY' and x.name.startswith('Occupied bay supporting car')]:
 delete_group_if_safe(root)
for o in tuple(S.objects):
 if o.type=='CAMERA' and o not in cam:
  removed_proof['future_cameras'].append(o.name);b.data.objects.remove(o,do_unlink=True)
for mark in list(S.timeline_markers):
 if mark.frame>147:S.timeline_markers.remove(mark)
# The elevated retake can reveal future props. Keep any cart whose actual
# transformed collection bounds are in or conservatively near either frustum.
# As a set geometry, the cart row stays in the original full 1,386-frame scene.
queue=[o for o in S.objects if o.type=='EMPTY' and ' · linked prop' in o.name]
assert len(queue)==200
before_cart=len(queue)
for o in queue:
 assert o.location.x>=6.38
 delete_group_if_safe(o)
kept_cart=sum(o.type=='EMPTY' and ' · linked prop' in o.name for o in S.objects)
for ob in list(S.objects):
 if ob.name.startswith(('Cart guide post','Cart nested lane lower','Cart corral wheel mark')) and beyond([ob]):delete_group_if_safe(ob)
truck=b.data.objects['Karen pickup']
# Keep exact original actor parent transform, but trim only truck's own physical
# child geometry if all truck bounds apart from the actor are out of-scope.
truck_art=[o for o in truck.children if o.name!='KarenDriver']
if beyond([x for r in truck_art for x in group(r)]):
 for r in truck_art:
  for o in reversed(group(r)):
   removed_proof['future_track_and_static_background'].append(o.name);b.data.objects.remove(o,do_unlink=True)
required=['Redhead','DAD | R6','BabySister','KarenDriver','TOY | bubble coupe root','Store walk','Parking asphalt','Store curb']
assert all(n in S.objects for n in required)
assert all(len(S.objects[n].children_recursive)>0 for n in required[:5])
anchors={k:v for k,v in json.loads(S['semantic_anchors_json']).items() if v in S.objects}
S['semantic_anchors_json']=json.dumps(anchors,sort_keys=True)
S.frame_end=scope[1];S.frame_set(1);b.context.view_layer.update()
S['scope']='S01 actual coherent opening, authored camera and reachable physical support kept; full source separate'
S['scope_native_evidence']='Only provably offscreen/unreachable future vehicles removed; physical QA not waived.'
meta['cameras']=[r for r in meta['cameras'] if r['frames'][0]<=scope[1]]
meta['actual_carts']=kept_cart;meta['objects']=len(S.objects);meta['semantic_anchors']=anchors
out.with_suffix('.native.json').write_text(json.dumps(meta,indent=2)+'\n')
out.with_suffix('.scope.json').write_text(json.dumps({'story_scope':scope,'before':before,'after':{'objects':len(S.objects),'cameras':len(cam)},'scope_only':True,'cart_instances':{'from':before_cart,'kept':kept_cart},'removed':removed_proof},indent=2)+'\n')
b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=True)
print('Scope before/after object and camera counts',before,len(S.objects),len(cam))
