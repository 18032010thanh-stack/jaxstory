"""Whitelisted real group numeric evidence. No render or authority signature."""
from pathlib import Path
import json,hashlib,sys,gzip,shutil
from group_prepare import env,h,read,wr,must
J,Q=map(Path,sys.argv[1:3]);status=int(sys.argv[3]);e,p,g,v=env()
n=read(J/'native.json');a,b=v['range']
must(not Q.exists() and n['frame_range']==[a,b] and n['native_sha256']==h(J/'Strength_V11_WORKING.blend'),'cannot publish wrong actual native')
Q.mkdir()
names=['group-plan.json','donor.json','fresh-donor.json','contract.json','owner-palette-proof.json','preview-raster-contract.json','cinematic.json','source-roles-evidence.json','actual-candidate-visibility.json',
'actual-face-and-prop-bounds.json','source-cues-native-review.json','fridge-focused-native-physical.json','live-misc-surface-proof.json','native-story-prop-proof.json','weak_section_closure.json','ceiling-source-cues.json','causal-frame-native.json','causal-subframe-native.json','grounded-gait-probe.json']
if status==0:names.append('group-equivalence-proof.json')
for name in names:
 f=J/name;must(f.is_file() and not f.is_symlink() and f.stat().st_size<5_000_000,'invalid whitelisted group metadata')
 json.loads(f.read_bytes());shutil.copyfile(f,Q/name)
with (Q/'native-numeric.json.gz').open('xb')as f,(J/'native.json').open('rb')as src:
 with gzip.GzipFile(fileobj=f,mtime=0)as z:shutil.copyfileobj(src,z)
wr(Q/'actual-group-numeric-binding.json',{'schema':1,'repository':e['GITHUB_REPOSITORY'],'workflow_commit':e['GITHUB_SHA'],'run_id':int(e['GITHUB_RUN_ID']),'run_attempt':int(e['GITHUB_RUN_ATTEMPT']),
 'group':g,'scope':[a,b],'native_sha256':n['native_sha256'],'snapshot_sha256':h(J/'native.json'),
 'source_numeric_comparison_status':'COMPLETE_CURRENT_EXACT_NUMERIC_ONLY' if status==0 else 'HOLD_CURRENT_EXACT_SOURCE_NUMERIC_MISMATCH_NO_PIXELS',
 'files_sha256':{f.name:h(f)for f in Q.iterdir()},'no_art_motion_stage_or_final_approval':True})
