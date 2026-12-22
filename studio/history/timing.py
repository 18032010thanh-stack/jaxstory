"""Fetch actual run and render step times. Run in a gh-authenticated checkout."""
import json,statistics,subprocess,datetime,sys
from pathlib import Path
R=Path(__file__).parent
def api(path):
 return json.loads(subprocess.check_output(['gh','api','repos/18032010thanh-stack/jaxstory/actions/'+path]))
def diff(a,b):
 return int((datetime.datetime.fromisoformat(b.replace('Z','+00:00'))-datetime.datetime.fromisoformat(a.replace('Z','+00:00'))).total_seconds())
def collect():
 runs=api('runs?branch=render%2Fjax-10-subscribers&per_page=100')['workflow_runs']
 data=[]
 for rid in [51160011397,51164787634,51172597563]+[r['id'] for r in reversed(runs) if r['name']=='Jax Studio EP02' and r['status']=='completed']:
  r=api(f'runs/{rid}')
  job=api(f'runs/{rid}/jobs')['jobs'][0]
  steps=job['steps']
  st=next((s for s in steps if s['name'].startswith(('Render all','Review '))),None)
  mode='sample' if st and st['name'].startswith('Review') else 'full'
  episode='EP01' if 'Donut' in r['name'] else 'EP02'
  n=1168 if episode=='EP01' else 38 if mode=='sample' else 743
  d=dict(episode=episode,run_id=rid,url=r['html_url'],revision=r['head_sha'],mode=mode,status=r['conclusion'],start_utc=r['created_at'],end_utc=r['updated_at'],planned_frames=n,total_s=diff(r['created_at'],r['updated_at']))
  if st and st['conclusion']=='success':
   d['render_s']=diff(st['started_at'],st['completed_at'])
   d['other_s']=d['total_s']-d['render_s']
  d['steps_s']={s['name'].split('@')[0]:diff(s['started_at'],s['completed_at']) for s in steps if s['started_at'] and s['completed_at']}
  data.append(d)
 (R/'runs.json').write_text(json.dumps(data,indent=2)+'\n')
def estimate(frames):
 data=json.loads((R/'runs.json').read_text())
 rows=[r for r in data if r['mode']=='full' and r['status']=='success' and 'render_s' in r][-10:]
 forecasts=[r['other_s']+frames*r['render_s']/r['planned_frames'] for r in rows]
 # Prefer the typical cost across comparable jobs. Queuing and runner speeds vary.
 nominal=round(statistics.median(forecasts))
 return dict(sample_size=len(rows),frames=frames,first_check_s=nominal,observed_range_scaled_s=[round(min(forecasts)),round(max(forecasts))],retry_interval_s=max(30,round(nominal*.18)))
if __name__=='__main__':
 if '--refresh' in sys.argv:collect()
 print(json.dumps(estimate(int(sys.argv[1])),indent=2))
