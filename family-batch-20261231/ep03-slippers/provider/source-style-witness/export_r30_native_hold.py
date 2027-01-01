"""Failure-path public-safe numeric diagnostics only. No scene images, raw blend, donor textures, source media or authorization."""
import os,json,hashlib,gzip,shutil,sys
from pathlib import Path
job,out=map(Path,sys.argv[1:])
assert os.getenv('GITHUB_ACTIONS')=='true' and os.getenv('GITHUB_REPOSITORY')=='18032010thanh-stack/jaxstory'
out.mkdir(exist_ok=False)
allow=('r29-control-phone-resolution-proof.json','r29-palette-author.json','r29-palette-loaded.json',
       'r30-style-author.json','r30-style-loaded.json','r30-style-loaded-phone.json','phone-native-resolution-proof.json',
       'r29-control-actual-visual-rays.json','actual-visual-rays.json','r30-optics-source-supersession.json',
       'preview-native-equivalence.json','calendar-motion-loaded.json','calendar-frozen-delta.json',
       'complete-source-causal-supplement.json','active-s01-entire.json','active-all-story-physics.json',
       'wrap-semantic.json','roll-support.json','physical-material-gate.json','custody-semantic.json','live-face.json',
       'official-pair-visibility.json','true-ground-support.json','cinematic-pre-advertise.json','collector-receipt.json')
records={}
for name in allow:
 p=job/name
 if not p.is_file()or p.is_symlink():continue
 raw=p.read_bytes()
 if not 0<len(raw)<40_000_000:continue
 try:json.loads(raw)
 except (ValueError,UnicodeError):continue
 (out/name).write_bytes(raw);records[name]={'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
p=job/'native.json'
if p.is_file()and not p.is_symlink()and 0<p.stat().st_size<80_000_000:
 raw=p.read_bytes();json.loads(raw)
 name='native-numeric.json.gz';gz=gzip.compress(raw,mtime=0);(out/name).write_bytes(gz)
 records[name]={'bytes':len(gz),'sha256':hashlib.sha256(gz).hexdigest(),'uncompressed_actual_sha256':hashlib.sha256(raw).hexdigest()}
(out/'native-hold-failure-manifest.json').write_text(json.dumps({'status':'HOLD_NATIVE_FOR_FIX; no review or render authorization','run_id':int(os.environ['GITHUB_RUN_ID']),'run_attempt':int(os.environ['GITHUB_RUN_ATTEMPT']),'workflow_head':os.environ['GITHUB_SHA'],'actual_existing_safe_numeric_files':records},indent=2)+'\n')
print('Actual numeric-only HOLD evidence',len(records),'existing allowlisted diagnostic files; no pixels or approval.')
