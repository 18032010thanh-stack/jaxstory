"""Read-only actual final-size progress from true written frame receipts, not estimated render status."""
from pathlib import Path
import json,os
D=Path(__file__).resolve().parent;J=json.loads((D/'native1080_jobs.json').read_text());current={};frames=set();guide=0;bytes0=0
for j in J:
 p=D/'worker_receipts'/f"{j['id']}.jsonl";rows=[];errors=[]
 if p.exists():
  for l in p.read_text().splitlines():
   try:rows.append(json.loads(l))
   except json.JSONDecodeError:errors.append('last ongoing unflushed line not counted')
 raw=[r for r in rows if r['file'].startswith('native/')];frames.update(r['source_native_ordinal'] for r in raw);guide+=len(rows)-len(raw);bytes0+=sum(r['bytes'] for r in rows)
 current[j['id']]={'actual_verified_raw':len(raw),'expected_native_frames':len(j['even_source_ordinal_frames']),'actual_guides':len(rows)-len(raw),'last_source_f':raw[-1]['source_native_ordinal'] if raw else None,'actual_raw_stage_complete':len(raw)==len(j['even_source_ordinal_frames']),'read_errors':errors}
s=os.statvfs(D)
print(json.dumps({'actual_distinct_rendered_native_frames':len(frames),'expected_native_frames':1180,'actual_guide_frames':guide,'actual_raw_or_guide_bytes':bytes0,'actual_complete_composite_scene_count':len(list((D/'composite_receipts').glob('S*_composite.json'))),'actual_shared_free_bytes':s.f_bavail*s.f_frsize,'actual_stage_receipts':current},indent=2))
