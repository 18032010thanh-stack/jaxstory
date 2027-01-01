"""Extend exact original scene spec with explicit owner art palette witness scope only."""
from pathlib import Path
import json,runpy,sys
p=Path(sys.argv[1])
base=Path(__file__).resolve().parents[1]/'phone-preview/s01_phone_spec.py'
runpy.run_path(str(base),run_name='__main__')
q=p/'spec.json';s=json.loads(q.read_text())
s['attempt']='a3-r30-source-style-1080-witness'
s['resolution']=[1080,1920];s['preview_only']=False;s['production_trial_kind']='ep03_s01_r30_source_style_1080_witness_only';s['full_candidate_only']=True
s['source_style_witness_only']=True;s['source_style_witness_ordinals']=[0,49,90,148]
s['dependencies']+=['r29-palette-author.json','r29-palette-loaded.json','r29-control-phone-resolution-proof.json','r30-style-author.json','r30-style-loaded.json','r30-style-loaded-phone.json','r29-control-actual-visual-rays.json','r30-optics-source-supersession.json']
names=['spec.json',s['source_clock'],s['native_blend'],*s['dependencies']]
assert len(names)==len(set(names))
q.write_text(json.dumps(s,indent=2)+'\n')
