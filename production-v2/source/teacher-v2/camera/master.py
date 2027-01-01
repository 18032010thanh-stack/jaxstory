"""TEACHER, 11 complete scenes. GitHub-hosted finishing and decode verification."""
import os,sys,subprocess as sp,json,hashlib,math,shutil
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from light import *
from captions_v1 import cue,paint,write_srt
from functools import lru_cache
assert os.environ['GITHUB_ACTIONS']=='true' and __debug__
cv.setNumThreads(1)
kind=sys.argv[1]
out=Path('delivery');out.mkdir(exist_ok=True)
base=Path('scenes')
ref=Path('teacher-comparison/TEACHER-Goc-V1-V2.mp4')
# Trial frame 390 is the 52nd frame of S08, not the 390th frame of the episode.
trial={0:0,90:90,390:810}
bounds=[0,120,200,289,391,552,622,759,841,1000,1077,1180]
extra={398:50,574:55,1102:38,1516:47,1620:52,2344:58}
clock=[(f,0) for f in range(0,2359,2)]
old=[i+sum(d for k,d in extra.items() if k<f) for i,(f,_) in enumerate(clock)]
# Levels index actual camera cuts. No per-frame auto gain.
def exposure(i):
 i=old[i]
 for stop,amount in [(31,15),(55,14),(120,28),(250,11),(306,10),(353,16),(394,24),(441,18),(477,27),(496,17),(589,15),(695,0),(765,15),(821,13),(949,10),(970,16),(995,17),(1063,30),(1083,22),(1242,15),(1272,26),(1293,17),(1319,10),(1347,14),(1385,11),(1473,13),(1480,0)]:
  if i<stop:return amount
 raise ValueError(i)
def graded(frame,i):
 amount=exposure(i)
 if i<31:
  # The brighter classroom background needs less lift than the teacher's side-lit face.
  x=np.arange(256,dtype=np.float32)/255
  return cv.LUT(frame,np.uint8(np.rint(255*x+amount*6.75*x*(1-x)**2).clip(0,255)))
 return light(frame,amount)
def parts(n):
 return [1,12,13,14] if n==1 else [n]
def verify_receipts():
 m={}
 for n in range(1,12):
  rows=[];proof=[];art=[]
  for task in parts(n):
   rows.extend(map(json.loads,(base/f'scene-{task}.jsonl').read_text().splitlines()))
   proof.extend(json.loads((base/f'{task:02}.json').read_text()))
   art.extend(map(json.loads,(base/f'look-{task}.jsonl').read_text().splitlines()))
  changed={obj for report in art for obj,mat in report['changed']}
  assert not any(' | Head' in o for o in changed)
  if n in (1,2,3,4,5,7,8,9,10,11):assert 'Davis | Torso' in changed,(n,changed)
  if n in (1,2,5,8):assert any(o.startswith('Mic pack rectangular') for o in changed),(n,changed)
  if n==1:assert 'Redhead | Torso' in changed,changed
  r={x['output']:x for x in rows}
  expected=list(range(bounds[n-1],bounds[n]))
  assert sorted(r)==expected and len(r)==len(rows),n
  assert len(proof)==len(r)
  for i,a in zip(expected,proof):
   h=r[i];f,k=clock[i]
   assert h['wh']==[1080,1920] and (h['source_f'],h['new_beated_frame'])==(f,k)
   assert a[:4]==[i,f,k,h['sha256']]
   assert not any(t.get('new_mesh_intersections') for t in h['expanded_acting_physical_clearance'])
   assert abs(h['pts']-i/30)<1e-6
   if f in (36,38,1190,1192):
    assert int(h['misc_images']['Redhead | Head'].split('Misc ')[-1].split('.')[0])=={36:32,38:133,1190:16,1192:19}[f]
  m[n]=dict(frames=len(r),camera='approved' if n in [1,5,8] else 'new',changed=sorted(changed),camera_count=len({tuple(row['camera']) for row in rows}))
 return m
def probe(p):
 return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(p)]))['streams']
def cap(p):
 v=cv.VideoCapture(str(p),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,2]) if hasattr(cv,'CAP_PROP_N_THREADS') else cv.VideoCapture(str(p))
 assert v.isOpened(),p
 return v
def audio_sha(p,a):
 return sp.check_output(['ffmpeg','-v','error','-i',str(p),'-map',a,'-c:a','copy','-f','hash','-']).decode().strip()
stats=verify_receipts()
mirrored=True
track=[cue(n,clock[i][0]) for n in range(1,12) for i in range(bounds[n-1],bounds[n])]
assert len(track)==1180
if kind=='master':write_srt(out/'TEACHER-39.srt',track)
# First assemble the complete clean film without a generational loss. Mirror only in finishing.
tag='mute' if kind=='mute' else 'AV'
filenames=[base/f'{part:02}-{tag}.mp4' for n in range(1,12) for part in parts(n)]
Path('parts.txt').write_text(''.join(f"file '{p}'\n" for p in filenames))
sp.run(['ffmpeg','-v','error','-nostdin','-y','-f','concat','-safe','1','-i','parts.txt','-map','0:v','-c','copy','clean.mp4'],check=True)
assert int(probe('clean.mp4')[0]['nb_frames'])==1180
V=cap('clean.mp4')
size,name,crf={'master':((1080,1920),'TEACHER-JaxFamily-39',16),'mute':((360,640),'TEACHER-39-Mute',17)}[kind]
w,h=size
final=out/(name+'.mp4')
if kind!='mute':
 streams=probe(ref);assert streams[2]['tags']['handler_name']=='Gốc'
 S=cap(ref)
