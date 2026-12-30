"""True 1080 native actual renderer output composition, original approved captions and authored actual effects.
Preserve exact raw/guide PNG unchanged, stream full native RGB to a 30 fps encoder rather than duplicating large PNGs.
Each output ordinal has deterministic actual raw SHA and composite uncompressed RGB SHA receipt.
"""
from pathlib import Path
import ast,sys,json,hashlib,subprocess,math,os,time
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
D=Path(__file__).resolve().parent.parent;W=D/'final1080_v1';sys.path.insert(0,str(D/'scene01_work'));from guided_denoise import denoise
R=[4,8,9,4,5,6,4,2,2,3,3]
SP=[(0,239),(240,399),(400,577),(578,780),(781,1102),(1103,1242),(1243,1517),(1518,1681),(1682,1999),(2000,2153),(2154,2358)]
FON='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';font=ImageFont.truetype(FON,68)
J=json.loads((W/'native1080_jobs.json').read_text())
def sha(p):
 with p.open('rb') as fd:return hashlib.file_digest(fd,'sha256').hexdigest()
def literal(path,k):
 for n in ast.parse(path.read_text()).body:
  if isinstance(n,ast.Assign) and any(isinstance(q,ast.Name) and q.id==k for q in n.targets):return ast.literal_eval(n.value)
 raise ValueError((path,k))
def puffs(K,f):
 if f in K:return K[f]
 a=max(k for k in K if k<f);z=min(k for k in K if k>f);u=(f-a)/(z-a)
 return [tuple(v+(q-v)*u for v,q in zip(x,y)) for x,y in zip(K[a],K[z])]
def compose(i,f,p):
 n=f'render_{f:04d}.png';raw=p/'native'/n
 im=Image.open(raw).convert('RGB');assert im.size==(1080,1920)
 guide=None
 if i==1 and f>=109:
  guide=p/'guides'/n;assert Image.open(guide).size==im.size;im=denoise(raw,guide)
 elif (i==4 and 672<=f<=742) or (i==10 and 2000<=f<=2058):
  guide=p/'school_guides'/n;assert Image.open(guide).size==im.size;im=denoise(raw,guide)
 if i==1 and f<=108:
  im=im.convert('RGBA');col=(102,73,62) if f<62 else (91,63,55);K0=literal(D/'opening_post.py','K');K1=literal(D/'post_shot02.py','K')
  for x,y,r,a in puffs(K0 if f<62 else K1,f):
   if r<2 or a<4:continue
   layer=Image.new('RGBA',im.size);dr=ImageDraw.Draw(layer);dr.ellipse((2*(x-r),2*(y-r),2*(x+r),2*(y+r)),fill=(*col,int(a)));im=Image.alpha_composite(im,layer)
  im=im.convert('RGB')
 if i==7 and 1355<=f<1442:
  ar=np.asarray(im,dtype=np.float32);ar=ar*np.array([1.025,.94,1.075],dtype=np.float32)+np.array([2.,0.,6.],dtype=np.float32);im=Image.fromarray(np.uint8(np.clip(ar,0,255)),'RGB')
 if i==11 and f>=2346:
  im=im.filter(ImageFilter.GaussianBlur(radius=2.0))
 else:
  q=D/f'scene{i:02d}_work'/('scene_composite.py' if i==1 else 'scene11_post_r3.py' if i==11 else f'scene{i:02d}_post.py')
  keys=literal(q,'keys');word=next(t for k,t in reversed(keys) if k<=f)
  cy=205 if (i==3 and f>=551 or i==4 and f>=743) else 217 if i==11 and 2210<=f<=2284 else 146
  ImageDraw.Draw(im).text((540,cy*2),word,font=font,fill='#fffdfa',stroke_width=6,stroke_fill='#201813',anchor='mm')
 return im,raw,guide
def receipt_lookup(i,waiting=False):
 out={}
 for j in J:
  if j['scene']!=i:continue
  q=W/'worker_receipts'/f"{j['id']}.jsonl"
  if not q.exists() and waiting:continue
  assert q.exists(),q
  jhash=hashlib.sha256(json.dumps(j,sort_keys=True,separators=(',',':')).encode()).hexdigest()
  for l in q.read_text().splitlines():
   try:row=json.loads(l)
   except json.JSONDecodeError:
    if waiting:continue
    raise
   assert row['job_sha256']==jhash and row['actual_blender_render'] and row['dimensions']==[1080,1920] and row['source_native_ordinal']%2==0 and row['file'] not in out
   out[row['file']]=row
 return out
