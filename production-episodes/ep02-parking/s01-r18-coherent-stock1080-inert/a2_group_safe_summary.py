"""Only generated public-safe official numeric evidence; native, raw source and key never leave this step."""
import json,sys,os,gzip,hashlib,shutil,collections
from pathlib import Path
import a2_group_provider_gate as gate
p,out=map(lambda q:Path(q).resolve(),sys.argv[1:]);assert not out.exists();out.mkdir()
H=lambda a:hashlib.file_digest(a.open('rb'),'sha256').hexdigest()
def r(n):return json.loads((p/n).read_text())
s=r('spec.json');N=r('native.json');F=r('full-native.json');Q=r('actual-scoped-native-equivalence.json');E=r('full-source-exact-equivalence.json')
assert N['native_sha256']==F['native_sha256']==H(p/s['native_blend']) and Q['actual_native_sha256']==N['native_sha256']
assert Q['actual_scope_snapshot_sha256']==H(p/'native.json') and E['all_147_prior_source_row_fingerprints_equal']
A=gate.provider(gate.env());B=gate.gate_expected(gate.env(),p,A,N)
allow=('actual-scoped-native-equivalence.json','full-source-exact-equivalence.json','full-source-preflight-spec.json','full-cinematic-pre-advertise.json',
'cinematic-draft.json','shared-contract-provenance.json','accepted-r18-native-source-basis.json','fresh-neutral-donor.json',
'r18-full1080-native-basis.json','r18-targeted-driver-face-native.json','r18-full1080-current-front-face.json','r18-actual-stock1080-opto-numerics.json',
's01-targeted-physical.json','s01-face-preflight.json','r15-actual-world-ground.json','r14-occupancy-full-sweep.json','collector-runtime.json')
hashes={}
for n in allow:
 f=p/n;shutil.copyfile(f,out/n);hashes[n]=H(f)
for old,new in [('native.json','native-numeric.json.gz'),('full-native.json','full-native-numeric.json.gz')]:
 with gzip.open(out/new,'wb',compresslevel=5)as z:z.write((p/old).read_bytes())
pairs=collections.defaultdict(list)
for f,row in N['diagnostics'].items():
 for a,b,k in row['intersection_candidates']:pairs[(a,b)].append([int(f),k])
D={'schema':1,'scope':s['scene'],'output_ordinals':s['output_ordinals'],'approval_binding':B,'actual_run_job':A['job'],'native_sha256':N['native_sha256'],'snapshot_sha256':H(p/'native.json'),
'actual_full_snapshot_sha256':H(p/'full-native.json'),'common_contract_sha256':B['common_contract_sha256'],'actual_fresh_neutral_sha256':B['fresh_current_independent_neutral_sha256'],
'evaluated_scope_frames':len(N['frames']),'evaluated_whole_frames':len(F['frames']),'actual_protected_actor_ids':N['actor_identities'],'scope_pair_groups':[{'actor':a,'art':b,'events':len(v),'first':v[0],'last':v[-1]}for (a,b),v in sorted(pairs.items())],
'camera_solid_or_near_flags':[int(k)for k,x in N['cinematic'].items()if x['camera_inside_closed_solid']or x['near_clip_geometry']], 'actual_supplement_sha256':hashes,'actual_fresh_gate_pending':True,'no_pixels_no_stage_approval':True}
(out/'provider-native-proof.json').write_text(json.dumps(D,indent=2)+'\n');print('Actual public-safe numeric evidence only for distinct',s['scene'])