cmd=['ffmpeg','-v','error','-y','-nostdin','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r','30','-i','-','-an','-c:v','libx264','-threads','3','-preset','veryfast','-crf',str(crf),'-pix_fmt','yuv420p','-movie_timescale','48000','-video_track_timescale','60000','-movflags','+faststart','graded.mp4']
enc=sp.Popen(cmd,stdin=sp.PIPE)
targets=[0,19,58,90,108,390,507,813,810,866]
checks={};sheet={};contact=[]
for n in range(1,12):
 for i in range(bounds[n-1],bounds[n]):
  ok,before=V.read();assert ok
  img=graded(before,i)
  if mirrored:img=cv.flip(img,1)
  if kind!='mute':
   if img is before:img=img.copy()
   paint(img,track[i])
  if kind=='master' and i in targets:
   S.set(cv.CAP_PROP_POS_FRAMES,old[i]);ok,X=S.read();assert ok
   orig=X[90:1178,20:632]
   before=cv.flip(before,1)
   paint(before,track[i])
   checks[i]={'reference':score(orig),'before':score(before),'lift':exposure(i)}
   sheet[i]=[cv.resize(x,(207,368),interpolation=cv.INTER_AREA) for x in (orig,before)]
  assert img.shape==(h,w,3)
  enc.stdin.write(img.tobytes())
 print(kind,n,'encoded',flush=True)
assert not V.grab()
V.release()
enc.stdin.close();assert enc.wait()==0
if kind=='mute':shutil.move('graded.mp4',final)
else:
 S.release()
 # Remove exactly the same six inserts from the uploaded source audio stream.
 raw=sp.check_output(['ffmpeg','-v','error','-i',str(ref),'-map','0:a:1','-ar','48000','-ac','2','-f','f32le','-'])
 stride=1600*2*4
 clean=b''.join(raw[j*stride:(j+1)*stride] for j in old)
 assert len(clean)==1180*stride
 sp.run(['ffmpeg','-v','error','-y','-i','graded.mp4','-f','f32le','-ar','48000','-ac','2','-i','-','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','224k','-movie_timescale','48000','-video_track_timescale','60000','-movflags','+faststart',str(final)],input=clean,check=True)
st=probe(final)
v=st[0];assert v['avg_frame_rate']=='30/1' and int(v['nb_frames'])==1180 and [v['width'],v['height']]==list(size)
assert len(st)==(1 if kind=='mute' else 2)
if kind!='mute':assert abs(float(st[1]['duration'])-1180/30)<.002 and abs(float(st[1]['start_time']))<.001
pts=sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','packet=pts','-of','csv=p=0',str(final)])
assert sorted(map(int,pts.splitlines()))==list(range(0,1180*2000,2000))
reader=cap(final)
cuts=[0,19,32,62,90,114,165,198,211,244,276,298,316,347,368,395,424,466,506,541,567,601,646,704,766,809,810,844,898,972,1005,1050,1090,1137,1169]
contrast=[]
for i in range(1180):
 ok,frame=reader.read();assert ok
 small=cv.resize(frame,(90,160),interpolation=cv.INTER_AREA)
 contrast.append(float(cv.cvtColor(small,cv.COLOR_BGR2GRAY).std()))
 if kind=='master':
  if i in sheet:
   checks[i]['decoded']=score(frame)
   sheet[i].append(cv.resize(frame,(207,368),interpolation=cv.INTER_AREA))
  if i in (0,19,32,170,236,390,595,804,810):cv.imwrite(str(out/(f'Frame-{i:04}.jpg')),cv.resize(frame,(405,720),interpolation=cv.INTER_AREA),[cv.IMWRITE_JPEG_QUALITY,94])
  if i in cuts:contact.append(cv.resize(frame,(144,256),interpolation=cv.INTER_AREA))
assert not reader.grab() and min(contrast)>2
reader.release()
if kind=='master':
 for j,i in trial.items():
  row=checks[i];old=row['before'];new=row['decoded'];baseline=row['reference']
  assert new[1]>old[1]+4 and new[5]<old[5]+2,(j,row)
  if j!=0:assert abs(new[1]-baseline[1])<abs(old[1]-baseline[1]),(j,row)
  print('review',j,row)
 def chart(ids,title):
  stack=[]
  for i in ids:
   head=np.full((34,621,3),(32,22,16),np.uint8)
   for x,t in enumerate(['GOC','TRUOC','SAU']):
    cv.putText(head,t+'  '+str(round(i/30,2))+'s',(x*207+9,23),0,.53,(216,235,246),1,cv.LINE_AA)
   stack += [head,np.hstack(sheet[i])]
  cv.imwrite(str(out/title),np.vstack(stack),[cv.IMWRITE_JPEG_QUALITY,94])
 chart(list(trial.values()),'Light-00-03-13.jpg')
 chart([19,58,108,390,813,866],'Light-continuity.jpg')
 cv.imwrite(str(out/'Scenes.jpg'),np.vstack([np.hstack(contact[i:i+7]) for i in range(0,len(contact),7)]),[cv.IMWRITE_JPEG_QUALITY,93])
report=dict(file=final.name,mirrored=mirrored,captions='none' if kind=='mute' else 'V1 original word cues after orientation',bytes=final.stat().st_size,sha256=hashlib.sha256(final.read_bytes()).hexdigest(),wh=size,frames=len(contrast),duration=float(v['duration']),min_contrast=min(contrast),audio='none' if kind=='mute' else 'Goc stream, six breaks removed at 48 kHz',scenes=stats,measures=checks,trial_to_full=trial)
(out/(kind+'.json')).write_text(json.dumps(report,indent=2))
print(final,final.stat().st_size,report['sha256'])
