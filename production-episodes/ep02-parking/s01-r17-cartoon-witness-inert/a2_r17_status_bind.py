'''Current exact motion preview context. Never an authorization or a render.'''
from pathlib import Path
import hashlib,json,sys
q=Path(sys.argv[1]);h=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest();r=lambda f:json.loads((q/f).read_text());
spec=r('spec.json');a=r('native.json');nl=spec['native_blend'];assert nl=='Parking_R17_Bright_Cartoon_Witness.blend' and a['native_sha256']==h(q/nl)
assert spec['preview_only'] is True and spec['production_trial_kind']=='ep02_parking_r17_s01_bright_cartoon_six_witness_only' and spec['resolution']==[432,768] and a['frame_range']==[0,146]
old=r('r15-authoring-source-admission.json');own=r('r15-authored-motion.json')
assert old['scope']=='pre-existing exact positional/source binding authorized for R15 numerical authoring only' and own['exact_reference_clock_sha256']==old['actual_source_sha256']
assert [x[0] for x in own['six_source_action_blocks']]==[1,26,52,71,109,125]
extra={}
for f in ['s01-targeted-physical.json','s01-face-preflight.json','r15-actual-whole-optics.json','r15-actual-whole-props.json','r15-actual-world-ground.json']:
 d=r(f);assert d['native_sha256']==a['native_sha256'];extra[f]=h(q/f)
lens=r('r17-actual-phone-opto-numerics.json');art=r('r17-style-native-plan.json');recipe=r('r17_source_bright_cartoon_recipe.json')
assert lens['actual_native_sha256']==a['native_sha256'] and lens['all147_loaded'] and art['unchanged_real_147_actor_prop_matrices_and_AD_camera'] is True and recipe['witness_ordinals']==[16,37,64,105,115,138]
p={'schema':1,'authorized_witness_ordinals':recipe['witness_ordinals'],'actual_r17_new_1080_style_proof_sha256':h(q/'r17-style-native-plan.json'),'linked_phone_optical_report_sha256':h(q/'r17-actual-phone-opto-numerics.json'),'actual_style_recipe_sha256':h(q/'r17_source_bright_cartoon_recipe.json'),'preview_only':True,'neither_v11_lock_nor_carriable_output':True,'r15_exact_authored_motion_sha256':h(q/'r15-authored-motion.json'),'actual_old_native_authoring_only_evidence_sha256':h(q/'r15-authoring-source-admission.json'),'actual_new_snapshot_sha256':h(q/'native.json'),'actual_new_native_sha256':a['native_sha256'],'r15_whole_numeric':extra,'resolution':[432,768],'scope':[0,146],'approval_status':'FRESH_ACTUAL_A5_AND_ROOT_PENDING'}
(q/'r17-witness-current-exact.json').write_text(json.dumps(p,indent=2)+'\n');print('Actual exact current phone recipe/native/safety/hash; no approval.')
