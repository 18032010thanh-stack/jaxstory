"""Conservative S01 corrected-revision root-reviewed scope candidate: object dependencies/whole time tested, no renderer.
Prune only no-consumer leaf geometry proven hide_render for every integer output ordinal. No camera,
actor, protected appearance, light, semantic anchor or rendered-visible scene-state changes."""
import bpy as b,sys,json,hashlib
from pathlib import Path
S=b.context.scene;out=Path(sys.argv[-1]).resolve();assert S.frame_start==0 and S.frame_end==163 and out.parent==Path(b.data.filepath).resolve().parent and not out.exists()
A,Z=0,163;names=[o.name for o in S.objects];actors=set()
for n in ('Redhead','Mom','Brother','Grandma','DAD | R6','stranger','neighborA','neighborB','neighborC'):
 r=S.objects[n];actors.update([r.name,*[o.name for o in r.children_recursive]])
actors.add('Dad canonical scale-to-scene convention')
semantic={o.name for o in S.objects if o.type=='EMPTY'}
def hashv(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def mat(o):return [[round(float(x),9) for x in row] for row in o.matrix_world]
def state():
 d=b.context.evaluated_depsgraph_get();records={}
 for o in S.objects:
  e=o.evaluated_get(d)
  if e.hide_render and o.name not in actors and o.name not in semantic and o.type!='LIGHT' and o!=S.camera:continue
  if o.type=='CAMERA' and o!=S.camera:continue
  row={'type':o.type,'world':mat(e),'hidden':bool(e.hide_render),'data':e.data.name_full if e.data else None,'parent':o.parent.name if o.parent else None,'materials':[s.material.name_full if s.material else None for s in e.material_slots]}
  if o.type=='LIGHT':row['light']=[e.data.type,float(e.data.energy),list(e.data.color),float(e.data.shadow_soft_size),bool(e.hide_render)]
  if o.type=='CAMERA':row['camera']=[e.data.type,float(e.data.lens),float(e.data.ortho_scale),float(e.data.clip_start),float(e.data.clip_end),float(e.data.shift_x),float(e.data.shift_y)]
  if o.type=='ARMATURE':row['pose']=sorted([k.name,[[round(float(x),9) for x in q] for q in k.matrix]] for k in e.pose.bones)
  records[o.name]=row
 return hashv(records),set(records)
before={};visible=set();all_view=set();used_cams=set()
for f in range(A,Z+1):
 S.frame_set(f);b.context.view_layer.update();sig,live=state();before[str(f)]=sig;visible|=live;used_cams.add(S.camera.name)
# All semantic empties retained including hidden anchors. No consumer with other owner allowed.
b.context.view_layer.update();ids=b.data.user_map();candidates=[]
for n in sorted(set(names)-visible):
 o=S.objects.get(n)
 if not o or o.type not in ('MESH','FONT','CURVE') or n in actors or n in semantic or o.children or o.constraints:continue
 if o.animation_data and o.animation_data.drivers:continue
 if any(not isinstance(v,(b.types.Collection,b.types.Scene)) for v in ids.get(o,set())):continue
 candidates.append(n)
assert candidates
for m in list(S.timeline_markers):
 if m.frame<A or m.frame>Z:S.timeline_markers.remove(m)
# Each unused camera only if no actual remaining scene/collection-independent consumer.
ids=b.data.user_map();cam_removed=[]
for o in list(S.objects):
 if o.type=='CAMERA' and o.name not in used_cams:
  if any(not isinstance(v,(b.types.Collection,b.types.Scene)) for v in ids.get(o,set())):continue
  cam_removed.append(o.name);b.data.objects.remove(o,do_unlink=True)
for n in candidates:b.data.objects.remove(S.objects[n],do_unlink=True)
S.frame_start=A;S.frame_end=Z
after={}
for f in range(A,Z+1):
 S.frame_set(f);b.context.view_layer.update();sig,live=state();after[str(f)]=sig
 if sig!=before[str(f)]:raise RuntimeError('Visible state/actor/anchor/light/camera changed at '+str(f))
assert set(actors)<=set(x.name for x in S.objects) and set(semantic)<=set(x.name for x in S.objects)
S.frame_set(A);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True,relative_remap=False)
proof={'scope':'S02 local visibility-state/dependency proof only; actual provider collector + independent A5 required','scene':'s01','range':[A,Z],'before':{'objects':len(names),'cameras':len(cam_removed)+len(used_cams)},'after':{'objects':len(S.objects),'cameras':sum(o.type=='CAMERA' for o in S.objects)},'active_cameras':sorted(used_cams),'protected_actor_objects':len(actors),'all_semantic_empties_retained':len(semantic),'removed_permanently_hidden_dependency_free_leaf_geometry':candidates,'removed_unreferenced_unused_cameras':cam_removed,'before_frame_hashes':before,'after_frame_hashes':after,'exact_all_164_visible_actor_anchor_light_camera_state_hash_parity':before==after}
out.with_suffix('.scope.json').write_text(json.dumps(proof,indent=2)+'\n')
print('Native S01 scope, exact all164 visible-state parity:',len(names),'->',len(S.objects),'objects, leaf geometry removed',len(candidates),'cameras',len(cam_removed),'removed')
