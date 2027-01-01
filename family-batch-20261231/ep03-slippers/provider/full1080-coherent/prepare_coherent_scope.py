"""Distinct stock same-recipe scene job at original hard cut; no render."""
import hashlib,json,shutil,sys
from pathlib import Path
whole,scope,common,neutral=map(Path,sys.argv[1:5]);name=sys.argv[5]
routes={'setup':('s01-setup',0,61),'porch':('s01-porch',62,101),'rule':('s01-rule',102,163)}
scene,lo,hi=routes[name]
def rd(p):return json.loads(p.read_text())
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
shared=rd(common/'shared-contract-provenance.json')
assert shared['scopes'][name]=={'scene':scene,'range':[lo,hi]}
for f,h in shared['shared_files'].items():assert H(common/f)==h
assert H(common/'contract.json')=='3c08cc8883cf1278e7b29506e1d0204d6553be00f2efe9afe5656bf729aba6a9'
assert H(common/'donor.json')=='dbd0f2726666d53fc5f1d13363adcec4cdd05180feeb3b6b79709a80bf88a999'
assert not scope.exists();scope.mkdir(mode=0o700)
s=rd(whole/'spec.json');assert s['scene']=='s01' and s['output_ordinals']==[0,163]and s['resolution']==[1080,1920]
pending={'physical.json','contract.json','donor.json','cinematic.json','role-source-evidence.json','canonical-donor-evidence.json','canonical-outfit-evidence.json','camera-source-intents.json'}
def cp(src,dst):
 assert src.is_file() and not src.is_symlink() and not dst.exists()
 dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst);assert H(src)==H(dst)
for f in [s['source_clock'],s['native_blend'],*s['dependencies']]:
 if f in pending or f in {'native.json','s01-source-cinematic-strict.json','cinematic-pre-advertise.json'}:continue
 cp(whole/f,scope/f)
cp(whole/'native.json',scope/'full-native.json')
cp(whole/'spec.json',scope/'full-source-preflight-spec.json')
cp(whole/'s01-source-cinematic-strict.json',scope/'full-source-cinematic-strict.json')
cp(whole/'cinematic-pre-advertise.json',scope/'full-cinematic-pre-advertise.json')
cp(neutral,scope/'fresh-neutral-donor.json')
cp(common/'shared-contract-provenance.json',scope/'shared-contract-provenance.json')
full=rd(scope/'full-native.json'); fresh=rd(scope/'fresh-neutral-donor.json');historical=rd(common/'donor.json')
assert full['actor_identities']==fresh['actor_identities']==historical['actor_identities']==rd(whole/'accepted-r29-style-basis.json')['actual_prior_canonical54']
assert sum(map(len,full['actor_identities'].values()))==54 and H(scope/'native.blend')==full['native_sha256']
assert H(scope/'source-clock.json')==shared['source_clock_sha256'] and H(scope/'story.json')==shared['story_sha256']
s['scene']=scene;s['output_ordinals']=[lo,hi];s['blender_first_frame']=lo;s['attempt']='a3-r29-full1080-'+name
s['production_trial_kind']='ep03_s01_r29_full1080_coherent_candidate';s['scope_key']=name;s['full_candidate_only']=True
if (whole/'actual-current-global-source-anchors.json').is_file():
 cp(whole/'actual-current-global-source-anchors.json',scope/'actual-current-global-source-anchors.json')
 s['dependencies'].append('actual-current-global-source-anchors.json')
s['dependencies']+=['full-native.json','full-source-preflight-spec.json','full-source-cinematic-strict.json','full-cinematic-pre-advertise.json','fresh-neutral-donor.json','shared-contract-provenance.json','actual-scoped-native-equivalence.json']
assert len(s['dependencies'])==len(set(s['dependencies']))
(scope/'spec.json').write_text(json.dumps(s,indent=2)+'\n')
plan=rd(scope/'full-source-cinematic-strict.json')
segments=[x for x in plan['segments']if lo<=x['range'][0]<=x['range'][1]<=hi]
assert segments[0]['range'][0]==lo and segments[-1]['range'][1]==hi
assert [x['minimum_distinct_art_hits']for x in segments]=={'setup':[2,1,1],'porch':[2],'rule':[1,1]}[name]
# Stock per-scene plan requires first transition "start"; original hard cut and source
# rationale remain exactly in common full-source evidence and explicit boundary note.
first=segments[0]
old_transition=first['transition']
if lo:
 assert old_transition=='cut'; first['transition']='start'
 first['reason_detail']+=' | This independent renderer scene begins exactly at genuine original source hard cut. Whole 164/cut continuity QA remains required.'
else:assert old_transition=='start'
plan['scene']=scene;plan['segments']=segments
(scope/'s01-source-cinematic-strict.json').write_text(json.dumps(plan,indent=2)+'\n')
print('Prepared separate actual stock scene',scene,[lo,hi], 'same current native bytes, actual fresh neutral54 equals one immutable historical donor; no render',flush=True)
