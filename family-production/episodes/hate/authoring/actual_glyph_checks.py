from pathlib import Path
import bpy as b,json,hashlib
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view as proj
p=(Path(__import__('os').environ['FAMILY_EPISODE_WORK']).resolve()/'S01');s=b.context.scene;rr=[]
for f in [5,25,45,56,70,86,130]:
 s.frame_set(f);dg=b.context.evaluated_depsgraph_get()
 for o in s.objects:
  if 'story_text' not in o or o.hide_render:continue
  if (f>=56 and f<=86)!=(o.name.startswith('Profile')):continue
  ev=o.evaluated_get(dg);m=ev.to_mesh();m.calc_loop_triangles();v=[ev.matrix_world@x.co for x in m.vertices];assert len(v)>0 and len(m.loop_triangles)>0
  pts=[proj(s,s.camera,k) for k in v];bb=[[min(q[i]for q in pts),max(q[i] for q in pts)] for i in range(2)];fac=(ev.matrix_world.to_quaternion()@V((0,0,1))).dot((s.camera.matrix_world.translation-ev.matrix_world.translation).normalized())
  # Ray test a true interior triangle centroid near middle of each word rather than empty ink counter.
  ids=sorted(m.loop_triangles,key=lambda tri:-tri.area)[:80];visible=0
  for tri in ids:
   point=sum((v[j] for j in tri.vertices),V())/3;d=point-s.camera.matrix_world.translation;hit=s.ray_cast(dg,s.camera.matrix_world.translation,d.normalized(),distance=d.length+.01)
   if hit[0] and hit[4].name==o.name:visible+=1
  rr.append([f,o.name,o['story_text'],len(v),len(m.loop_triangles),bb,round(fac,4),visible,len(ids)]);ev.to_mesh_clear()
(p/'glyph-retest.json').write_text(json.dumps({'native_sha256':hashlib.sha256((p/'native.blend').read_bytes()).hexdigest(),'glyph_outline_sha256':hashlib.sha256((p/'glyph-outlines.json').read_bytes()).hexdigest(),'rows':rr,'scope':'loaded glyph mesh triangulation, real geometric ray visibility, crop bounds; actual RGB witness pending'},indent=1));print('GLYPHS',len(rr),min(r[3]for r in rr),flush=True)
