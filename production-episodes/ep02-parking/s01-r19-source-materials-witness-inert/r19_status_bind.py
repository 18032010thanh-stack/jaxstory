"""Fresh actual stock1080 source style data; fail closed on any unapproved actor/scene drift."""
from pathlib import Path
import json,hashlib,sys
q=Path(sys.argv[1]);h=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest();r=lambda n:json.loads((q/n).read_text());canonical=lambda v:hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
s=r('spec.json');N=r('native.json');A=r('r19-source-materials-native-proof.json');P=r('r19-full1080-native-basis.json');G=r('r19-current-material-world-probe.json');C=r('r19-accepted-local-native-basis.json')
assert s['native_blend']=='Parking_R19_Stock1080_Witness.blend' and s['resolution']==N['resolution']==[1080,1920] and s['output_ordinals']==N['frame_range']==[0,146]
assert s['production_trial_kind']=='ep02_s01_r19_stock1080_source_style_4witness_only' and s['preview_only'] is False and s['style_witness_only'] is True
assert N['native_sha256']==h(q/s['native_blend'])==P['new_actual_stock1080_native_sha256']==G['actual_native_sha256']
assert A['whole147_actor_prop_camera_and_local_driver_light_state_exact'] and A['only_actual_material_world_and_two_source_sun_values_changed'] and A['actual_new_R19_native_sha256']==P['actual_phone_authored_native_sha256']
assert C['actual_actor_identity24']==N['actor_identities'] and len(N['frames'])==147
different=[k for k,v in C['actual_local_native_all147_semantic_fingerprints'].items()if canonical(N[k])!=v]
assert not different,('Actual current source R19 normalized geometry/material rows do not match the already verified local native authoring',different)
assert canonical({k:v['fixed']for k,v in N['frames'].items()})==C['historical_R18_fixed_frames_equal_local_R19']
worlddiff=[k for k,v in C['actual_current_material_world_graph_fingerprints'].items()if canonical(G[k])!=v]
assert not worlddiff,('Actual provider material/lighting graph differs from approved source correction recipe',worlddiff)
assert sorted({x['object']for x in A['changed_authored_surface_materials']}|{'Late morning road-side key','Broad pale outdoor bounce'})==C['actual_current_expected_61_art_modified_names']
O=r('r19-actual-stock1080-opto-numerics.json');front=r('r19-full1080-current-front-face.json')
assert O['actual_native_sha256']==N['native_sha256']==front['actual_current_R18_native_sha256'] and O['all147_loaded'] and not O['issues'] and front['actual_fresh_1080_scene_readback'] and len(front['all16_actual_native_E_source_front_face_and_steering_evidence'])==16
assert all(not x['near_clip_geometry'] and not x['camera_inside_closed_solid']for x in N['cinematic'].values())
extra={}
for n in ['s01-targeted-physical.json','s01-face-preflight.json','r15-actual-world-ground.json','r19-current-material-world-probe.json','r19-source-materials-native-proof.json','r19-full1080-native-basis.json','r19-full1080-current-front-face.json','r19-actual-stock1080-opto-numerics.json']:
 extra[n]=h(q/n)
v={'schema':1,'authorized_witness_ordinals':[16,37,105,115],'actual_new_native_sha256':N['native_sha256'],'actual_new_snapshot_sha256':h(q/'native.json'),
'style_witness_only':True,'preview_only':False,'resolution':[1080,1920],'actual_147_source_fixed_geometry_clock_cast_camera_contact_exact_local_source':True,
'actual_source_world_graph_and_authored_art_exact_local_source':True,'historical_actual_R18_physically_exact_baseline':C['historical_actual_R18_snapshot_sha256'],
'accepted_local_no_raster_basis_sha256':h(q/'r19-accepted-local-native-basis.json'),'actual_r19_recipe_sha256':h(q/'r19_source_materials_recipe.json'),
'actual_source_correction_commit':C['owner_source_specific_style_commit'],'source_numeric_supplements':extra,'no_visual_or_stage_approval':True}
(q/'r19-current-source-style-binding.json').write_text(json.dumps(v,indent=2)+'\n')
