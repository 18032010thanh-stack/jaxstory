"""True RGB lossless shot transport plus independently decodable 1080p60 review. Never reads the private reference or mixed soundtrack."""
from pathlib import Path as P
import json,subprocess as sp,sys,os,hashlib
root=P(os.environ['EP_ROOT']).resolve();tmp=P(os.environ['RUNNER_TEMP']);s=os.environ['EP_SEG'];v=int(os.environ['EP_VER']);start=int(os.environ['HD_START']);stop=int(os.environ['HD_STOP']);mode=os.environ['HD_MODE'];clock={'A':(0,383),'B':(383,261),'C':(644,315),'D':(959,297),'E':(1256,207),'F':(1463,792),'G':(2255,221),'H':(2476,448)};off,length=clock[s];assert s in clock and v in (1,2) and mode in ('canary','candidate') and 1<=start<=stop<=length
if mode=='canary':assert stop-start<61
if s=='C':assert stop<=254 or start>=255,"C cannot straddle the revised native edit"
p=tmp/'pixels';out=tmp/'deliver';p.mkdir();out.mkdir()
env={**os.environ,'EP_OUTPUT':str(p),'EP_START':str(start),'EP_END':str(stop),'EP_STEP':'1','EP_PERCENT':'100','EP_QUALITY':'master'}
def run(a,**kw):sp.run(a,check=True,**kw)
def output(a):return sp.check_output(a)
name=f'TALL_{s}_V{v}_native{start:04d}-{stop:04d}'
bld='code/episode.py' if s=='A' else 'code/beats.py';run(['blender','-b','-t','4','--disable-autoexec','--python-exit-code','1','-P',str(root/bld)],cwd=root,env=env)
native=root/f'native/TALL_{s}_V{v}.blend';assert native.is_file() and native.stat().st_size>1000000
# One native and one process per normal source scene; no cross-machine frame mixtures.
run(['xvfb-run','-a','blender','-b','-t','4','--disable-autoexec',str(native),'--python-exit-code','1','-P',str(root/'code/motion_review.py')],cwd=root,env=env)
receipt=json.loads((p/'hashes.json').read_text());n=stop-start+1;assert [x['ordinal'] for x in receipt]==list(range(start-1,stop)),(s,start,stop,len(receipt))
for i,x in enumerate(receipt):
 f=p/x['output'];assert f.name==f'{i:05d}.png' and hashlib.sha256(f.read_bytes()).hexdigest()==x['sha256']
for i in [0,n-1]:
 import struct
 with (p/f'{i:05d}.png').open('rb') as f:
  f.seek(16);assert struct.unpack('>II',f.read(8))==(1080,1920)
loss=out/(name+'_RGB_LOSSLESS.mkv');mobile=out/(name+'_1080p60_SILENT.mp4')
source=['ffmpeg','-nostdin','-v','error','-framerate','60','-start_number','0','-i',str(p/'%05d.png')];common=['-map','0:v:0','-an','-threads','4']
run(source+common+['-c:v','ffv1','-level','3','-coder','1','-context','1','-g','1','-slicecrc','1','-pix_fmt','bgr0',str(loss)])
def rgb_framehash(args):
 buf=output(args+['-map','0:v:0','-an','-threads','2','-c:v','rawvideo','-pix_fmt','rgb24','-f','framehash','-hash','sha256','-']).decode()
 return [line.split(',')[-1].strip() for line in buf.splitlines() if ',' in line and not line.startswith('#')]
pixel=rgb_framehash(source);roundtrip=rgb_framehash(['ffmpeg','-nostdin','-v','error','-i',str(loss)]);assert pixel==roundtrip and len(pixel)==n,'Lossless CODEC must keep every decoded Blender RGB byte.'
run(['ffmpeg','-nostdin','-v','error','-i',str(loss)]+common+['-c:v','libx264','-preset','fast','-crf','16','-profile:v','high','-pix_fmt','yuv420p','-r','60','-video_track_timescale','60000','-movflags','+faststart',str(mobile)])
probe=json.loads(output(['ffprobe','-v','error','-count_frames','-select_streams','v:0','-show_entries','stream=codec_name,width,height,avg_frame_rate,nb_read_frames,duration','-of','json',str(mobile)]))['streams'][0];assert (int(probe['nb_read_frames']),probe['width'],probe['height'],probe['avg_frame_rate'])==(n,1080,1920,'60/1')
for i,x in enumerate(receipt):x['global_source_frame']=off+start-1+i;x['decoded_rgb_sha256']=pixel[i]
(out/'rendered-native-frames.json').write_text(json.dumps(receipt,indent=1))
report={'scope':mode+' native 1080x1920/60; silent; no release or creative signoff','scene':s,'variant':v,'native_frame_inclusive':[start,stop],'source_global_inclusive':[off+start-1,off+stop-1],'native_sha256':hashlib.sha256(native.read_bytes()).hexdigest(),'recipe_commit':os.getenv('RECIPE_SHA'), 'run_id':os.getenv('GITHUB_RUN_ID'),'one_native_one_machine':True,'verified_lossless_rgb_frames':n,'distinct_rgb_samples':len(set(pixel)),'render_seconds':sum(x['seconds'] for x in receipt),'renderer':os.environ['EP_ENGINE'],'samples':os.environ['EP_SAMPLES'],'probe':probe}
(out/'proof.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=1))
with (out/'sha256.txt').open('w') as dest:
 for f in sorted([loss,mobile,out/'proof.json',out/'rendered-native-frames.json']):dest.write(f'{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.name}\n')
