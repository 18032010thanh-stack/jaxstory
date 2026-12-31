"""Compare full official stock and isolated proposed style results on one real native."""
import hashlib,json,os,sys
from pathlib import Path
job,official,proposed,out=map(Path,sys.argv[1:])
source=json.loads((job/'spec.json').read_text())
a=json.loads(official.read_bytes());b=json.loads(proposed.read_bytes())
expected=set(map(str,range(150)))
def H(v):return hashlib.sha256(v).hexdigest()
def canonical(d):return (json.dumps(d,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n').encode()
native=H((job/source['native_blend']).read_bytes())
for d in (a,b):
    assert d['native_sha256']==native
    assert d['method']=='actual-loaded-blender-style-v1' and d['frame_range']==[0,149]
    assert set(d['frames'])==set(d['diagnostics'])==set(d['cinematic'])==expected
x=canonical(a);y=canonical(b)
if x!=y:
    raise SystemExit('Stock vs isolated proposed complete S01 parity failed; do not init/render')
report={'mode':'same-run full stock equivalence, then the actual stock output remains authoritative',
        'runtime_policy':'approved free GitHub standard runner required; separate Root/A5 render approval still mandatory',
        'native_sha256':native,'stock_file_sha256':H(official.read_bytes()),'proposed_file_sha256':H(proposed.read_bytes()),
        'complete_canonical_output_sha256':H(x),'whole_scene_count':150,'identical':True,
        'production_input':'stock official v1 native.json only; no proposed tool copied into production-v1-system',
        'provider_env':{k:os.getenv(k) for k in ('GITHUB_REPOSITORY','GITHUB_RUN_ID','GITHUB_RUN_ATTEMPT','GITHUB_SHA','GITHUB_JOB')}}
out.write_text(json.dumps(report,indent=2)+'\n')
print('Verified full exact-150 stock parity for same native; no style/render approval asserted.')
