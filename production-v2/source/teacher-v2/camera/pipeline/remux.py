"""Voice-only mix changes keep the verified video bitstream, labels and SRT."""
from pathlib import Path
import json,hashlib,subprocess as sp,shutil,os
assert os.environ['GITHUB_ACTIONS']=='true'
old=Path('production-v2/delivery/teacher39-de-ch')
dest=Path('delivery')
dest.mkdir(exist_ok=True)
meta=json.loads((old/'master.json').read_text())
src=old/meta['file']
assert hashlib.sha256(src.read_bytes()).hexdigest()==meta['sha256']
def clock(p):
    return [(r['start'],r['end'],r['caption']) for r in json.loads(p.read_text())]
assert clock(old/'dialog-de-ch.json')==clock(Path('voiced/timing.json'))
final=dest/src.name
sp.run(['ffmpeg','-v','error','-nostdin','-y','-i',str(src),'-i','voiced/teacher-de-ch.wav',
        '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','224k',
        '-metadata:s:a:0','language=deu','-movie_timescale','48000','-video_track_timescale','60000',
        '-movflags','+faststart',str(final)],check=True)
def video(p):
    return sp.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:v:0','-c','copy','-f','hash','-'])
assert video(src)==video(final)
streams=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(final)]))['streams']
assert len(streams)==2 and int(streams[0]['nb_frames'])==1180
assert abs(float(streams[1]['duration'])-1180/30)<.002 and abs(float(streams[1]['start_time']))<.001
meta.update(bytes=final.stat().st_size,sha256=hashlib.sha256(final.read_bytes()).hexdigest())
(dest/'master.json').write_text(json.dumps(meta,indent=2))
shutil.copyfile(old/'TEACHER-39-DE-CH.srt',dest/'TEACHER-39-DE-CH.srt')
