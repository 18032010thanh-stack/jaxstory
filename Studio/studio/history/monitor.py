"""Wait once for the empirical estimate, then check the requested GitHub run.

Example: python studio/history/monitor.py RUN_ID 743
"""
from timing import api,collect,estimate,diff
from datetime import datetime,timezone
import sys,time
def watch(run_id,frames):
 forecast=estimate(frames)
 run=api('runs/'+run_id)
 elapsed=diff(run['created_at'],datetime.now(timezone.utc).isoformat())
 delay=max(0,forecast['first_check_s']-elapsed)
 while run['status']!='completed':
  print('Next check in',delay,'seconds',flush=True)
  time.sleep(delay)
  run=api('runs/'+run_id)
  delay=forecast['retry_interval_s']
 print(run['conclusion'],run['html_url'])
 collect()
 return int(run['conclusion']!='success')
if __name__=='__main__':sys.exit(watch(sys.argv[1],int(sys.argv[2])))
