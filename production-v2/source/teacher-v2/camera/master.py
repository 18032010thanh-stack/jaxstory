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
# Trial frame 390 is the 71st frame of S08, not the 390th frame of the episode.
trial={0:0,90:90,390:1020}
bounds=[0,120,250,394,496,695,765,949,1083,1242,1319,1480]
extra={398:50,574:55,1102:38,1516:47,1620:52,2344:58}
clock=[(f,k) for f in range(0,2359,2) for k in range(extra.get(f,0)+1)]
# Levels index actual camera cuts. No per-frame auto gain.
def exposure(i):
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
  assert not any(o.startswith('Lead ') or ' | Head' in o or o.startswith('Wearable ') for o in changed)
  if n in (1,2,3,4,5,7,8,9,10,11):assert 'Davis | Torso' in changed,(n,changed)
  if n in (1,2,5,8):assert any(o.startswith('Mic pack rectangular') for o in changed),(n,changed)
  if n==1:assert any(o.startswith('Book hard cover') for o in changed),changed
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
    assert int(h['misc_images']['Lead | Head'].split('Misc ')[-1].split('.')[0])=={36:32,38:133,1190:16,1192:19}[f]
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
@lru_cache(None)
def banner(n,hold):
 im=Image.new('RGB',(1920,90),'#10151e');draw=ImageDraw.Draw(im)
 font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
 for x,title,label,color in [(20,'GỐC','TẠM DỪNG' if hold else '','#F5C469'),(654,'V1','TẠM DỪNG' if hold else '','#B5C4EF'),(1288,'V2 • LẬT NGANG',f'CẢNH {n:02}','#71E4C7')]:
  draw.rounded_rectangle((x,24,x+7,65),3,fill=color)
  draw.text((x+25,44),title,fill='white',anchor='lm',font=ImageFont.truetype(font,35))
  draw.text((x+602,46),label,fill=color,anchor='rm',font=ImageFont.truetype(font,22))
 return np.asarray(im)[:,:,::-1]
stats=verify_receipts()
mirrored=kind in ('mirror','compare','mute')
track=[cue(n,clock[i][0]) for n in range(1,12) for i in range(bounds[n-1],bounds[n])]
assert len(track)==1480
if kind=='master':write_srt(out/'TEACHER-V1-on-V2.srt',track)
# First assemble the complete clean film without a generational loss. Mirror only in finishing.
tag='mute' if kind=='mute' else 'AV'
filenames=[base/f'{part:02}-{tag}.mp4' for n in range(1,12) for part in parts(n)]
Path('parts.txt').write_text(''.join(f"file '{p}'\n" for p in filenames))
sp.run(['ffmpeg','-v','error','-nostdin','-y','-f','concat','-safe','1','-i','parts.txt','-map','0:v','-c','copy','clean.mp4'],check=True)
assert int(probe('clean.mp4')[0]['nb_frames'])==1480
V=cap('clean.mp4')
size,name,crf={'mirror':((1080,1920),'TEACHER-V2-Blazer-Mirror',16),'master':((1080,1920),'TEACHER-V2-Blazer-Full',16),'compare':((1920,1200),'TEACHER-V2-Blazer-Compare',17),'mute':((360,640),'TEACHER-V2-Blazer-Mute',17)}[kind]
w,h=size
final=out/(name+'.mp4')
if kind!='mute':
 streams=probe(ref);assert streams[2]['tags']['handler_name']=='Gốc'
 S=cap(ref)
