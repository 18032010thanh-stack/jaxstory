from v2_timeline import JOBS
from pathlib import Path
import subprocess,sys,os
D=Path(__file__).resolve().parent
for arg in sys.argv[1:]:
 i=int(arg);job=JOBS[i]
 path=D/'full_logs'/f'{i:02d}.log'
 with path.open('w') as fd:
  p=subprocess.run(['blender','-t','2','--disable-autoexec','-b','--python-exit-code','97','--python',str(D/'render_v2.py'),'--',str(i),'full'],stdout=fd,stderr=subprocess.STDOUT,env={**os.environ,'XDG_CACHE_HOME':str(D/'.cache')})
 print(i,job['id'],p.returncode,flush=True)
