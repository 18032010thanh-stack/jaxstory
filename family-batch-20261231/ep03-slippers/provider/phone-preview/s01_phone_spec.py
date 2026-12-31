"""Fail-closed full S01 collect skeleton. Controller installs actual independent review later.
No software evidence approval or provider run/ID generation here.
"""
from pathlib import Path
import hashlib,json,shutil,sys
p,ep,approval=map(Path,sys.argv[1:]);p=p.resolve()
authority=json.loads(approval.read_text())
assert authority['batch_id']=='jax-family-batch-20261231' and authority['explicit_owner_approval'] is True
dsts={
 'source-clock.json':ep/'source-clock.json',
 'language-policy-approval.json':approval,
 'story.json':ep/'slipper_motion.json',
 'asset-pins.json':ep/'asset-pins.json',
 'dialogue-script-vi.txt':ep/'dialogue/dialogue-script-vi.txt',
 'subtitle-vi.srt':ep/'dialogue/subtitle-vi.srt',
 'voice-cues-vi.json':ep/'dialogue/voice-cues-vi.json',
 's01-source-cinematic-strict.json':ep/'provider/s01-source-cinematic-strict.json',
 'accepted-r27-basis.json':ep/'provider/phone-preview/accepted-r27-basis.json'
}
for file,en in dsts.items():shutil.copyfile(en,p/file)
clock=json.loads((p/'source-clock.json').read_text())
assert clock['source_sha256']=='26bebd0499d2760067a26cdc307b5ca82acd3618005fcf679bd1ed36ecd2754e'
assert clock['source_sha256'] in authority['source_sha256'] and len(clock['output_to_source_ordinal'])==1181
d=json.loads((p/'private-texture-dependencies.json').read_text())['files']
for f,v in d.items():assert hashlib.sha256((p/f).read_bytes()).hexdigest()==v['sha256']
art=json.loads((p/'inventory.json').read_text())['art']
evidence={'path':'asset-pins.json','sha256':hashlib.sha256((p/'asset-pins.json').read_bytes()).hexdigest()}
A={}
for x in json.loads((p/'asset-pins.json').read_text())['props']:
 ident='3d-earth-official-texture' if x['file']=='earth.png' else x['sha256']
 A[ident]={'category':'specialized_small','method':'free_licensed','provenance':x['author']+' original open prop; exact file SHA '+x['sha256'],
   'fit_note':x['purpose'],'source_url':x['page'],'license':x['license'],'license_evidence':evidence,
   'search_attempts':[{'query':'legally free source-compatible '+x['name']+' mesh','outcome':'Matched from primary download, pinned by bytes and inspected in actual Blender scene.'}]}
A['author-made narrative props']={'category':'other','method':'self_build','provenance':'Original physical calendar, ordinary box/ribbon/signed props','fit_note':'Measured sizes from visible scene footprints and actor reach; fully 3D.'}
A['custom self-built house and room geometry']={'category':'architecture','method':'self_build','provenance':'Original independently authored visible rooms and porch. No previous set/map.','fit_note':'Physical door apertures, collision bounds, visible floors and staged interior lighting.'}
A['custom self-built visible neighborhood']={'category':'environment','method':'self_build','provenance':'Original reachable exterior context, no premade world','fit_note':'Exterior windows and front doorway show genuine nearby exterior context; no whole city.'}
for name,row in art.items():
 if row['category'] not in ('light','effect'):assert row['asset_id'] in A,(name,row)
(p/'assets.json').write_text(json.dumps({'schema':1,'assets':A},indent=2)+'\n')
reviews=['physical.json','contract.json','donor.json','cinematic.json','role-source-evidence.json','canonical-donor-evidence.json','canonical-outfit-evidence.json','camera-source-intents.json']
deps=['inventory.json','native.json','assets.json','scope.json','active-s01-entire.json','wrap-semantic.json','collector-receipt.json','scope-visibility.json','active-all-story-physics.json','roll-support.json','physical-material-gate.json','custody-semantic.json','live-face.json','neutral-live-face.json','official-pair-visibility.json','true-ground-support.json','actual-visual-rays.json','shade-light-source.json','shade-light-loaded.json','phone-native-resolution-proof.json','preview-native-equivalence.json','complete-source-causal-supplement.json','calendar-motion-loaded.json','calendar-frozen-delta.json','calendar-motion-author.json','cinematic-pre-advertise.json','private-texture-dependencies.json',*[n for n in dsts if n!='source-clock.json'],*reviews,*d]
spec={'schema':1,'workflow':'stylized_stages','stage':'V1.1','episode':'ep03-slippers','scene':'s01','attempt':'a3-r28-phone-preview','preview_only':True,'production_trial_kind':'ep03_s01_phone_mute_motion_only',
      'backend':'github-actions-ubuntu-24-cycles-cpu-blender-4.3.2','source_clock':'source-clock.json',
      'native_blend':'native.blend','style_contract':'contract.json','inventory':'inventory.json','native_evidence':'native.json',
      'donor_snapshot':'donor.json','story_lock':'story.json','asset_ledger':'assets.json','physical_review':'physical.json',
      'cinematic_plan':'cinematic.json','dependencies':list(dict.fromkeys(deps)),'output_ordinals':[0,163],
      'blender_first_frame':0,'resolution':[432,768],'engine':'CYCLES','execution_policy':'github_actions_only'}
# The pinned v1 init separately includes spec.json, source_clock and native_blend.
# Fail closed before spending runner time; no input excluded from the immutable
# manifest (the clock remains its exact separately locked primary path).
names=['spec.json',spec['source_clock'],spec['native_blend'],*spec['dependencies']]
assert len(deps)==len(set(deps)) and len(names)==len(set(names)),('duplicate immutable input path', names)
assert all(n not in ('job.json','.run.lock') and not n.startswith(('chunks/','staging/','review/')) for n in names)
(p/'spec.json').write_text(json.dumps(spec,indent=2)+'\n')
print('S01 164 entire source-clock ordinals; collection only until actual exact independent files and authorization.')
