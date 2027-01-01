"""Copy only validated numeric/provider preflight, never the scratch content."""
import collections,gzip,hashlib,json,os,sys
import provider_r30_source_style_gate as provider_gate
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import manifest_preflight
p,out,donor_path=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True)
assert os.getenv('GITHUB_ACTIONS')=='true' and os.getenv('GITHUB_REPOSITORY')=='18032010thanh-stack/jaxstory'
n=(p/'native.json').read_bytes();d=json.loads(n)
assert d['method']=='actual-loaded-blender-style-v1' and d['frame_range']==[0,163]
assert d['native_sha256']==hashlib.sha256((p/'native.blend').read_bytes()).hexdigest()
prov=provider_gate.provider(provider_gate.env());evidence=provider_gate.gate_expected(provider_gate.env(),p,prov,d)
manifest=manifest_preflight.check(p,provider_gate.REQUIRED,donor_path)
(out/'manifest-pre-review.json').write_text(json.dumps(manifest,indent=2)+'\n')
hits=collections.defaultdict(list)
for f,row in d['diagnostics'].items():
 for a,b,q in row['intersection_candidates']:hits[(a,b)].append([int(f),q])
summary={'stage':'V1.1','episode':'ep03-slippers','scene':'s01','evidence_scope':d['frame_range'],
 'provider_env':{k:os.environ[k] for k in ('GITHUB_RUN_ID','GITHUB_RUN_ATTEMPT','GITHUB_SHA','GITHUB_JOB','RUNNER_NAME')},
 'job_id':prov['job']['id'],'approval_binding':evidence,
 'native_sha256':d['native_sha256'],'native_evidence_sha256':hashlib.sha256(n).hexdigest(),
 'protected_actor_identities':d['actor_identities'],'evaluated_frames':len(d['frames']),
 'camera_solid_or_near_flags':[int(i) for i,x in d['cinematic'].items() if x['camera_inside_closed_solid'] or x['near_clip_geometry']],
 'intersection_candidates':[{'actor':a,'art':b,'ordinals_count':len(r),'first':r[0],'last':r[-1]} for (a,b),r in sorted(hits.items())],
 'scope_objects_and_cameras':(json.loads((p/'scope.json').read_text())['after'] if (p/'scope.json').exists() else None),
 'actual_pre_review_manifest_check':{'status':manifest['status'],'immutable_input_name_count':manifest['immutable_input_name_count'],'present_count':len(manifest['present_immutable_input_sha256']),'pending_count':len(manifest['pending_independent_review_names']),'primary_source_clock_sha256':manifest['primary_source_clock_sha256']},
 'approval_status':'PENDING_A5_AND_ROOT','render_state':'NOT_STARTED'}
with gzip.open(out/'native-numeric.json.gz','wb') as z:z.write(n)
receipt=json.loads((p/'collector-receipt.json').read_text())
assert receipt['actual_target_native_sha256']==d['native_sha256'] and receipt['actual_target_snapshot_sha256']==summary['native_evidence_sha256']
assert receipt['provider_run_id']==int(os.environ['GITHUB_RUN_ID']) and receipt['provider_run_attempt']==int(os.environ['GITHUB_RUN_ATTEMPT']) and receipt['workflow_head']==os.environ['GITHUB_SHA']
assert receipt['actual_selected_code_sha256'] in ('d266afa893705931f38fb8b206e8b9c06ab86f7ce54d9b1f82f24c0337d5ce4a','93d240097da05f27f310f1b948bb25a47719b2d36bb1a8697d0186449a3f0dd1')
select={'byte_verified_exact_cache':'d266afa893705931f38fb8b206e8b9c06ab86f7ce54d9b1f82f24c0337d5ce4a','stock_reference_fallback':'93d240097da05f27f310f1b948bb25a47719b2d36bb1a8697d0186449a3f0dd1'}
assert select[receipt['selected_collector']]==receipt['actual_selected_code_sha256']==hashlib.sha256(Path('production-v1-system/style_collect.py').read_bytes()).hexdigest()
summary['actual_collector_selection']=receipt['selected_collector']
summary['actual_collector_sha256']=receipt['actual_selected_code_sha256']
(out/'collector-receipt.json').write_bytes((p/'collector-receipt.json').read_bytes())
(out/'provider-native-proof.json').write_text(json.dumps(summary,indent=2)+'\n')

