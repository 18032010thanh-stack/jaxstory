"""Current scoped E115 true native witness context; no approval or render."""
from pathlib import Path
import hashlib,json,sys
q=Path(sys.argv[1]);h=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest();r=lambda f:json.loads((q/f).read_text())
spec=r('spec.json');a=r('native.json');nl=spec['native_blend'];assert nl=='Parking_R18_E115_Face_Clear_Witness.blend' and a['native_sha256']==h(q/nl)
assert spec['preview_only'] is True and spec['production_trial_kind']=='ep02_parking_r18_s01_E115_face_witness_only' and spec['resolution']==[432,768] and a['frame_range']==[0,146]
old=r('r15-authoring-source-admission.json');own=r('r15-authored-motion.json');assert own['exact_reference_clock_sha256']==old['actual_source_sha256']
extra={}
for f in ['s01-targeted-physical.json','s01-face-preflight.json','r15-actual-whole-optics.json','r15-actual-whole-props.json','r15-actual-world-ground.json']:
 d=r(f);assert d['native_sha256']==a['native_sha256'];extra[f]=h(q/f)
lens=r('r18-actual-phone-opto-numerics.json');art=r('r18-targeted-driver-face-native.json');recipe=r('r18_E115_recipe.json')
assert lens['actual_native_sha256']==a['native_sha256'] and lens['all147_loaded']
assert art['actual_current_R18_native_sha256']==a['native_sha256'] and art['only_E_camera_and_source_face_link_changed'] and art['no_visual_or_stage_approval']
assert art['untouched_five_actual_prior_witness_ordinals']==[16,37,64,105,138] and art['only_new_actual_requested_output_ordinals']==recipe['only_output_ordinals']==[115]
assert len(art['all16_actual_native_E_source_front_face_and_steering_evidence'])==16
p={'schema':1,'authorized_witness_ordinals':[115],'previous_actual_five_retained':[16,37,64,105,138],'actual_R18_targeted_E_proof_sha256':h(q/'r18-targeted-driver-face-native.json'),'linked_phone_optical_report_sha256':h(q/'r18-actual-phone-opto-numerics.json'),'actual_R18_recipe_sha256':h(q/'r18_E115_recipe.json'),'preview_only':True,'neither_v11_lock_nor_carriable_output':True,'r15_exact_authored_motion_sha256':h(q/'r15-authored-motion.json'),'actual_old_native_authoring_only_evidence_sha256':h(q/'r15-authoring-source-admission.json'),'actual_new_snapshot_sha256':h(q/'native.json'),'actual_new_native_sha256':a['native_sha256'],'r15_whole_numeric':extra,'resolution':[432,768],'scope':[0,146],'approval_status':'FRESH_ACTUAL_A5_AND_ROOT_PENDING'}
(q/'r18-witness-current-exact.json').write_text(json.dumps(p,indent=2)+'\n');print('Actual current R18 E-only native, exact previous approved five unchanged; independent gate pending.')
