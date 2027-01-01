"""From actual whole current 1080 source to a distinct stock scope in the same job root.
No copying a native with absolute weak library paths to another directory. No pixels."""
from pathlib import Path
import hashlib,json,sys,shutil,os
p,common,neutral,system=map(lambda s:Path(s).resolve(),sys.argv[1:5]);key=sys.argv[5]
ROUTES={'setup':('s01-setup',0,50),'lot':('s01-lot',51,107),'driver':('s01-driver',108,146)}
scene,lo,hi=ROUTES[key]
def read(x):return json.loads(Path(x).read_text())
def sha(x):return hashlib.file_digest(Path(x).open('rb'),'sha256').hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def copy(a,b):
 assert a.is_file() and not a.is_symlink() and not b.exists()
 shutil.copyfile(a,b);assert sha(a)==sha(b)
def put(n,o):
 f=p/n;assert not f.exists();f.write_text(json.dumps(o,indent=2,ensure_ascii=False)+'\n')
s=read(p/'spec.json');N=read(p/'native.json');hist=read(common/'accepted-r18-native-source-basis.json');commonmeta=read(common/'shared-contract-provenance.json')
assert s['scene']=='s01' and s['resolution']==[1080,1920] and s['output_ordinals']==[0,146] and s['blender_first_frame']==1
assert commonmeta['scopes'][key]=={'scene':scene,'range':[lo,hi]}
for k,h in commonmeta['shared_files'].items():assert sha(common/k)==h
assert sha(common/'contract.json')=='875d300f478530e5ebcfbc4f86302ca73576d4bfaf8b585629a08bc7c45d73f8'
assert sha(common/'donor.json')=='162c386029e898122746f0aa79d00b959c22725acf23fa28972818d9b5408f8e'
assert s['resolution']==N['resolution']==hist['require_actual_1080_resolution_after'] and N['frame_range']==[0,146]and N['blender_first_frame']==1
assert N['native_sha256']==sha(p/s['native_blend']) and N['fps']=='30/1'
bad=[k for k,h in hist['historical_native_row_fingerprints'].items()if digest(N[k])!=h]
assert not bad,('actual whole1080 source semantic difference vs previously accepted real R18 native evidence',bad)
fresh=read(neutral/'donor.json');previous=read(common/'donor.json');assert fresh['actor_identities']==previous['actor_identities']==N['actor_identities']==hist['historical_all24_actor_identities']
assert sum(map(len,N['actor_identities'].values()))==24 and fresh['native_sha256']==sha(neutral/'Authorized_Cast_Only.blend')
assert N['native_sha256']!=fresh['native_sha256'] and sha(p/'source-clock.json')==commonmeta['source_clock_sha256'] and sha(p/'story.json')==commonmeta['story_sha256']
P=read(p/'r18-full1080-native-basis.json');E=read(p/'r18-full1080-current-front-face.json');O=read(p/'r18-actual-stock1080-opto-numerics.json')
assert P['new_actual_stock1080_native_sha256']==E['actual_current_R18_native_sha256']==O['actual_native_sha256']==N['native_sha256']
assert O['all147_loaded'] and not O['issues'] and E['actual_fresh_1080_scene_readback'] and len(E['all16_actual_native_E_source_front_face_and_steering_evidence'])==16 and P['pixels_never_carried_from_phone']
sys.path.insert(0,str(system));import cinematic_guard as cinema
assert Path(cinema.__file__).resolve()==system/'cinematic_guard.py'
F=read(common/'full-source-cinematic-strict.json')
report=cinema.assess(common,s,read(p/'source-clock.json'),F,N,s['dependencies'])
assert [q['range']for q in report['segments']]==[[0,24],[25,50],[51,69],[70,107],[108,123],[124,146]]
copy(p/'native.json',p/'full-native.json');copy(p/'spec.json',p/'full-source-preflight-spec.json')
copy(neutral/'donor.json',p/'fresh-neutral-donor.json');copy(common/'shared-contract-provenance.json',p/'shared-contract-provenance.json');copy(common/'full-source-cinematic-strict.json',p/'full-source-cinematic-strict.json')
put('full-cinematic-pre-advertise.json',{'official_report':report,'actual_whole_native_sha256':N['native_sha256'],'actual_full_snapshot_sha256':sha(p/'full-native.json'),'no_stage':True})
put('full-source-exact-equivalence.json',{'status':'actual current whole stock1080 native source pose/role/camera/art/cinematic/physical all compared exact previous R18 actual source semantics, new native raster; no prior pixels or stage','actual_native_sha256':N['native_sha256'],
 'actual_whole_snapshot_sha256':sha(p/'full-native.json'),'actual_historical_accepted_r18_native_digest':hist['historical_actual_R18_native_digest'],'actual_historical_accepted_r18_snapshot_digest':hist['historical_actual_R18_snapshot_digest'],
 'all_147_prior_source_row_fingerprints_equal':True,'fresh_current_neutral_donor_hash':sha(p/'fresh-neutral-donor.json'),'frozen_historical_canonical_donor_hash':sha(common/'donor.json'),'all24_fresh_unchanged_actual':True,
 'common_frozen_contract_sha256':sha(common/'contract.json'),'promotion_native_proof_sha256':sha(p/'r18-full1080-native-basis.json'),'actual_current_1080_front_face_proof_sha256':sha(p/'r18-full1080-current-front-face.json'),
 'scope_candidate_only':True,'not_scaled_432_pixels':True})
# In same actual job directory: absolute staged packed paths/weak donor paths stay valid.
# Next collector produces a separate scope snapshot bound to same freshly rehydrated native.
assert (p/'native.json').is_file() and not (p/'job.json').exists()
(p/'native.json').unlink()
s['scene']=scene;s['output_ordinals']=[lo,hi];s['blender_first_frame']=lo+1;s['scope_key']=key;s['attempt']='a2-r18-1080-'+key
s['dependencies']+=['full-native.json','full-source-preflight-spec.json','fresh-neutral-donor.json','shared-contract-provenance.json','full-source-cinematic-strict.json','full-cinematic-pre-advertise.json','actual-scoped-native-equivalence.json','cinematic-draft.json']
assert len(s['dependencies'])==len(set(s['dependencies']))
segments=[x for x in F['segments']if lo<=x['range'][0]<=x['range'][1]<=hi];assert segments[0]['range'][0]==lo and segments[-1]['range'][1]==hi and len(segments)==2
if lo:
 assert segments[0]['transition']=='cut';segments[0]['transition']='start';segments[0]['reason_detail']+=' This independent stock renderer scope begins at actual original hard cut; adjacent scene joined playback remains required.'
else:assert segments[0]['transition']=='start'
F['scene']=scene;F['segments']=segments
put('cinematic-draft.json',F)
(p/'spec.json').write_text(json.dumps(s,indent=2)+'\n')
print('Actual distinct stock scope prepared after complete same-run full147 semantic equivalence and independent canonical donor; no pixel.')