def actual_compare(im,old):
 # Compare corresponding source-clock *approved actual 540 render*, not an external image; a true 1080 rerender differs in pixel AA/noise.
 a=np.asarray(im.resize((540,960),Image.Resampling.LANCZOS),dtype=np.float32);q=np.asarray(Image.open(old).convert('RGB'),dtype=np.float32)
 delta=np.abs(a-q);lum=a@np.array([.2126,.7152,.0722],np.float32);oldlum=q@np.array([.2126,.7152,.0722],np.float32)
 return {'mean_abs_RGB_delta':float(delta.mean()),'pixels_maxch_delta_gt32_fraction':float((delta.max(2)>32).mean()),'luma_correlation':float(np.corrcoef(lum.flatten(),oldlum.flatten())[0,1])}
threads=os.environ.get('TEACHER_POST_THREADS','2');i=int(sys.argv[1]);verify='--verify' in sys.argv;waiting='--wait-ready' in sys.argv;assert not (waiting and verify);folder=D/f'scene{i:02d}_work'/'final1080_v1';approved=folder.parent/f'scene{i:02d}_r{R[i-1]}';a,z=SP[i-1];frames=list(range(a+a%2,z+1,2));rec=receipt_lookup(i,waiting);out=W/'composite_receipts';out.mkdir(exist_ok=True);jsonpath=out/f'S{i:02d}_composite.json';existing=json.loads(jsonpath.read_text()) if verify else None
if not waiting:assert all(f'native/render_{f:04d}.png' in rec for f in frames)
ep=W/'scene_videos';ep.mkdir(exist_ok=True);video=ep/f'Teacher_S{i:02d}_true1080_30_mute.mp4'
# Optional exact independent recomputation in bounded worker processes, only after full physical render receipts exist.
def verify_task(jf):
 j,f=jf;im,raw,guide=compose(i,f,folder);rb=sha(raw);assert rb==rec[str(raw.relative_to(folder))]['png_sha256']
 gsha=None
 if guide:
  gsha=sha(guide);assert gsha==rec[str(guide.relative_to(folder))]['png_sha256']
 rgbh=hashlib.sha256(im.tobytes()).hexdigest()
 row={'source_native_ordinal':f,'final_frame_index':f//2,'native_raw_png_sha256':rb,'native_actual_guide_sha256':gsha,'native_composite_uncompressed_RGB_sha256':rgbh,'dim':[1080,1920]}
 assert all(existing[j][k]==v for k,v in row.items()),(i,f)
 return f
workers=int(os.environ.get('TEACHER_VERIFY_WORKERS','1'))
if verify and workers>1:
 from concurrent.futures import ProcessPoolExecutor
 import multiprocessing
 with ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('fork')) as ex:
  verified=0
  for f in ex.map(verify_task,enumerate(frames),chunksize=1):
   verified+=1
   if verified%20==0:print('Full actual deterministic native RGB parallel verification',i,verified,len(frames),flush=True)
 assert verified==len(frames)
 print('Actual final 1080 scene complete',i,verified,'independent deterministic recomposition',flush=True);sys.exit(0)
oldall=[]
if not verify:
 assert not video.exists() and not jsonpath.exists(),('refuse overwrite',video)
 proc=subprocess.Popen(['ffmpeg','-v','error','-nostdin','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','1080x1920','-framerate','30','-i','-','-c:v','libx264','-threads',threads,'-preset','medium','-crf','17','-pix_fmt','yuv420p','-an','-r','30','-movflags','+faststart',str(video)],stdin=subprocess.PIPE)
