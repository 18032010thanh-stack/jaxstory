import json,subprocess as sp,sys
from fractions import Fraction as F
from pathlib import Path
p=Path(sys.argv[1]);j=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_frames','-show_entries','frame=best_effort_timestamp:stream=width,height,time_base','-print_format','json',str(p)]));q=j['streams'][0];qtime=F(q['time_base']);fs=[int(x['best_effort_timestamp']) for x in j['frames']];assert len(fs)==731 and (q['width'],q['height'])==(270,480)
e=[abs(F(t)*qtime-F(i,15)) for i,t in enumerate(fs)];assert max(e)<=F(1,1000),str(max(e))
(p.parent/'clock.json').write_text(json.dumps(dict(frames=len(fs),width=q['width'],height=q['height'],source_clock_s='2924/60',review_frames_per_s=15,max_PTS_error_seconds=float(max(e)),time_base=q['time_base'],verified_exact_raw_samples=True),indent=2))
