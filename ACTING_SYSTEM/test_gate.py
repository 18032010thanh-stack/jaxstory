from pathlib import Path
import json,tempfile,subprocess,sys
for case in ('actor','unknown','query','reaction','hold','repeat','role'):
 p=json.loads(Path('lab/plan.json').read_text())
 s=p['shots'][0];track=s['actors']['Bố'];a=track[0]
 if case=='actor':del s['actors']['Bố']
 if case=='unknown':a['id']='NONE'
 if case=='query':a['query']='xyz999'
 if case=='reaction':a['reaction']=''
 if case=='hold':del p['shots'][-1]['actors']['Em trai'][0]['reason']
 if case=='repeat':del a['reason'];track.append(a)
 if case=='role':s['actors']['Bố'],s['actors']['Jax']=s['actors']['Jax'],s['actors']['Bố']
 with tempfile.NamedTemporaryFile('w') as f:
  json.dump(p,f);f.flush()
  result=subprocess.run([sys.executable,'ACTING_SYSTEM/validate_acting.py',f.name],capture_output=True,text=True)
  assert result.returncode and result.stderr.startswith('Acting:'),case
  print(case,result.stderr.strip())