# Safe CPU parallel actual composition only when all native raw/guide receipts already exist.
# Returns exactly the same RGB bytes and deterministic per-frame receipt; no new visual recipe.
def compose_task(jf):
 j,f=jf;im,raw,guide=compose(i,f,folder);rb=sha(raw);assert rb==rec[str(raw.relative_to(folder))]['png_sha256']
 gsha=None
 if guide:
  gsha=sha(guide);assert gsha==rec[str(guide.relative_to(folder))]['png_sha256']
 data=im.tobytes();row={'source_native_ordinal':f,'final_frame_index':f//2,'native_raw_png_sha256':rb,'native_actual_guide_sha256':gsha,'native_composite_uncompressed_RGB_sha256':hashlib.sha256(data).hexdigest(),'dim':[1080,1920]}
 row['same_source_ordinal_approved_visual_metrics']=actual_compare(im,approved/'composite'/f'render_{f:04d}.png')
 return row,data
limit_file=W/'post_worker_limit.json'
parallel_workers=int(os.environ.get('TEACHER_COMPOSE_WORKERS','1'))
if limit_file.exists():parallel_workers=int(json.loads(limit_file.read_text()).get('compose_workers',parallel_workers))
if not waiting and not verify and parallel_workers>1:
 from concurrent.futures import ProcessPoolExecutor
 import multiprocessing
 with ProcessPoolExecutor(max_workers=parallel_workers,mp_context=multiprocessing.get_context('fork')) as ex:
  for j,(row,data) in enumerate(ex.map(compose_task,enumerate(frames),chunksize=1)):
   assert row['source_native_ordinal']==frames[j]
   proc.stdin.write(data);oldall.append(row)
   if j%20==0:print('Parallel actual native composed',i,frames[j],flush=True)
 proc.stdin.close();assert proc.wait()==0;jsonpath.write_text(json.dumps(oldall,indent=2))
 subprocess.run(['ffmpeg','-v','error','-xerror','-nostdin','-threads',threads,'-i',str(video),'-f','null','-'],check=True)
 print('Actual final 1080 scene complete',i,len(frames),video,flush=True);sys.exit(0)
for j,f in enumerate(frames):
 if waiting:
  want=[f'native/render_{f:04d}.png']
  if i==1 and f>=109:want.append(f'guides/render_{f:04d}.png')
  if (i==4 and 672<=f<=742) or (i==10 and 2000<=f<=2058):want.append(f'school_guides/render_{f:04d}.png')
  t0=time.monotonic()
  while not all(n in rec for n in want):
   for job in J:
    if job['scene']==i and f in job['even_source_ordinal_frames']:
     rp=W/'logs'/f"{job['id']}_resource.json"
     if rp.exists():
      q=json.loads(rp.read_text())
      assert q['returncode']==0,(job['id'],q['returncode'],'actual renderer failed, do not fabricate absent frame')
   assert time.monotonic()-t0<600,(i,f,'no actual native receipt arrived in 10m')
   time.sleep(3);rec=receipt_lookup(i,True)
 im,raw,guide=compose(i,f,folder);rb=sha(raw);assert rb==rec[str(raw.relative_to(folder))]['png_sha256']
 gsha=None
 if guide:
  gsha=sha(guide);assert gsha==rec[str(guide.relative_to(folder))]['png_sha256']
 data=im.tobytes();rgbh=hashlib.sha256(data).hexdigest()
 row={'source_native_ordinal':f,'final_frame_index':f//2,'native_raw_png_sha256':rb,'native_actual_guide_sha256':gsha,'native_composite_uncompressed_RGB_sha256':rgbh,'dim':[1080,1920]}
 if verify:
  assert all(existing[j][k]==v for k,v in row.items()),(i,f)
 else:
  row['same_source_ordinal_approved_visual_metrics']=actual_compare(im,approved/'composite'/f'render_{f:04d}.png')
  proc.stdin.write(data)
 oldall.append(row)
 if j%20==0:print('Final native composition verified' if verify else 'Final native composed',i,f,flush=True)
if not verify:
 proc.stdin.close();assert proc.wait()==0;jsonpath.write_text(json.dumps(oldall,indent=2))
 subprocess.run(['ffmpeg','-v','error','-xerror','-nostdin','-threads',threads,'-i',str(video),'-f','null','-'],check=True)
print('Actual final 1080 scene complete',i,len(frames),'independent deterministic recomposition' if verify else video,flush=True)
