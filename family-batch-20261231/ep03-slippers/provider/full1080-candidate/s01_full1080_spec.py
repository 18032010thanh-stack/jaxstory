"""Full original native1080 scene candidate scope; not final stage/review."""
from pathlib import Path
import json,runpy,shutil,sys
p=Path(sys.argv[1]);here=Path(__file__).resolve().parent
runpy.run_path(str(here.parent/'phone-preview/s01_phone_spec.py'),run_name='__main__')
q=p/'spec.json';s=json.loads(q.read_text());s['attempt']='a3-r29-full1080-candidate'
s['resolution']=[1080,1920];s['preview_only']=False;s['production_trial_kind']='ep03_s01_r29_full1080_mute_candidate';s['full_candidate_only']=True
shutil.copyfile(here/'accepted-r29-style-basis.json',p/'accepted-r29-style-basis.json')
s['dependencies']+=['r29-palette-author.json','r29-palette-loaded.json','r29-palette-phone-loaded.json','accepted-r29-style-basis.json','r29-full1080-same-run-style-source-equivalence.json']
names=['spec.json',s['source_clock'],s['native_blend'],*s['dependencies']]
assert len(names)==len(set(names))
q.write_text(json.dumps(s,indent=2)+'\n')
