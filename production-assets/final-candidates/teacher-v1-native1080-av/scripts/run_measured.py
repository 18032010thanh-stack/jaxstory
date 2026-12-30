"""Measure actual one local process, not infer worker RSS from Blender's memory counter.
Each invocation is fresh; no prior child process to pollute ru_maxrss. Linux reports child max RSS in KiB.
"""
from pathlib import Path
import subprocess,sys,resource,time,json,datetime,os
log,metrics=map(Path,sys.argv[1:3]);cmd=sys.argv[3:];t0=time.monotonic();dt0=datetime.datetime.now(datetime.timezone.utc);req=dt0.isoformat();r0=resource.getrusage(resource.RUSAGE_CHILDREN)
with log.open('w') as f:p=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
end=datetime.datetime.now(datetime.timezone.utc);r=resource.getrusage(resource.RUSAGE_CHILDREN);metrics.write_text(json.dumps({'local_launch_request_utc':req,'finished_utc':end.isoformat(),'elapsed_seconds':time.monotonic()-t0,'actual_child_peak_RSS_KiB':r.ru_maxrss,'child_user_cpu_seconds':r.ru_utime-r0.ru_utime,'child_system_cpu_seconds':r.ru_stime-r0.ru_stime,'returncode':p.returncode,'queue_wait':'local synchronous process launch; external scheduler queue unavailable'},indent=2));sys.exit(p.returncode)
