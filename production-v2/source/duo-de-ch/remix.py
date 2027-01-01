"""Keep existing SLIPPER image and subtitles byte-for-byte. Replace sound only."""
from pathlib import Path
import hashlib,json,subprocess as sp,os,shutil
assert os.environ['GITHUB_ACTIONS']=='true' and __debug__
old=Path('production-v2/delivery/duo-de-ch/slipper')
dst=Path('delivery/slipper')
dst.mkdir(parents=True)
v=old/'SLIPPER-DE-CH.mp4'
out=dst/v.name
qa=json.loads((old/'QA.json').read_text())
def hd(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert hd(v)==qa['sha256']
ff=['ffmpeg','-v','error','-nostdin']
sp.run(ff+['-i',v,'-i','voice/dub.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','224k','-metadata:s:a:0','language=deu','-movie_timescale','48000','-video_track_timescale','60000','-movflags','+faststart',out],check=True)
def picture(p):
    return sp.check_output(ff+['-i',p,'-map','0:v:0','-c:v','copy','-f','hash','-'])
assert picture(v)==picture(out)
video,audio=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',out]))['streams']
assert int(video['nb_frames'])==1380 and video['avg_frame_rate']=='30/1'
assert audio['tags']['language']=='deu' and abs(float(audio['duration'])-46)<.002
sp.run(ff+['-xerror','-i',out,'-vn','-f','null','-'],check=True)
for p in [v.with_suffix('.srt'),old/'Review.jpg']:shutil.copy(p,dst/p.name)
qa.update(sha256=hd(out),picture_bitstream_preserved=True)
(dst/'QA.json').write_text(json.dumps(qa,indent=2))
