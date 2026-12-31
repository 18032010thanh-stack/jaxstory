'''Export one complete narrative nudge/cascade/vacated-spot scene from already rendered native lossless chunks; never rerender it here.'''
import json,hashlib,subprocess as sp,os
from pathlib import Path
from PIL import Image,ImageChops,ImageStat
rev='46953ad40d5de4d9b0f57a8874b14950251ec1cd';ordinals=[('six',52866314797,1589,1877),('seven',52865591888,1878,2072),('eight',52865591888,2073,2274)];root=Path('source-parts');out=Path('out');out.mkdir();ledger=[];seams=[];last=None;id0=None;lis=[]
def diff(x,y):
 with Image.open(x) as a, Image.open(y) as b:return max(ImageStat.Stat(ImageChops.difference(a.convert('RGB'),b.convert('RGB'))).rms)
for d,num,a,b in ordinals:
 p=root/d;j=json.loads((p/'task.json').read_text());r=json.loads((p/'receipts.json').read_text());assert (j['v'],j['lo'],j['hi'],j['w'],j['spp'],j['mode'])==('V1',a,b,432,2,'review') and (r['commit'],r['run'])==(rev,str(num)) and r['renderer']=='Blender 4.3.2 Cycles CPU/OIDN';q=[i for i in r['ordinals_1_based'] if a<=i[0]<=b];assert [i[0] for i in q]==list(range(a,b+1));ledger+=q;lis.append(p/'chunk.mkv');
 if last is not None:
  vs=[diff(last,p/'before.png'),diff(id0,p/'identity.png')];assert max(vs)<=1.;seams.append(vs)
 if id0 is None:id0=p/'identity.png'
 last=p/'last.png'
assert len(ledger)==686;t=Path('story.list');t.write_text(''.join("file '"+str(f.resolve())+"'\n" for f in lis));movie=out/'PARKING_V1_NUDGE_CARTS_CLEAR_BAY_432_SILENT.mp4';sp.run(['ffmpeg','-hide_banner','-v','error','-f','concat','-safe','0','-i',str(t),'-vf','settb=1/60000,setpts=N*1000','-r','60','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-an','-video_track_timescale','60000','-movflags','+faststart',str(movie)],check=True);v=json.loads(sp.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-of','json',str(movie)]))['streams'][0];assert v['nb_read_frames']=='686' and v['avg_frame_rate']=='60/1' and [v['width'],v['height']]==[432,768];(out/'scene-QA.json').write_text(json.dumps({'native_inclusive':[1589,2274],'source_ordinal_zero_based':[1588,2273],'source_sha':rev,'render_runs':[52865591888,52866314797],'actual_packaging_run':os.environ['GITHUB_RUN_ID'],'frames_decoded':686,'width':432,'height':768,'FPS':60,'overlap_channel_RMS':seams,'picture_sha256':hashlib.sha256(movie.read_bytes()).hexdigest(),'frame_receipts':ledger},separators=(',',':')))
