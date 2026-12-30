"""Exact complete highres source/output receipt audit, no rendering or source-derived image fabrication."""
from pathlib import Path
import json,hashlib,struct
D=Path(__file__).resolve().parent.parent;W=D/'final1080_v1';J=json.loads((W/'native1080_jobs.json').read_text())
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
results=[];seen=set();allf=set();guides=0
for j in J:
 q=W/'worker_receipts'/f"{j['id']}.jsonl";m=[json.loads(l) for l in q.read_text().splitlines() if l];jhash=hashlib.sha256(json.dumps(j,sort_keys=True,separators=(',',':')).encode()).hexdigest();assert sha(D/j['script'])==j['script_sha256']
 ex={(f,'native') for f in j['even_source_ordinal_frames']}
 if 'yard_scene' in j['id']:ex|={(f,'guides') for f in j['even_source_ordinal_frames']}
 if any(s in j['id'] for s in ('school_reaction','s10_school')):ex|={(f,'school_guides') for f in j['even_source_ordinal_frames']}
 got={(r['source_native_ordinal'],r['file'].split('/')[0]) for r in m};assert got==ex,(j['id'],got^ex)
 for r in m:
  p=D/j['stage']/r['file'];k=str(p.relative_to(D));assert k not in seen;seen.add(k)
  f=r['source_native_ordinal'];assert r['job_sha256']==jhash and r['actual_blender_render'] and r['final_frame_index']==f//2 and r['dimensions']==[1080,1920] and p.stat().st_size==r['bytes'] and sha(p)==r['png_sha256']
  with p.open('rb') as fd:b=fd.read(24)
  assert b[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',b[16:24])==(1080,1920)
  if '/native/' in k:assert f not in allf;allf.add(f)
  else:guides+=1
 results.append({'id':j['id'],'exact_raw_and_guide_receipt_count':len(m),'raw_source_ordinals':j['even_source_ordinal_frames'],'receipt_file_sha256':sha(q),'approved_original_source_recipe_sha256':j['script_sha256']})
 print('Verified complete true1080 raw+guide stage',j['id'],len(m),flush=True)
assert sorted(allf)==list(range(0,2359,2)) and guides==131 and len(seen)==1311
(W/'all_true_native1080_raw_receipt_manifest.json').write_text(json.dumps({'actual_direct_native_frames':1180,'actual_native_same_geometry_guide_frames':131,'exact_source_clock':'source f/60==final f/2/30','actual_raster_dimensions':[1080,1920],'unique_file_receipts':len(seen),'all_expected_direct_raw_png_sha_and_IHDR_dims_exact':True,'same_source_generators':results},indent=2));print('Independent read-only actual raw manifest complete',len(allf),guides,flush=True)
