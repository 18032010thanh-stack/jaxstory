"""Run actual unmodified pinned cinematic guard before advertising an approval request.
The authored strict source plan/minima are not built from the resulting art hit count.
No approved evidence files written, no review signature, no permission to render.
"""
from pathlib import Path
import argparse,hashlib,json,sys
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('job',type=Path);p.add_argument('system',type=Path);p.add_argument('plan',type=Path);p.add_argument('out',type=Path)
a=p.parse_args();j=a.job.resolve();root=a.plan.resolve().parent
sys.path.insert(0,str(a.system.resolve()));import cinematic_guard as guarded
assert Path(guarded.__file__).resolve()==a.system.resolve()/'cinematic_guard.py'
def read(n):return json.loads(Path(n).read_text())
def digest(n):return hashlib.sha256(Path(n).read_bytes()).hexdigest()
plan=read(a.plan);native=read(j/'native.json');spec=read(j/'spec.json');clock=read(j/'source-clock.json');actual=read(j/'actual-visual-rays.json')
assert native['native_sha256']==digest(j/'native.blend')==actual['native_sha256'];assert not actual['issues']
assert digest(a.plan)==digest(j/'s01-source-cinematic-strict.json')
assert [z['minimum_distinct_art_hits']for z in plan['segments']]==[2,1,1,2,1,1], 'Source original strict depth minima changed'
assert all(q['source_evidence']['path'] in spec['dependencies'] for q in plan['segments'])
# Preserve all exact source rules. Official prior check failed at f8 even though dense optical
# source depth independently showed 17 exterior hits. This exact guard must now actually pass.
result={'status':'HOLD pending official guard','actual_native_sha256':native['native_sha256'],'actual_snapshot_sha256':digest(j/'native.json'),'strict_source_plan_sha256':digest(a.plan),'source_camera_evidence_sha256':digest(root/'camera-source-intents.json'),'official_guard_sha256':digest(Path(guarded.__file__)),'unchanged_source_minima':[q['minimum_distinct_art_hits']for q in plan['segments']],'actual_hook_coarse_rays':[{'ordinal':i,'rays':native['cinematic'][str(i)]['rays']}for i in range(17)]}
try:
 result['official_report']=guarded.assess(root,{'scene':'s01','output_ordinals':[0,163]},clock,plan,native,spec['dependencies'])
 assert all(all(q['object'] is not None for q in z['rays']) for z in result['actual_hook_coarse_rays']), 'Actual source hook visible room still has missing coarse rays'
 result['status']='PASS actual unmodified official source-relative camera guard; independent stage review still required'
except Exception as e:
 result['actual_error']=repr(e);a.out.write_text(json.dumps(result,indent=2)+'\n');raise
assert result['official_report']['segments'][0]['actual_distinct_art_hits']>=2
a.out.write_text(json.dumps(result,indent=2)+'\n');print('Actual strict official cinematic pre-advertisement verified',len(result['official_report']['segments']),'source shot ranges; no independent approval',flush=True)
