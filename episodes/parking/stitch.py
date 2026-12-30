from pathlib import Path
from PIL import Image,ImageChops,ImageStat
import subprocess as sp,json,os,math
from hashlib import sha256
s=Path('results');out=Path('movies');out.mkdir()
def calc(a,c):
 with Image.open(a) as x, Image.open(c) as y:
  assert x.size==y.size;diff=ImageChops.difference(x.convert('RGB'),y.convert('RGB'));return max(ImageStat.Stat(diff).rms)
for v in ['V1','V2']:
 parts=sorted([d for d in s.iterdir() if d.is_dir() and json.loads((d/'task.json').read_text())['v']==v],key=lambda d:json.loads((d/'task.json').read_text())['lo'])
 assert parts
 mode=json.loads((parts[0]/'task.json').read_text())['mode'];a,end=(1,2771) if mode in ('full','review') else (1741,2218)
 seams=[];lineages=set()
 for i,d in enumerate(parts):
  j=json.loads((d/'task.json').read_text());e=json.loads((d/'receipts.json').read_text());lineages.add((e['commit'],e['spp'],tuple(e['size']),e['renderer']))
  assert j['lo']==a and e['commit']==os.environ['GITHUB_SHA'];a=j['hi']+1
  with (out/(v+'-frame-receipts.jsonl')).open('a') as f:
   for row in e['ordinals_1_based']:
    if j['lo']<=row[0]<=j['hi']:f.write(json.dumps(row)+'\n')
  if i:
   globalw=calc(parts[0]/'identity.png',d/'identity.png');localw=calc(parts[i-1]/'last.png',d/'before.png');seams.append((i,globalw,localw));assert max(globalw,localw)<=1.0,(i,globalw,localw)
 assert a==end+1 and len(lineages)==1
 ls=out/(v+'.list');ls.write_text(''.join("file '"+str((d/'chunk.mkv').resolve())+"'\n" for d in parts))
 path=out/f'PARKING_{v}_{mode.upper()}_SILENT.mp4';sp.run(['ffmpeg','-v','error','-f','concat','-safe','0','-i',str(ls),'-vf','settb=1/60000,setpts=N*1000','-r','60','-force_key_frames','0,5.166667,8.666667,13.516667,21.316667,26.466667,31.283333,37.9,42.983333','-c:v','libx264','-crf','17','-preset','fast','-pix_fmt','yuv420p','-an','-movflags','+faststart','-video_track_timescale','60000',str(path)],check=True)
 pr=json.loads(sp.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-of','json',str(path)]))['streams'][0]
 assert int(pr['nb_read_frames'])==end-(1 if mode in ('full','review') else 1741)+1 and pr['avg_frame_rate']=='60/1'
 (out/(v+'-QA.json')).write_text(json.dumps({'mode':mode,'decoded':pr['nb_read_frames'],'dimensions':[pr['width'],pr['height']],'run_id':os.environ['GITHUB_RUN_ID'],'source_commit':os.environ['GITHUB_SHA'],'native_frame_range':[(1 if mode in ('full','review') else 1741),end],'seams':seams,'checksum':sha256(path.read_bytes()).hexdigest()},indent=2));ls.unlink()
