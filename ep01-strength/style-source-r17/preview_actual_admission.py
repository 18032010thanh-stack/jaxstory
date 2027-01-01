"""Summarize exact actual preview-native semantic and collision gates.

Does not start GitHub, render, issue A5/Root approval or authorize anything.
A separate live provider verifier binds this exact report and each tool file.
"""
from pathlib import Path
import os
from prior_source_compare import check as exact_source_look_delta
import hashlib,json,sys
from raster_scope import PURPOSE,SOURCE,N as PREVIEW
SCOPE=[0,148]
def r(p):return json.loads(p.read_text())
def h(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(ok,e):
 if not ok:raise ValueError(e)
def build(j):
 s=r(j/'spec.json'); native=r(j/'native.json'); stage=r(j/'preview-raster-contract.json')
 props=r(j/'causal-frame-native.json'); sub=r(j/'causal-subframe-native.json'); gait=r(j/'grounded-gait-probe.json'); misc=r(j/'live-misc-surface-proof.json')
 clock=r(j/'source-clock.json'); shape=r(j/'ceiling-source-cues.json');weak_actor_clearance=r(j/'fridge-focused-native-physical.json')
 need(s['native_blend']==PREVIEW and s['episode']=='ep01-strength' and s['scene']=='s01-home' and
      s['production_trial_kind']==PURPOSE and s['preview_only'] is True and s['no_final_artifact'] is True and
      s['output_ordinals']==SCOPE and s['resolution']==[1080,1920] and s['blender_first_frame']==1,'Wrong exact new color-witness native shape')
 common=h(j/PREVIEW)
 need(common==props['sha256']==sub['exact_native_sha']==gait['native_sha']==stage['preview_native_sha256']==native['native_sha256']==misc['actual_native_sha256']==shape['native_sha256'],'Wrong actual reopened report native hashes')
 need(weak_actor_clearance['native_sha256']==common and [x['o'] for x in weak_actor_clearance['rows']]==list(range(53)),'Incomplete actual weak father support/solid geometry')
 quarters=weak_actor_clearance['opening_hair_clearance_quarter_subframes']
 need([x['ordinal'] for x in quarters]==[i/4 for i in range(24*4,33*4+1)] and not any(x['hair_or_face_against_solid_fridge'] for x in quarters) and
      not any(x['head_hair_vs_fridge_solids_forbidden'] or x['right_arm_hand_vs_nonhandle_fridge_solids_forbidden'] for x in weak_actor_clearance['rows']),
      'Actual existing freezer contact blocks scene; do not confuse intentional working grip with forbidden hair or face')
 need(native['method']=='actual-loaded-blender-style-v1' and native['resolution']==[1080,1920] and
      native['frame_range']==SCOPE and set(map(int,native['frames']))==set(range(149)) and len(native['diagnostics'])==149,'Incomplete formal preview preflight')
 need(not sub['door_collisions'] and not sub['board_collisions'] and sub['door_samples']==224 and sub['board_samples']==80,'Unreleased, masked, or interfering physical motion')
 motion=gait['rows'];stance=[(float(i),x['world_anchored'],x['actual_native_marker_residual'])for i,x in motion.items() if 'world_anchored' in x]
 need(set(map(float,motion))=={118+i/4 for i in range(121)},'Missing finite 4× source-quarter gait grid')
 need([(i,n) for i,n,_ in stance if 123<=i<=130]==[(123.,'Left'),(124.,'Left'),(125.,'Right'),(126.,'Right'),(127.,'Right'),(128.,'Right'),(129.,'Left'),(130.,'Left')],'Actual alternating stance is missing')
 need(max(x[2]for x in stance)<1e-4,'Original same-material planted point slid')
 need(min(x[s0]['z']for x in motion.values() for s0 in ('Left','Right'))>-.009 and not any(x['right_sleeve_through_solid_door'] or min(x[s0]['z'] for s0 in ('Left','Right'))>.015 for x in motion.values()),'Current rooted or swing motion penetrates or floats')
 tempo=[{'ordinal':i,'leg':n,'degrees':x[n]['angle_delta_degrees']}for i,x in motion.items() for n in ('Left','Right') if (x[n]['angle_delta_degrees']or 0)>25.]
 # Preserve the actual fast-direction witnesses for A5's whole-preview judgment:
 # this numeric contract cannot grant a perceptual pass or authorize a final.
 need(len(misc['rows'])==149 and not misc['fail'] and all(len(x['actual_visible_roles'])==1 for x in misc['rows']),'Missing active authentic shader')
 need(stage['preview_only'] is True and stage['eligible_for_stage_lock'] is False and stage['resolutions']=={'source':[1080,1920],'preview':[1080,1920]},'Invalid preview raster lock')
 need(clock['source_sha256']==SOURCE and clock['output_to_source_ordinal'][:150]==list(range(0,300,2)),'Exact original source clock unavailable')
 need(len(shape['scoped_upper_room_rays'])==65 and all(not x['open_none_count'] and x['actual_roof_hits']>=2 for x in shape['scoped_upper_room_rays']),'Room open or upper action geography lost')
 frames=props['frames'];rays={}
 def row(o):return frames[o]
 need(props['expected_output_scope']==SCOPE and [o['i'] for o in frames]==list(range(149)),'Motion rows not complete')
 lanes=[(0,24,'01A'),(25,36,'01A2'),(37,52,'01B'),(53,83,'01C'),(84,117,'01D'),(118,148,'01E')]
 for a,b,c in lanes:
  need(all(row(i)['camera']==c and row(i)['role']==('Redhead' if i>=118 else 'DAD | R6') for i in range(a,b+1)),'Lost exact map/role ownership '+c)
 margins=[]
 for q in frames:
  k=q['active_head_and_hair_box'];margins.append(min(k[0],k[1],1-k[2],1-k[3]))
 need(min(margins)>.07,'Active actual face/hair lacks safe framing for phone preview')
 board=lambda i:row(i)['board_details']
 fridge=lambda i:row(i)['fridge_details']
 need(board(97)['grip_distances'][0]<1e-4 and board(98)['grip_distances'][0]>1 and board(107)['plate_face_dot_vertical']>.97,'Board not independently releases or goes edge-on')
 need(not any(board(i)['part_actor_overlaps'] or board(i)['part_art_overlaps'] for i in range(98,118)) and
      0.0<board(117)['coffee_table_top_z_clearance_under_any_sign_parts']<.05,'Loose sign not safely settled onto set support')
 need(all(fridge(i)['door_yaw_deg']==0 for i in (118,119,120,121)) and 
      all(fridge(i)['handle_grip_firsthit']=='Redhead | Right Arm' and fridge(i)['actual_grip_distance']<=1e-4 for i in (121,122)) and
      abs(fridge(129)['door_yaw_deg'])>=78.9 and fridge(127)['shelves_actual_own_hits_total']>=60,'Missing real fridge grip/swing/empty payoff')
 need(all(row(i)['actual_face_angle_dot']>.88 and row(i)['actual_face_anchor_hits'].count('Redhead | Head')==4 for i in range(135,149)),'Frontal worried payoff absent')
 need(row(63)['brush_details']['right_grip_distance']<.004 and row(63)['brush_details']['cobalt_firsthits'].get('toothbrush_body',0)>=36,'Brush authored looked attached but not really visible')
 needs=row(63)['brush_details']['physical_bath_context']
 need(needs['Basin hollow actual pan']['actual_own_firsthits']>=5 and needs['Bathroom mirror tinted face']['actual_own_firsthits']>=10 and
      needs['Tap chrome three-piece.001']['actual_own_firsthits']>=3 and row(53)['brush_details']['cobalt_firsthits'].get('toothbrush_body',0)>=25,
      'Physical sink/brush cannot be clearly found in the actual camera')
 reach=[row(i)['dad_grip_distance']for i in range(8)]
 need(.5<reach[0]<1.1 and all(a>b for a,b in zip(reach,reach[1:])) and reach[-1]<.004,
      'Hook must start with readable distinct reaching and make real shoulder/hand contact')
 need(min(row(i)['fixed_handle_surface_hits'].get('Fridge lower functional pull',0)for i in (25,31,36))>=15,
      'The active early second angle fails to expose grip and handle')
 pin=('spec.json','preview-raster-contract.json','native.json','donor.json','contract.json','causal-frame-native.json','causal-subframe-native.json','grounded-gait-probe.json','live-misc-surface-proof.json','ceiling-source-cues.json','fridge-focused-native-physical.json','source-clock.json')
 delta=exact_source_look_delta(j,Path(os.environ['PRIOR_R16_NUMERIC_ZIP']))
 return {'schema':1,'scene_source_look_delta_sha256':h(j/'source-look-art-delta.json'),'same_prior_source_geometry_pose_all149':delta['same_actual_r16_full_source_fixed_cinematic_diagnostics_visibility'],'scope':SCOPE,'source_sha256':SOURCE,'overall_purpose':PURPOSE,'preview_only':True,
         'actual_native_sha256':common,'scene_admission_result':'PRODUCER_REOPENED_NUMERIC_CHECKS_NO_VISUAL_APPROVAL',
         'episode_final_or_stage_lock_forbidden':True,'camera_lanes':lanes,'source_first_exterior_next_scope':149,'source_board_actual_release':98,
         'whole_current_frames':149,'min_actual_head_hair_margin':min(margins),'exact_subframe_samples':{'door':224,'board':80},
         'subframe_swing_transfers_requiring_visual_review':tempo,'actual_live_role_observations':sum(len(x['actual_visible_roles']) for x in misc['rows']),
         'file_sha256':{n:h(j/n) for n in pin}}
if __name__=='__main__':
 j=Path(sys.argv[1]).resolve()
 status=0
 try:
  result=build(j)
 except ValueError as ex:
  # A completed scoped diagnostic can be safely exposed for independent
  # inspection without authorizing any picture. Never fabricate missing bytes.
  s=r(j/'spec.json');native=r(j/'native.json');stage=r(j/'preview-raster-contract.json')
  curr=h(j/PREVIEW)
  need(native['native_sha256']==stage['preview_native_sha256']==curr and s['native_blend']==PREVIEW and
       s['output_ordinals']==native['frame_range']==SCOPE and s['preview_only'] is True and len(native['frames'])==149,
       'Failed/foreign open: lack complete actual numeric basis')
  result={'schema':1,'actual_native_sha256':curr,'scope':SCOPE,'overall_purpose':PURPOSE,'preview_only':True,
          'source_sha256':SOURCE,'scene_admission_result':'HOLD_COMPLETE_ACTUAL_NUMERIC_NOT_AUTHORIZED','why':str(ex),
          'no_images_no_approval':True,'episode_final_or_stage_lock_forbidden':True,'whole_current_frames':149}
  status=18
 (j/'preview-actual-admission.json').write_text(json.dumps(result,indent=2)+'\n')
 if status:
  print('Complete current actual numeric HOLD, not a render authorization: '+result['why'])
  sys.exit(status)
