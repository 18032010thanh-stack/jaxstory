"""Read-only actual global current source recipe anchors, not final future positions or scene lock."""
import bpy as b,hashlib,json,sys
from pathlib import Path
role,clock,out=map(Path,sys.argv[-3:]);S=b.context.scene
src=json.loads(role.read_text());C=json.loads(clock.read_text());assert S.frame_start==0 and S.frame_end>=1180
assert len(src['roles'])==9 and len(C['output_to_source_ordinal'])==1181
rows=[]
for item in src['roles']:
 actor=item['canonical_target'];name='DAD | R6' if actor=='DadTank' else actor;o=S.objects[name]
 for n in item['actual_output_reference_ordinals']:
  S.frame_set(n);b.context.view_layer.update();d=b.context.evaluated_depsgraph_get()
  meshes=[x for x in o.children_recursive if x.type=='MESH'];present=sum(not x.evaluated_get(d).hide_render for x in meshes)
  rows.append({'role':item['role_id'],'canonical_actor':actor,'source_ordinal':C['output_to_source_ordinal'][n],'output_ordinal':n,
   'actual_current_base_actor_world_xyz':list(o.evaluated_get(d).matrix_world.translation),'actual_current_base_mesh_children_present_count':present,
   'actual_current_base_camera':S.camera.name})
out.write_text(json.dumps({'status':'actual read-only full current existing recipe role anchors, future scenes still unapproved/not final target coordinates; no guessed positions or source frame rendering',
 'actual_current_existing_native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'source_role_evidence_sha256':hashlib.sha256(role.read_bytes()).hexdigest(),
 'actual_source_clock_sha256':hashlib.sha256(clock.read_bytes()).hexdigest(),'actual_whole_source_role9':True,'actual_role_reference_samples':rows},indent=2)+'\n')
print('Actual existing full native read-only role anchors',len(rows),'all9 source roles; future scene target approval pending',flush=True)