cmd=['ffmpeg','-v','error','-y','-nostdin','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r','30','-i','-','-an','-c:v','libx264','-threads','3','-preset','veryfast','-crf',str(crf),'-pix_fmt','yuv420p','-movie_timescale','48000','-video_track_timescale','60000','-movflags','+faststart','graded.mp4']
enc=sp.Popen(cmd,stdin=sp.PIPE)
targets=[0,19,58,90,108,390,612,1003,1020,1056]
checks={};sheet={};contact=[]
for n in range(1,12):
 for i in range(bounds[n-1],bounds[n]):
  ok,before=V.read();assert ok
  img=graded(before,i)
  if mirrored:img=cv.flip(img,1)
  if kind!='mute':
   if img is before:img=img.copy()
   paint(img,track[i])
  if kind=='compare':
   ok,frame=S.read();assert ok
   frame[:90]=banner(n,clock[i][1]>0)
   frame[90:1178,1288:1900]=cv.resize(img,(612,1088),interpolation=cv.INTER_AREA)
   frame[1178:]=(30,21,16)
   for x,col in zip([20,654,1288],[(105,196,245),(239,196,181),(199,228,113)]):
    frame[1186:1190,x:x+612]=(58,47,37)
    frame[1186:1190,x:x+round(612*(i+1)/1480)]=col
   img=frame
  elif kind=='master' and i in targets:
   S.set(cv.CAP_PROP_POS_FRAMES,i);ok,X=S.read();assert ok
   orig=X[90:1178,20:632]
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
 sp.run(['ffmpeg','-v','error','-y','-i','graded.mp4','-i',str(ref),'-map','0:v:0','-map','1:a:1','-c','copy','-disposition:a:0','default','-movie_timescale','48000','-video_track_timescale','60000','-movflags','+faststart',str(final)],check=True)
 assert audio_sha(ref,'0:a:1')==audio_sha(final,'0:a:0')
st=probe(final)
v=st[0];assert v['avg_frame_rate']=='30/1' and int(v['nb_frames'])==1480 and [v['width'],v['height']]==list(size)
assert len(st)==(1 if kind=='mute' else 2)
if kind!='mute':assert abs(float(st[1]['duration'])-1480/30)<.002 and abs(float(st[1]['start_time']))<.001
pts=sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','packet=pts','-of','csv=p=0',str(final)])
assert sorted(map(int,pts.splitlines()))==list(range(0,1480*2000,2000))
reader=cap(final)
cuts=[0,19,62,90,114,165,211,244,279,322,374,390,417,462,489,542,610,646,715,744,805,884,926,974,1020,1071,1121,1181,1257,1280,1311,1376,1410,1450,1472]
contrast=[]
for i in range(1480):
 ok,frame=reader.read();assert ok
 small=cv.resize(frame,(90,160),interpolation=cv.INTER_AREA)
 contrast.append(float(cv.cvtColor(small,cv.COLOR_BGR2GRAY).std()))
 if kind=='mirror' and i in (0,90,390,1020):
  cv.imwrite(str(out/f'Mirror-{i:04}.jpg'),cv.resize(frame,(405,720),interpolation=cv.INTER_AREA),[cv.IMWRITE_JPEG_QUALITY,94])
 if kind=='compare' and i in (19,390,1020):
  cv.imwrite(str(out/f'Compare-{i:04}.jpg'),cv.resize(frame,(960,600),interpolation=cv.INTER_AREA),[cv.IMWRITE_JPEG_QUALITY,94])
 if kind=='master':
  if i in sheet:
   checks[i]['decoded']=score(frame)
   sheet[i].append(cv.resize(frame,(207,368),interpolation=cv.INTER_AREA))
  if i in (0,19,32,170,390,994,1020):cv.imwrite(str(out/(f'Frame-{i:04}.jpg')),cv.resize(frame,(405,720),interpolation=cv.INTER_AREA),[cv.IMWRITE_JPEG_QUALITY,94])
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
 chart([19,58,108,390,1003,1056],'Light-continuity.jpg')
 cv.imwrite(str(out/'Scenes.jpg'),np.vstack([np.hstack(contact[i:i+7]) for i in range(0,len(contact),7)]),[cv.IMWRITE_JPEG_QUALITY,93])
report=dict(file=final.name,mirrored=mirrored,captions='none' if kind=='mute' else 'V1 original word cues after orientation',bytes=final.stat().st_size,sha256=hashlib.sha256(final.read_bytes()).hexdigest(),wh=size,frames=len(contrast),duration=float(v['duration']),min_contrast=min(contrast),audio='none' if kind=='mute' else 'original compare stream 0:a:1, hash verified',scenes=stats,measures=checks,trial_to_full=trial)
(out/(kind+'.json')).write_text(json.dumps(report,indent=2))
print(final,final.stat().st_size,report['sha256'])
