"""Actual read-only S02 reveal, material, cue and joined transform evidence."""
import bpy as b,hashlib,json,sys
from pathlib import Path
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view as uv
out,active=map(Path,sys.argv[sys.argv.index('--')+1:])
s=b.context.scene
assert (s.frame_start,s.frame_end,s.render.fps)==(1,1386,30)
assert (s.render.resolution_x,s.render.resolution_y)==(1080,1920)
actual=active.read_text()
marker='records=[];errors=[];whole=[];actual_expression_transition={}'
begin='image_digest_cache={}'
assert actual.count(marker)==actual.count(begin)==1
# Trusted already-pinned and producer-tested true Render Surface traversal,
# not its hardcoded S01 scope/camera checks.
exec(compile(begin+actual.split(begin,1)[1].split(marker,1)[0],str(active),'exec'))
def ray(d,cam,p):
 origin=cam.matrix_world.translation
 u=p-origin
 if u.length<.001:return None
 hit,*_,o,_=s.ray_cast(d,origin,u.normalized(),distance=u.length+.054)
 return o.name if hit else None
def norm(seq):return [round(float(x),7)for x in seq]
def xyz(obj,d,cam):
 E=obj.evaluated_get(d)
 ts=[uv(s,cam,E.matrix_world@V(x))for x in E.bound_box] if E.type in {'MESH','FONT'} else [uv(s,cam,E.matrix_world.translation)]
 return [norm([fn(p[i]for p in ts)for fn in(min,max)])for i in range(3)]
objects={n:s.objects[n] for n in ('Redhead','DAD | R6','BabySister','KarenDriver','TOY | bubble coupe root','Redhead | Right Arm',
 'Redhead | Left Leg','Left Leg | sculpt','Right Leg | sculpt','BabySister | Head','Karen pickup','Blue sedan','PARK | original stall center','Amber active emission','Amber blinker material base','Clock minute hand anchor','Clock face')}
faces={'Redhead':'Redhead | Head','DadTank':'R6 | Head','BabySister':'BabySister | Head','KarenDriver':'KarenDriver | Head'}
seam=[];rows=[];marks=[]
for f in range(143,296):
 s.frame_set(f);b.context.view_layer.update();d=b.context.evaluated_depsgraph_get()
 cam=s.camera;trans={k:norm(o.evaluated_get(d).matrix_world.translation) for k,o in objects.items()}
 if f<=152:seam.append({'f':f,'camera':cam.name,'object_world_t':trans})
 if f<148:continue
 eye=objects['BabySister | Head'];em=objects['Amber active emission'];beam=objects['Amber blinker material base']
 n={'blender_f':f,'output_ordinal':f-1,'source_ordinal':2*(f-1),'source_pts':512*(f-1),
    'camera':cam.name,'lens_mm':cam.data.lens,'camera_world':norm(cam.matrix_world.translation),'vehicle_transforms':{k:trans[k] for k in ('TOY | bubble coupe root','Karen pickup','Blue sedan','PARK | original stall center')},
    'real_blinker_enabled':not em.evaluated_get(d).hide_render,'actual_blinker_uv':xyz(beam,d,cam),
    'actual_blinker_center_first_hit':ray(d,cam,em.matrix_world.translation if not em.hide_render else beam.matrix_world.translation),
    'baby_head_uv':xyz(eye,d,cam),'actual_baby_face_ray':ray(d,cam,eye.matrix_world.translation),
    'clock_face_uv':xyz(objects['Clock face'],d,cam),'clock_actual_minute_y':round(objects['Clock minute hand anchor'].rotation_euler.y,7)}
 rows.append(n)
 if f in (148,166,184,187,195,208,215,228,249,260,274,288,295):
  marks.append({**n,'true_material_surface_readback':{role:actual_misc(v,f,d)for role,v in faces.items()}})
assert len(rows)==148 and [x['output_ordinal'] for x in rows]==list(range(147,295))
assert len({x['camera'] for x in rows})==4
lit=[x['blender_f']for x in rows if x['real_blinker_enabled']]
assert lit and min(lit)<268
out.write_text(json.dumps({'schema':1,'scope':'s02_numeric_only_actual_loaded_no_pixels_or_approval','native_sha256':hashlib.file_digest(Path(b.data.filepath).open('rb'),'sha256').hexdigest(),
 'frames':rows,'true_material_witnesses':marks,'seam_candidate_only_f143_to_f152':seam,
 'actual_lit_blinker_frames':lit,'seam_status':'PENDING_COMPARISON_TO_ACTUAL_S01_LOCK_NOT_INHERITED','must_check_later':['final S01 comparison','silent story readability','phone-size cue and approved actual pictures']},indent=2)+'\n')
