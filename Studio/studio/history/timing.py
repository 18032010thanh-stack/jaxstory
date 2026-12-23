"""Fetch actual run and render step times. Run in a gh-authenticated checkout."""
import json,statistics,subprocess,datetime,sys
from pathlib import Path
R=Path(__file__).parent
def api(path):
 return json.loads(subprocess.check_output(['gh','api','repos/18032010thanh-stack/jaxstory/actions/'+path]))
def diff(a,b):
 return int((datetime.datetime.fromisoformat(b.replace('Z','+00:00'))-datetime.datetime.fromisoformat(a.replace('Z','+00:00'))).total_seconds())
def collect():
 runs=[]
 for goal in (10,100):
  runs.extend(api(f'runs?branch=render%2Fjax-{goal}-subscribers&per_page=100')['workflow_runs'])
 runs.extend(api('runs?branch=render%2Fjax-100-v2&per_page=100')['workflow_runs'])
 cache={r["run_id"]:r for r in json.loads((R/"runs.json").read_text())}
 data=list(cache.values())
 for rid in [51160011397,51164787634,51172597563]+[r['id'] for r in reversed(runs) if r['name'] in ('Jax Studio EP02','Jax Studio EP03','Jax Studio EP03-V2') and r['status']=='completed']:
  if rid in cache and cache[rid]['status']=='success':continue
  data=[row for row in data if row['run_id']!=rid]
  r=api(f'runs/{rid}')
  job=api(f'runs/{rid}/jobs')['jobs'][0]
  steps=job['steps']
  st=next((s for s in steps if s['name'].startswith(('Render all','Review '))),None)
  mode='sample' if st and st['name'].startswith('Review') else 'full'
  episode='EP01' if 'Donut' in r['name'] else r['name'].split()[-1]
  if episode=='EP03-V2':
   n=int(st['name'].split()[1 if mode=='sample' else 2]) if st else 1160
  elif episode=='EP03':
   n=48 if mode=='sample' else int(st['name'].split()[2]) if st else 1234
  else:n=1168 if episode=='EP01' else 38 if mode=='sample' else 743
  d=dict(episode=episode,run_id=rid,url=r['html_url'],revision=r['head_sha'],mode=mode,status=r['conclusion'],start_utc=r['created_at'],end_utc=r['updated_at'],planned_frames=n,total_s=diff(r['created_at'],r['updated_at']))
  if st and st['conclusion']=='success':
   d['render_s']=diff(st['started_at'],st['completed_at'])
   d['other_s']=d['total_s']-d['render_s']
  d['steps_s']={s['name'].split('@')[0]:diff(s['started_at'],s['completed_at']) for s in steps if s['started_at'] and s['completed_at']}
  data.append(d)
 data.sort(key=lambda row:row['start_utc'])
 (R/'runs.json').write_text(json.dumps(data,indent=2)+'\n')
 write_report()
def estimate(frames):
 data=json.loads((R/'runs.json').read_text())
 rows=[r for r in data if r['mode']=='full' and r['status']=='success' and 'render_s' in r][-10:]
 forecasts=[r['other_s']+frames*r['render_s']/r['planned_frames'] for r in rows]
 # Prefer the typical cost across comparable jobs. Queuing and runner speeds vary.
 nominal=round(statistics.median(forecasts))
 return dict(sample_size=len(rows),frames=frames,first_check_s=nominal,observed_range_scaled_s=[round(min(forecasts)),round(max(forecasts))],retry_interval_s=max(30,round(nominal*.18)))
def report():
 rows=json.loads((R/'runs.json').read_text())
 stats=estimate(743)
 result=['# Render history','',
   '| Episode | Type | Frames | Total (s) | Picture (s) | Result | Run |',
   '|---|---|---:|---:|---:|---|---|']
 for r in rows:
  result.append(f"| {r['episode']} | {r['mode']} | {r['planned_frames']} | {r['total_s']} | {r.get('render_s','–')} | {r['status']} | [{r['run_id']}]({r['url']}) |")
 result+=['',f"For 743 frames the first check is at {stats['first_check_s']} seconds. Retry after {stats['retry_interval_s']} seconds. Based on {stats['sample_size']} full jobs.",
  '', 'EP01 jobs were picture only. EP02 and EP03 include the mix, mux and full decode. Preview samples and failed jobs are excluded.',
  '', '[EP03 V2](ep03_v2/review.jpg) · [EP03 first edition](ep03/review.jpg) · [Approved EP02 V2](ep02_v2/review.jpg) · [Pose gallery](../library/motion) · [Incidents](incidents) · [Fix examples](quality.md) · [Timing data](runs.json) · [Channel metrics](channel.csv)',
  '', 'The first EP02 export is archived in ep02. Use ep02_v2 for approved EP02 checks. The current EP03 report is in ep03_v2.',
  '']
 return '\n'.join(result)
def write_report():
 (R/'README.md').write_text(report())
if __name__=='__main__':
 if '--refresh' in sys.argv:collect()
 print(json.dumps(estimate(int(sys.argv[1])),indent=2))
