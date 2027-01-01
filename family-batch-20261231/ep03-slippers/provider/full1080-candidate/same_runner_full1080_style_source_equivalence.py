"""Actual same-run full1080/432 source equivalence and previous real R29 art style lock.
No image rendering, stage promotion, or reused prior raw pixels.
"""
from pathlib import Path
import hashlib,json,sys
p=Path(sys.argv[1]);source_palette_recipe=Path(sys.argv[2]);out=Path(sys.argv[3])
def rd(n):return json.loads((p/n).read_text())
def sha(n):return hashlib.sha256((p/n).read_bytes()).hexdigest()
basis=rd('accepted-r29-style-basis.json')
assert basis['actual_approved_style_scope']==[0,49,90,148] and basis['actual_approved_style_provider_run']==53122692689 and basis['actual_approved_style_provider_job']==164501339072
assert basis['actual_prior_native_numeric_artifact_sha256']=='36ee878fa1817cc913639251f18f88c65b009779644ecce569915d02e9d356f4'
assert basis['actual_prior_style_raw_artifact_sha256']=='0021b3b64410a3130a12f2de62191e4370b8c77feecb958b15b91cfed0cd3b48'
assert hashlib.sha256(source_palette_recipe.read_bytes()).hexdigest()==basis['palette_recipe_sha256']=='231332a7bd5022370ace3cacc2d27755663f047338eaf81aeab07c2d908a3567'
a=rd('r29-palette-author.json');f=rd('r29-palette-loaded.json');h=rd('r29-palette-phone-loaded.json');res=rd('phone-native-resolution-proof.json')
assert res['source_full1080_native_sha256']==f['actual_current_native_sha256']==a['styled_full_native_sha256']==sha('native.blend')
assert res['actual_phone_native_sha256']==h['actual_current_native_sha256']==sha('r29-same-run-phone.blend')
assert res['before']['resolution']==[1080,1920] and res['after']['resolution']==[432,768] and res['only_resolution_changed']
assert all(res['before'][k]==res['after'][k]for k in res['before']if k!='resolution')
assert f['actual_loaded_resolution']==[1080,1920] and f['current_candidate_scope']==[0,163]
assert f['actual_author_palette_sha256']==h['actual_author_palette_sha256']==sha('r29-palette-author.json')
assert f['actual_geometry_structure_sha256']==h['actual_geometry_structure_sha256']==a['actual_geometry_structure_sha256']
assert f['actual_all_canonical_actor_materials_unchanged'] and h['actual_all_canonical_actor_materials_unchanged']
assert a['actual_existing_area_lights_unchanged_here'] and a['after_view_world']==basis['actual_prior_after_view_world']
assert a['canonical_actor_material_signature']==basis['actual_prior_canonical_material_signature']
project={k:{n:v[n]for n in ('source_srgb','after_linear_rgba','emission_strength','roughness','after_sha256','actual_art_object_count')}for k,v in a['palette_art_materials'].items()}
assert project==basis['actual_prior_palette_art_materials'] and a['canonical_shared_required_art_preserved_exact']==basis['actual_prior_shared_canonical_art_materials']
x=rd('current-calendar-state.json');y=rd('same-run-phone-state.json')
assert x['native_sha256']==f['actual_current_native_sha256'] and y['native_sha256']==h['actual_current_native_sha256']
assert x['objects']==y['objects'] and x['frames']==y['frames'] and len(x['frames'])==164
n=rd('native.json');eq=rd('preview-native-equivalence.json')
assert n['native_sha256']==f['actual_current_native_sha256'] and n['resolution']==[1080,1920] and n['actor_identities']==basis['actual_prior_canonical54']
assert eq['all_exact_semantic_invariants'] and eq['actual_semantic_hashes']==basis['actual_prior_source_flag_14']
assert len(eq['actual_semantic_hashes'])==14
out.write_text(json.dumps({'status':'fresh actual same-run native 1080 and 432 source A/B differ only resolution; current full1080 source and style exact accepted R29 palette',
 'actual_current_full1080_native_sha256':f['actual_current_native_sha256'],'actual_current_snapshot_sha256':sha('native.json'),'actual_same_run_phone_native_sha256':h['actual_current_native_sha256'],
 'actual_current_full_state_sha256':sha('current-calendar-state.json'),'actual_same_run_phone_state_sha256':sha('same-run-phone-state.json'),
 'actual_same_run_all164_object_rig_camera_material_slot_states_exact':True,'actual_current_geometry_structure_sha256':f['actual_geometry_structure_sha256'],
 'actual_current_palette_author_sha256':sha('r29-palette-author.json'),'actual_current_full_palette_loaded_sha256':sha('r29-palette-loaded.json'),'actual_same_run_phone_palette_loaded_sha256':sha('r29-palette-phone-loaded.json'),
 'actual_accepted_style_basis_sha256':sha('accepted-r29-style-basis.json'),'actual_all35_art_style_signatures_exact_prior':True,'actual_all57_canonical_material_signatures_exact_prior':True,
 'actual_all54_canonical_identity_exact_prior':True,'actual14_source_semantics_exact_prior':True,'actual_shared_required_original_red_exact_prior':True,
 'actual_same_run_resolution_only':[432,768,1080,1920],'actual_native_full1080_not_scaled_old_pixels':True,'current_full164_candidate_scope':[0,163],
 'no_cross_run_old_pixels_no_stage_or_full_final_approval':True},indent=2)+'\n')
print('Real same-run all164 432/1080 source geometry and prior approved R29 actual palette exact; root/A5 gate required, native full1080 not upscaled',flush=True)
