"""Durable single fair actual Blender worker. Re-run same job receipts for recovery; no parallel stage state replacement."""
from pathlib import Path
import sys,json,subprocess,os,time
D=Path(__file__).resolve().parent.parent;W=D/'final1080_v1'
jobs=json.loads((W/'native1080_jobs.json').read_text())
args=sys.argv[1:];threads=int(args[0]) if args else 2;part=args[1] if len(args)>1 else 'workbench';logs=W/'logs';logs.mkdir(exist_ok=True)
select=[j for j in jobs if j['genuine_cycles_pass']==(part=='cycles')] if part in ('workbench','cycles') else [j for j in jobs if j['id']==part] if part!='all' else jobs
assert select
for j in select:
 jid=j['id'];free=os.statvfs(W).f_bavail*os.statvfs(W).f_frsize
 if free<2*1024**3:raise RuntimeError('Insufficient free shared disk for conservative native job')
 cmd=['python',str(D/'run_measured.py'),str(logs/f'{jid}.log'),str(logs/f'{jid}_resource.json'),'blender','-b','-t',str(threads),'--disable-autoexec','--python-exit-code','1','-P',str(W/'native_worker.py'),'--',str(D),str(W/f'{jid}.json')]
 print('Starting exact actual 1080 job',jid,'threads',threads,flush=True)
 subprocess.run(cmd,check=True,cwd=D)
 # Per-job source ranges complete, including actual same-camera guides on physical exterior only.
 rows=[json.loads(x) for x in (W/'worker_receipts'/f'{jid}.jsonl').read_text().splitlines()]
 variants={'native'}
 if 'yard_scene' in jid:variants.add('guides')
 elif 'school_reaction' in jid or 's10_school' in jid:variants.add('school_guides')
 actual={(q['source_native_ordinal'],q['file'].split('/')[0]) for q in rows}
 expected={(f,k) for f in j['even_source_ordinal_frames'] for k in variants}
 assert actual==expected,(jid,len(actual),len(expected),sorted(expected-actual)[:5])
 print('Exact complete current native stage',jid,len(j['even_source_ordinal_frames']),'actual receipts',len(rows),flush=True)