active=json.loads((p/'active-s01-entire.json').read_text())
assert active['frames']==list(range(164)) and not active['candidate_intersections']
(out/'active-s01-entire.json').write_text(json.dumps(active,indent=2)+'\n')

wrap=json.loads((p/'wrap-semantic.json').read_text())
assert wrap['ordinals']==list(range(37,62)) and not wrap['issues']
(out/'wrap-semantic.json').write_text(json.dumps(wrap,indent=2)+'\n')
scope_vis=json.loads((p/'scope-visibility.json').read_text())
assert scope_vis['range']==[0,163] and scope_vis['before_frame_hashes']==scope_vis['after_frame_hashes'] and scope_vis['exact_all_164_visible_actor_anchor_light_camera_state_hash_parity']
broad=json.loads((p/'active-all-story-physics.json').read_text())
assert broad['ordinals']==list(range(164)) and broad['native_sha256']==d['native_sha256']
roll_support=json.loads((p/'roll-support.json').read_text())
assert roll_support['native_sha256']==d['native_sha256'] and roll_support['ordinals']==list(range(164)) and not roll_support['issues']
material=json.loads((p/'physical-material-gate.json').read_text())
assert not material['unexpected_material_pairs'] and material['active_diagnostic_sha256']==hashlib.sha256((p/'active-all-story-physics.json').read_bytes()).hexdigest() and material['actual_roll_support_sha256']==hashlib.sha256((p/'roll-support.json').read_bytes()).hexdigest()
custody=json.loads((p/'custody-semantic.json').read_text())
assert custody['native_sha256']==d['native_sha256'] and not custody['issues'] and custody['custody_ordinals']==list(range(62,134))
live=json.loads((p/'live-face.json').read_text())
assert live['native_sha256']==d['native_sha256'] and live['frame_range']==[0,163] and len(live['roles'])==9
intent=live['source_intent_redhead_s01']
assert [(z['range'],z['misc']) for z in intent]==[([0,16],117),([17,36],98),([37,61],34),([62,101],1),([102,125],24),([126,163],102)]
ground=json.loads((p/'true-ground-support.json').read_text())
assert ground['native_sha256']==d['native_sha256'] and ground['ordinals']==list(range(164))
assert ground['source_action_role_frames']==240 and not ground['unexpected_source_action_support_rows']
# Actual same runner native root transforms as well as true architecture support:
# independently match official current fixed actor anchors, not a prior local/runner result.
ground_anchor_max=0.
for row in ground['rows']:
 a=d['frames'][str(row['ordinal'])]['fixed']['actor_anchors'][row['role']]['root']
 delta=sum((x-y)**2 for x,y in zip(row['actor_root_world'],a))**.5
 ground_anchor_max=max(ground_anchor_max,delta)
