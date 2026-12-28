from pathlib import Path
from cuts_v2 import spans,CAM
from fractions import Fraction
import json,hashlib,subprocess,sys
video=Path(sys.argv[1])
report=json.loads(Path(sys.argv[2]).read_text())
assert hashlib.sha256(video.read_bytes()).hexdigest()==report['sha256']
data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_packets','-show_entries','packet=pts,dts,duration','-of','json',str(video)]))
s,=data['streams']
assert (s['codec_type'],s['codec_name'],s['width'],s['height'])==('video','h264',540,960)
assert s['avg_frame_rate']==s['r_frame_rate']=='30/1'
assert report['frames']==len(data['packets'])==sum(b-a for i in CAM for a,b in spans(i))
assert report['shots']==sum(map(len,CAM.values()))
unit=Fraction(s['time_base'])
for n,p in enumerate(data['packets']):
    assert p['pts']==p['dts'] and p['pts']*unit==Fraction(n,30) and p['duration']*unit==Fraction(1,30)
print(report['frames'],report['shots'],report['sha256'],s['duration'])
