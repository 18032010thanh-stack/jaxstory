"""Replay the original Dad actual-only caption timings and 60fps encode."""
import argparse,json,shutil,subprocess,tempfile,hashlib
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('scene',choices=['S07'])
p.add_argument('--raw-frames',type=Path,required=True)
p.add_argument('--mp4',type=Path,required=True)
p.add_argument('--font',required=True,type=Path,help='Local Poppins Bold TTF (OFL; source package notice included)')
a=p.parse_args()
j=json.loads((Path(__file__).resolve().parent.parent/'native_scene_manifest.json').read_text())
assert hashlib.sha256(a.font.resolve().read_bytes()).hexdigest()==j['caption_font']['sha256'],'Exact approved Poppins Bold font required'
rows=j['scene_captions'][a.scene]
first,last=j['global_range']
raw=a.raw_frames.resolve();mp4=a.mp4.resolve()
for f in range(first,last+1):
    if not (raw/f'f{f:04d}.png').is_file():p.error(f'Missing native frame {f}')
mp4.parent.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory(prefix='storytime-captions-') as d:
    t=Path(d);shutil.copyfile(a.font.resolve(),t/'Poppins_Bold.ttf')
    for i,(_,_,word) in enumerate(rows):
        (t/f'{i}.txt').write_text(word)
    vf=','.join(f"drawtext=fontfile=Poppins_Bold.ttf:textfile={i}.txt:fontsize=38:fontcolor=white:bordercolor=black:borderw=3:x=(w-tw)/2:y=122:enable='between(n,{lo-first},{hi-first})'" for i,(lo,hi,_) in enumerate(rows))
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-n','-threads','2','-framerate','60',
       '-start_number',str(first),'-i',str(raw/'f%04d.png'),'-vf',vf,
       '-frames:v',str(last-first+1),'-an','-c:v','libx264','-crf','17','-preset','fast',
       '-pix_fmt','yuv420p','-video_track_timescale','60000','-r','60','-fps_mode','cfr',
       '-movflags','+faststart',str(mp4)],cwd=t,check=True)
