"""Verify reopened actual R30 native independently of author bpy session. No pixels."""
from pathlib import Path
import json,sys,hashlib
import bpy as b
args=sys.argv[sys.argv.index('--')+1:]
assert len(args) in (2,3)
author,output=map(Path,args[:2])
res=Path(args[2]) if len(args)==3 else None
source=Path(__file__).with_name('source_style_r30.py')
# Load only fixed definitions, not author CLI. Explicitly permit approved phone derivative.
code=source.read_text();marker="args=sys.argv[sys.argv.index('--')+1:];assert len(args)==2"
assert code.count(marker)==1
defs=code.split(marker)[0]
assert defs.count("assert (S.frame_start,S.frame_end,S.render.fps,S.render.resolution_x,S.render.resolution_y)==(0,163,30,1080,1920)")==1
defs=defs.replace("assert (S.frame_start,S.frame_end,S.render.fps,S.render.resolution_x,S.render.resolution_y)==(0,163,30,1080,1920)","assert (S.frame_start,S.frame_end,S.render.fps)==(0,163,30) and (S.render.resolution_x,S.render.resolution_y) in ((1080,1920),(432,768))")
ns={};exec(compile(defs,str(source),'exec'),ns)
d=json.loads(author.read_text());sha=ns['sha'];S=b.context.scene;p=Path(b.data.filepath);actual=sha(p)
if res is None:
 assert (S.render.resolution_x,S.render.resolution_y)==(1080,1920) and actual==d['current_candidate_native_sha256']
else:
 q=json.loads(res.read_text())
 assert q['only_resolution_changed'] and q['preview_only'] and q['actual_phone_native_sha256']==actual and q['source_full1080_native_sha256']==d['current_candidate_native_sha256']
 assert (S.render.resolution_x,S.render.resolution_y)==(432,768)
S.frame_set(0);b.context.view_layer.update()
assert ns['matmesh_structure']()==d['geometry_structure_sha256']
protected=ns['canonical']();assert len(protected)==57 and protected==d['protected_actor_material_signatures'] and 'Gift wrap Carmine'in protected
observed={n:ns['material_state'](n)for n in d['actual_changed_art_materials']}
assert observed=={n:v['after']for n,v in d['actual_changed_art_materials'].items()} and all(v['protected_count']==0 for v in observed.values())
actual_state,lights=ns['states']()
assert ns['H'](actual_state)==d['actual_current_source_state_hash']
assert lights==d['actual_after164_light_data']
assert ns['scene_view']()==d['actual_after_view_world']
assert lights!=d['actual_before164_light_data']
deps=json.loads((p.parent/'private-texture-dependencies.json').read_text())
for name,record in deps['files'].items():
 q=p.parent/name;assert q.is_file() and q.stat().st_size==record['bytes'] and sha(q)==record['sha256'],name
assert d['actual_all164_actor_prop_camera_light_object_transform_material_slot_states_exact'] if 'actual_all164_actor_prop_camera_light_object_transform_material_slot_states_exact'in d else d['all164_actor_prop_camera_light_object_transform_material_slot_states_exact']
result={'status':'actual reopened R30 art and source cue proof; no visual or stage approval','actual_current_native_sha256':actual,'actual_author_sha256':sha(author),'actual_source_full1080_native_sha256':d['current_candidate_native_sha256'],'preview_only':bool(res),'actual_resolution':[S.render.resolution_x,S.render.resolution_y],'actual_reopened_palette_verified':True,'actual_all_canonical_actor_materials_unchanged':True,'actual_canonical_material_count':len(protected),'actual_shared_required_art_preserved_count':1,'actual_art_material_count':len(observed),'actual_protected_actor_material_signatures':protected,'actual_changed_art_material_signatures':observed,'actual_geometry_structure_sha256':d['geometry_structure_sha256'],'actual_all164_source_state_exact':True,'actual_all164_source_state_sha256':ns['H'](actual_state),'actual_source_light_cue_data_exact':True,'actual_before_after_light_data_distinct':True,'actual_after_view_world':ns['scene_view'](),'actual_packed_dependency_count':len(deps['files']),'actual_loaded_dependency_manifest_sha256':sha(p.parent/'private-texture-dependencies.json'),'authorized_preview_only_witness_ordinals':[0,49,90,148]}
output.write_text(json.dumps(result,indent=2)+'\n')
print('Actual reopened R30 graph',len(observed),'art',len(protected),'canonical, all164 source state/cue exact')
