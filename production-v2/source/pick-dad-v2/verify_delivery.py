"""Technical verification only; no fabricated perceptual audio/QA marks."""
from pathlib import Path
import argparse,json,subprocess,hashlib,math
import numpy as np
from scipy import signal
from PIL import Image
D=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--raw',type=Path,required=True);p.add_argument('--video',type=Path);p.add_argument('--master',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
m=json.loads((D/'edit_plan.json').read_text());rows=m['frames'];count=len(rows)
def out(cmd):return subprocess.check_output(cmd)
actual={}; duplicates=[]; files=[]
if a.raw.is_dir():
 for fn in sorted(a.raw.glob('*.jsonl')):
  for line in fn.read_text().splitlines():
   try:r=json.loads(line); f=r['frame']
   except:continue
   if f in actual:duplicates.append(f)
   actual[f]=r
 for f in sorted(a.raw.glob('F*.png')):
  n=int(f.stem[1:])
  assert 0<=n<count,n
  with Image.open(f)as im:
   expect=[1000,1460] if rows[n]['name']=='S04_FOREST' else [1080,1920]
   assert list(im.size)==expect,(n,im.size,expect)
   im.verify()
  files.append({'frame':n,'bytes':f.stat().st_size,'sha256':hashlib.file_digest(f.open('rb'),'sha256').hexdigest()})
camflag=[r for r in actual.values()if r.get('camera_collision')]; compensate=[r['frame'] for r in actual.values()if r.get('camera_guard_adjusted')]
report=dict(status='technical only; independent story/picture and actual listening separate',canonical_commit=m['canonical_donor'],source_commit=m['source_baseline'],actual_native_images=len(files),expected_frame_count=count,exact_output_length_s=count/30,
 camera={'checked':len(actual),'camera_inside_world_flags':camflag,'camera_guard_adjusted_frames':compensate,'average_yaw_change_deg':float(np.mean([abs(r['offset_degrees']) for r in actual.values()])) if actual else None},
 duplicate_attempt_rows=duplicates,native_raster_receipts=files)
if a.video:
 assert len(files)==count and len(actual)==count and not camflag, (len(files),len(actual),camflag[:8])
 q=json.loads(out(['ffprobe','-v','error','-show_streams','-of','json',str(a.video)]))['streams']
 v=next(x for x in q if x['codec_type']=='video'); au=next(x for x in q if x['codec_type']=='audio')
 assert v['width']==1080 and v['height']==1920 and v['r_frame_rate']=='30/1' and int(v['nb_frames'])==count,v
 assert au['sample_rate']=='48000' and au['channels']==2,au
 subprocess.run(['ffmpeg','-hide_banner','-v','error','-xerror','-threads','1','-i',str(a.video),'-f','null','-'],check=True)
 report['native_encode']={'sha256':hashlib.file_digest(a.video.open('rb'),'sha256').hexdigest(),'bytes':a.video.stat().st_size,'video_codec':v['codec_name'],'audio_codec':au['codec_name'],'decodable_from_start_to_end':True,'audio_stream_duration':au['duration']}
 if a.master:
  def pcm(f):return np.frombuffer(out(['ffmpeg','-hide_banner','-v','error','-threads','1','-i',str(f),'-map','0:a:0','-ac','2','-ar','48000','-c:a','pcm_f32le','-f','f32le','-']),np.float32).reshape(-1,2)
  x,y=pcm(a.master),pcm(a.video)
  dur=count*1600;len_y=len(y);assert len(x)==dur and len_y>=dur and len_y-dur<=1024,(len(x),len_y,dur)
  y=y[:dur]; corr=float(np.corrcoef(x.ravel(),y.ravel())[0,1]);lags=[]
  for f in (int(count*.08),int(count*.30),int(count*.60),int(count*.90)):
   k=f*1600;n=12000;a1=x[k:k+n].mean(1);b1=y[k:k+n].mean(1)
   cs=signal.correlate(b1,a1); lag=signal.correlation_lags(n,n); bound=(lag>=-512)&(lag<=512);lags.append(int(lag[bound][np.argmax(cs[bound])]))
  report['native_encode']['aac_compare']={'pcm_presentation_samples':dur,'decoded_aac_samples_including_pad':len_y,'master_corr':corr,'window_lag_samples':lags,'digital_clip_samples':int(np.sum(abs(y)>=1))}
  assert corr>.98 and all(abs(x)<=1 for x in lags) and not (abs(y)>=1).any(),report['native_encode']
a.out.write_text(json.dumps(report,indent=2)+'\n')
print('actual',len(files),'expected',count,'world flags',len(camflag),'technical pass' if a.video else 'partial receipt')