assert ground_anchor_max<1e-5
assert len(ground['row_source_action_nearest_clearance_world'])==2
optical=json.loads((p/'actual-visual-rays.json').read_text())
assert optical['native_sha256']==d['native_sha256'] and not optical['issues'] and not optical['baseline_diagnostic_only']
opt_rows={r['ordinal']:r for r in optical['observations']}
assert set(opt_rows)=={*range(17),*range(37,102),*range(134,164)}
assert opt_rows[0]['actor_vertical_fill']>=.62
assert opt_rows[0]['actual_window_depth']['actual_exterior_hit_count']>0
assert opt_rows[49]['actual_window_depth']['actual_exterior_hit_count']>0 and opt_rows[49]['actual_gold_ribbon_visible_mesh_names'] and opt_rows[49]['actual_paper_roll']['visible_surface_rays']>0
assert opt_rows[90]['source_visible_blue_gift']['visible_surface_rays']>=8 and opt_rows[90]['actual_receiver_face']['actual_selected_misc']==1 and opt_rows[90]['actual_receiver_face']['actual_face_visible_count']>=3
assert all(opt_rows[f]['original_roll_pattern_restored']==0. and not opt_rows[f]['new_window_depth_objects_render_enabled'] for f in range(134,164))
cinema=json.loads((p/'cinematic-pre-advertise.json').read_text())
assert cinema['status'].startswith('PASS actual unmodified official source-relative camera guard')
assert cinema['actual_native_sha256']==d['native_sha256'] and cinema['actual_snapshot_sha256']==summary['native_evidence_sha256']
assert cinema['strict_source_plan_sha256']==hashlib.sha256((p/'s01-source-cinematic-strict.json').read_bytes()).hexdigest()
assert cinema['official_guard_sha256']==hashlib.sha256(Path('production-v1-system/cinematic_guard.py').read_bytes()).hexdigest()
assert cinema['unchanged_source_minima']==[2,1,1,2,1,1]
assert len(cinema['official_report']['segments'])==6 and cinema['official_report']['segments'][0]['actual_distinct_art_hits']>=2
assert all(all(q['object'] is not None for q in row['rays']) for row in cinema['actual_hook_coarse_rays'])
(out/'cinematic-pre-advertise.json').write_bytes((p/'cinematic-pre-advertise.json').read_bytes())
(out/'s01-source-cinematic-strict.json').write_bytes((p/'s01-source-cinematic-strict.json').read_bytes())
summary['actual_pre_advertisement_official_cinematic_guard']={'status':cinema['status'],'strict_source_minima':cinema['unchanged_source_minima'],'actual_midpoint_art_counts':[q['actual_distinct_art_hits'] for q in cinema['official_report']['segments']],'actual_guard_sha256':cinema['official_guard_sha256'],'actual_pre_advertise_sha256':hashlib.sha256((p/'cinematic-pre-advertise.json').read_bytes()).hexdigest(),'no_review_or_image_permission':True}
shade=json.loads((p/'shade-light-loaded.json').read_text());shadesrc=json.loads((p/'shade-light-source.json').read_text())
control=json.loads((p/'r29-control-phone-resolution-proof.json').read_text()); assert shade['actual_native_sha256']==control['actual_phone_native_sha256'] and shade['actual_same_run_before_after_source_sha256']==hashlib.sha256((p/'shade-light-source.json').read_bytes()).hexdigest()
assert shade['actual164_ordinals']==list(range(164)) and not shade['issues'] and shade['actual_non_hook_147_exact_original_light_states'] and shade['actual_f0_match_selected_balanced_light_values']
assert all(shade['actual_f49_f90_f148_old_light_state_preserved'].values()) and shadesrc['non_hook_147_exact_original_light_frames'] and not shadesrc['issues']
assert shade['actual_source_canonical_materials']['actual_mom_genuine_live_packed_source']['mint_arm.png']['actual_packed_sha256']=='055e7aa4af0b08dfe29809fa72236cc824192c2e41666a2492a6c456501fe25a'
assert shade['actual_source_canonical_materials']['actual_mom_genuine_live_packed_source']['mint_torso.png']['actual_packed_sha256']=='622c27b1e2441c118ec2b3720ae851d76a70b884ad77bd7cd8c283afd1865d24'
for name in ('shade-light-source.json','shade-light-loaded.json'):(out/name).write_bytes((p/name).read_bytes())
summary['actual_historical_r29_control_shade_only']={'actual_shade_source_sha256':shade['actual_same_run_before_after_source_sha256'],'actual_control_native_sha256':shade['actual_native_sha256'],'actual_reopened_light_sha256':hashlib.sha256((p/'shade-light-loaded.json').read_bytes()).hexdigest(),'actual_scope':[0,16],'actual_all164_loaded':True,'actual_non_hook147_original_light_states':True,'old_control_prior_49_90_148_light_states_preserved':shade['actual_f49_f90_f148_old_light_state_preserved'],'genuine_live_mint_texture_SHA_preserved':True,'not_current_r30_shade_claim':True,'no_visual_claim':True}
equiv=json.loads((p/'preview-native-equivalence.json').read_text());complete=json.loads((p/'complete-source-causal-supplement.json').read_text());res=json.loads((p/'phone-native-resolution-proof.json').read_text())
assert equiv['all_exact_semantic_invariants'] and equiv['old_control_shade_field_not_current_light_claim'] and equiv['old_control_full_optic_checksum_not_current_light_claim'] and equiv['actual_current_112_all_nonlight_source_optics_exact'] and equiv['actual_current_30_calendar_light_values_verified_exact'] and len(equiv['actual_current_nonlight_semantic_hashes'])==13 and equiv['actual_current_r30_source_light_cue_data_distinct_verified'] and equiv['actual_164_source_visible_causal_observations']==164 and not equiv['different_semantic_fields'] and equiv['current_actual_full1080_native_sha256']==d['native_sha256'] and equiv['actual_full1080_and_phone_same_geometry_pose_light_graph_exact']
assert complete['native_sha256']==d['native_sha256'] and not complete['issues'] and len(complete['actual_omitted_beat_visibility_observations'])==52
assert res['preview_only'] and res['source_full1080_native_sha256']==d['native_sha256'] and res['after']['resolution']==[432,768] and res['only_resolution_changed']
for name in ('accepted-r27-basis.json','preview-native-equivalence.json','complete-source-causal-supplement.json','phone-native-resolution-proof.json','calendar-motion-loaded.json','calendar-motion-author.json','calendar-frozen-delta.json'):(out/name).write_bytes((p/name).read_bytes())
summary['actual_full1080_source_preflight']={'production_candidate_only':True,'resolution':[1080,1920],'whole_source_ordinals':[0,163],'same_source_accepted_r27_basis_sha256':hashlib.sha256((p/'accepted-r27-basis.json').read_bytes()).hexdigest(),'actual_accepted_source_equivalence_sha256':hashlib.sha256((p/'preview-native-equivalence.json').read_bytes()).hexdigest(),'actual_all164_source_subject_visibility':True,'actual_full_causal_52_supplement_sha256':hashlib.sha256((p/'complete-source-causal-supplement.json').read_bytes()).hexdigest(),'actual_calendar_motion_loaded_sha256':hashlib.sha256((p/'calendar-motion-loaded.json').read_bytes()).hexdigest(),'actual_calendar_original_frozen_delta_sha256':hashlib.sha256((p/'calendar-frozen-delta.json').read_bytes()).hexdigest(),'no_motion_or_production_claim':True}
vis=json.loads((p/'official-pair-visibility.json').read_text())
assert vis['native_sha256']==d['native_sha256'] and vis['official_snapshot_sha256']==summary['native_evidence_sha256'] and vis['ordinals']==list(range(164))
# Same exact active candidate triangle count agreement with independently evaluated current role visibility.
candidate_index={}
for pair in broad['pairs']:
 key=tuple(sorted((pair['actor_or_prop'],pair['other'])))
 candidate_index[key]={int(f):count for f,count in pair['frames']}
