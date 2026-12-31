"""Copy only validated numeric/provider preflight, never the scratch content."""
import collections,gzip,hashlib,json,os,sys
import motion_provider_gate as provider_gate
from pathlib import Path
p,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True)
assert os.getenv('GITHUB_ACTIONS')=='true' and os.getenv('GITHUB_REPOSITORY')=='18032010thanh-stack/jaxstory'
n=(p/'native.json').read_bytes();d=json.loads(n)
assert d['method']=='actual-loaded-blender-style-v1' and d['frame_range']==[0,149]
assert d['native_sha256']==hashlib.sha256((p/'Strength_V11_WORKING.blend').read_bytes()).hexdigest()
prov=provider_gate.provider(provider_gate.env());evidence=provider_gate.gate_expected(provider_gate.env(),p,prov,d)
hits=collections.defaultdict(list)
for f,row in d['diagnostics'].items():
 for a,b,q in row['intersection_candidates']:hits[(a,b)].append([int(f),q])
summary={'stage':'V1.1','episode':'ep01-strength','scene':'s01-home','evidence_scope':d['frame_range'],
 'provider_env':{k:os.environ[k] for k in ('GITHUB_RUN_ID','GITHUB_RUN_ATTEMPT','GITHUB_SHA','GITHUB_JOB','RUNNER_NAME')},
 'job_id':prov['job']['id'],'approval_binding':evidence,
 'native_sha256':d['native_sha256'],'native_evidence_sha256':hashlib.sha256(n).hexdigest(),
 'protected_actor_identities':d['actor_identities'],'evaluated_frames':len(d['frames']),
 'camera_solid_or_near_flags':[int(i) for i,x in d['cinematic'].items() if x['camera_inside_closed_solid'] or x['near_clip_geometry']],
 'intersection_candidates':[{'actor':a,'art':b,'ordinals_count':len(r),'first':r[0],'last':r[-1]} for (a,b),r in sorted(hits.items())],
 'approval_status':'PENDING_A5_AND_ROOT','render_state':'NOT_STARTED_WHOLE_MUTED_MOTION_TRIAL'}
assert len(d['frames'])==len(d['diagnostics'])==150
with gzip.open(out/'native-numeric.json.gz','wb') as z:z.write(n)
for filename in ('donor.json','cinematic.json','contract.json','source-roles-evidence.json','actual-candidate-visibility.json','actual-face-and-prop-bounds.json','source-cues-native-review.json','fridge-focused-native-physical.json','live-misc-surface-proof.json','native-story-prop-proof.json','weak_section_closure.json','ceiling-source-cues.json','motion-equivalence-proof.json','r13-whole-motion-witness-lock.json'):
 q=p/filename
 assert q.is_file() and not q.is_symlink()
 (out/filename).write_bytes(q.read_bytes())
(out/'provider-native-proof.json').write_text(json.dumps(summary,indent=2)+'\n')

