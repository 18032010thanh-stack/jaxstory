"""Copy only actual provider numeric metadata for fresh independent preview admission."""
from pathlib import Path
from datetime import datetime,timezone
from urllib.parse import urlparse
import gzip,hashlib,json,shutil,os,sys
P=Path(sys.argv[1]).resolve();Q=Path(sys.argv[2]).resolve()
assert not Q.exists() and not P==Q
assert os.getenv('GITHUB_ACTIONS')=='true' and os.getenv('GITHUB_JOB')=='ep01-strength-r17-style'
N=('source-look-r17-author-proof.json','fresh-donor.json','owner-palette-proof.json','preview-raster-contract.json','preview-actual-admission.json','contract.json','donor.json','causal-frame-native.json','causal-subframe-native.json','grounded-gait-probe.json',
   'live-misc-surface-proof.json','ceiling-source-cues.json','cinematic.json','source-roles-evidence.json',
   'actual-candidate-visibility.json','actual-face-and-prop-bounds.json','source-cues-native-review.json',
   'fridge-focused-native-physical.json','native-story-prop-proof.json','weak_section_closure.json')
Q.mkdir(mode=0o700)
def digest(p):
  with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
if (P/'source-look-art-delta.json').is_file():N+=('source-look-art-delta.json',)
for n in N:
 p=P/n;assert p.is_file() and not p.is_symlink() and p.stat().st_size<5_000_000
 json.loads(p.read_bytes());shutil.copyfile(p,Q/n)
raw=P/'native.json'
with raw.open('rb')as f, (Q/'native-numeric.json.gz').open('xb')as o:
 with gzip.GzipFile(fileobj=o,mtime=0) as g:shutil.copyfileobj(f,g)
r=json.loads((P/'preview-actual-admission.json').read_bytes())
(Q/'provider-actual-numeric-binding.json').write_text(json.dumps({
 'schema':1,'run_id':int(os.environ['GITHUB_RUN_ID']),'run_attempt':int(os.environ['GITHUB_RUN_ATTEMPT']),
 'workflow_commit':os.environ['GITHUB_SHA'],'repository':os.environ['GITHUB_REPOSITORY'],
 'purpose':'ep01_s01_r17_source_look_witness_only','actual_native_sha256':r['actual_native_sha256'],'no_image_or_final_approval':True,
 'official_native_raw_sha256':digest(raw),'provider_files_sha256':{p.name:digest(p) for p in Q.iterdir()}},indent=2)+'\n')