for pair in vis['pairs']:
 assert not pair['active_count_disagreements'],('same-run active BVH count disagreement',pair['a'],pair['b'])
 for f,count in pair['active']:
  assert candidate_index.get(tuple(sorted((pair['a'],pair['b']))),{}).get(f)==count,('active official candidate omitted by actual broad diagnostic',pair['a'],pair['b'],f)
for name in ('scope-visibility.json','active-all-story-physics.json','roll-support.json','physical-material-gate.json','custody-semantic.json','live-face.json','official-pair-visibility.json','true-ground-support.json','actual-visual-rays.json'):
 (out/name).write_bytes((p/name).read_bytes())
summary['actual_scope_visibility_reduction']={'before':scope_vis['before'],'after':scope_vis['after'],'all164_exact_visible_state_parity':True}
summary['actual_active_pair_types']=len(broad['pairs'])
summary['actual_expected_contact_review_counts']=material['pairs_for_independent_review']
summary['unexpected_material_pairs']=0
summary['actual_live_face_roles_and_ordinals']=[9,164]
summary['actual_source_intent_redhead_s01']=intent
style_optics=json.loads((p/'r30-optics-source-supersession.json').read_text());old_optics=json.loads((p/'r29-control-actual-visual-rays.json').read_text())
assert style_optics['actual_current_native_sha256']==d['native_sha256'] and style_optics['actual_historical_control_native_sha256']==old_optics['native_sha256']==control['actual_phone_native_sha256']
assert style_optics['actual_current_raw_optic_sha256']==hashlib.sha256((p/'actual-visual-rays.json').read_bytes()).hexdigest()
assert style_optics['actual_old_control_raw_sha256']==hashlib.sha256((p/'r29-control-actual-visual-rays.json').read_bytes()).hexdigest()
assert style_optics['actual_all112_current_source_visibility_nonlight_exact'] and style_optics['actual_current_and_control_all112_readability_issues_zero'] and style_optics['actual_current_30_calendar_source_light_dicts_exact_author_before_after']
assert [r['ordinal']for r in style_optics['explicit_changed_calendar_light_rows']]==list(range(134,164)) and all(r['changed_keys']==['actual_original_light_energies']for r in style_optics['explicit_changed_calendar_light_rows'])
for name in ('r29-control-actual-visual-rays.json','r30-optics-source-supersession.json'):(out/name).write_bytes((p/name).read_bytes())
summary['actual_source_optical_lighting_supersession']={'actual_old_control_optic_sha256':style_optics['actual_old_control_raw_sha256'],'actual_current_optic_sha256':style_optics['actual_current_raw_optic_sha256'],'actual_current_optic_comparison_sha256':hashlib.sha256((p/'r30-optics-source-supersession.json').read_bytes()).hexdigest(),'actual_all112_nonlight_optics_exact':True,'actual_30_calendar_light_rows_exact_owner_source_cues':True,'actual_source_optical_issues_zero':True,'no_visual_claim':True}
summary['actual_source_optical_surface_preflight']={'actual_observation_count':len(opt_rows),'issues':optical['issues'],
 'f0_actor_vertical_fill':opt_rows[0]['actor_vertical_fill'],'f0_actual_exterior_depth_rays':opt_rows[0]['actual_window_depth']['actual_exterior_hit_count'],
 'f49_actual_roll_own_surface_rays':opt_rows[49]['actual_paper_roll']['visible_surface_rays'],'f49_actual_gold_ribbon_visible_mesh_names':opt_rows[49]['actual_gold_ribbon_visible_mesh_names'],
 'f90_actual_blue_gift_surface_rays':opt_rows[90]['source_visible_blue_gift']['visible_surface_rays'],'f90_actual_receiver_face_visible_samples':opt_rows[90]['actual_receiver_face']['actual_face_visible_count'],
 'f134_163_calendar_source_isolation_geometry_exact_and_light_data_explicit_new_source_cue':True,'no_actual_visual_pixel_claim_before_independent_actual_retakes':True}

summary['actual_true_ground_support']={'source_action_role_frames':ground['source_action_role_frames'],
 'nearer_sole_clearance_world':ground['row_source_action_nearest_clearance_world'],
 'actual_provider_root_anchor_max_delta_world':ground_anchor_max,
 'source_action_support_alerts':len(ground['unexpected_source_action_support_rows']),
 'calendar_only_offscreen_support_alerts':len(ground['calendar_only_nonpresented_support_alerts']),
 'calendar_only_is_excluded_from_visible_ground_gate_not_hidden_or_repaired':True}

summary['actual_source_custody_issues']=0
summary['actual_official_visibility_candidate_events']=vis['official_candidate_events']
pa=json.loads((p/'r29-palette-author.json').read_text());pl=json.loads((p/'r29-palette-loaded.json').read_text())
r30a=json.loads((p/'r30-style-author.json').read_text());r30l=json.loads((p/'r30-style-loaded.json').read_text())
assert pl['actual_current_native_sha256']==control['actual_phone_native_sha256'] and pl['actual_author_palette_sha256']==hashlib.sha256((p/'r29-palette-author.json').read_bytes()).hexdigest()
assert pl['actual_reopened_palette_verified'] and pl['actual_all_canonical_actor_materials_unchanged'] and pa['actual_required_art_materials_complete'] and pa['actual_existing_area_lights_unchanged_here']
assert control['source_full1080_native_sha256']==pa['styled_full_native_sha256']==r30a['before_native_sha256']
phone=json.loads((p/'r30-style-loaded-phone.json').read_text()); assert phone['actual_current_native_sha256']==res['actual_phone_native_sha256'] and phone['actual_all164_source_state_sha256']==r30l['actual_all164_source_state_sha256'] and phone['actual_after_view_world']==r30l['actual_after_view_world']
assert r30l['actual_resolution']==[1080,1920] and r30l['preview_only'] is False and r30l['actual_current_native_sha256']==d['native_sha256'] and r30l['actual_author_sha256']==hashlib.sha256((p/'r30-style-author.json').read_bytes()).hexdigest()
assert r30l['actual_reopened_palette_verified'] and r30l['actual_all_canonical_actor_materials_unchanged'] and r30l['actual_canonical_material_count']==57 and r30l['actual_all164_source_state_exact'] and r30l['actual_source_light_cue_data_exact'] and r30l['actual_before_after_light_data_distinct']
assert r30a['actual_before164_light_data']!=r30a['actual_after164_light_data'] and r30a['all164_actor_prop_camera_light_object_transform_material_slot_states_exact']
assert r30l['authorized_preview_only_witness_ordinals']==[0,49,90,148]
for name in ('r29-palette-author.json','r29-palette-loaded.json','r29-control-phone-resolution-proof.json','r30-style-author.json','r30-style-loaded.json','r30-style-loaded-phone.json'):(out/name).write_bytes((p/name).read_bytes())
summary['actual_r30_source_style_candidate']={'author_style_sha256':r30l['actual_author_sha256'],'loaded_style_sha256':hashlib.sha256((p/'r30-style-loaded.json').read_bytes()).hexdigest(),'actual_art_material_count':r30l['actual_art_material_count'],'actual_shared_required_art_preserved_count':r30l['actual_shared_required_art_preserved_count'],'actual_canonical_material_count':r30l['actual_canonical_material_count'],'actual_nonlight_source_state_exact':True,'actual_source_light_cues_changed_and_reopened_exact':True,'actual_historical_r29_control_not_current_style':True,'current_witness_only':[0,49,90,148],'no_visual_or_motion_claim':True}
(out/'provider-native-proof.json').write_text(json.dumps(summary,indent=2)+'\n')
actual_donor=donor_path.read_bytes(); neutral=json.loads(actual_donor)
assert receipt['actual_neutral_snapshot_sha256']==hashlib.sha256(actual_donor).hexdigest() and receipt['actual_neutral_native_sha256']==neutral['native_sha256']
neutral_live=json.loads((p/'neutral-live-face.json').read_text())
assert neutral_live['native_sha256']==neutral['native_sha256'] and neutral_live['frame_range']==[0,0] and set(neutral_live['roles'])==set(live['roles'])
# Same source-canonical active shader and exact authorized input selection map; target may animate
# authentic expressions during scene, but it must not swap actual rig or authored face-source bytes.
for role in neutral_live['roles']:
 assert neutral_live['roles'][role]['shader']==live['roles'][role]['shader']
 assert neutral_live['roles'][role]['authorized_sources']==live['roles'][role]['authorized_sources']
(out/'neutral-live-face.json').write_bytes((p/'neutral-live-face.json').read_bytes())
assert neutral['method']=='actual-loaded-blender-style-v1' and neutral['frame_range']==[0,0]
diffs=[(role,key) for role,dig in d['actor_identities'].items() for key,h in dig.items() if neutral['actor_identities'].get(role,{}).get(key)!=h]
assert set(neutral['actor_identities'])==set(d['actor_identities'])
(out/'donor.json').write_bytes(actual_donor)
(out/'neutral-donor-summary.json').write_text(json.dumps({'native_donor_sha':neutral['native_sha256'],'snapshot_sha256':hashlib.sha256(actual_donor).hexdigest(),'neutral_identity_mismatches':diffs,'status':'numeric identity check, independent QA pending'},indent=2)+'\n')
