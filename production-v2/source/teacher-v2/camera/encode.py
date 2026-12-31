"""Frame-verified Teacher V2 assembly. All animation originates in the local native Blender frames."""
import hashlib,json,subprocess,time,sys,ast,os
from functools import lru_cache
from pathlib import Path
import cv2 as cv, numpy as np
from PIL import Image,ImageDraw,ImageFont
from v2_timeline import MAP,COUNT,EXTRA,SCENES,JOBS
from dialogue_lock import CUES,norm,source_words
cv.setNumThreads(1)
D=Path(os.environ['JAX_STAGE']).resolve()
os.chdir(D)
folder=Path(os.environ['JAX_ENCODE']).resolve();folder.mkdir(exist_ok=True,parents=True)
assert norm(' '.join(t for _,t in source_words()))==norm(' '.join(x[2] for x in CUES))
assert all(x[1]<=y[0] for x,y in zip(CUES,CUES[1:]))
def sha(b):return hashlib.sha256(b).hexdigest()
def literal(py):
 return next(ast.literal_eval(n.value) for n in ast.parse(py.read_text()).body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id','')=='K')
smokes=[literal(Path('replay/teacher')/x) for x in ('opening_post.py','post_shot02.py')]
def smoke(im,f):
 K=smokes[int(f>=62)]
 a=max(k for k in K if k<=f);b=min(k for k in K if k>=f)
 u=(f-a)/max(1,b-a)
 for (x,y,r,op) in (np.array(K[a])*(1-u)+np.array(K[b])*u):
  if op<3 or r<2:continue
  x,y,r=[round(z*2) for z in (x,y,r)]
  l=max(x-r-4,0);h=max(y-r-4,0);z=min(x+r+5,1080);q=min(y+r+5,1920)
  if z<=l or q<=h:continue
  sub=im[h:q,l:z];src=sub.copy();cv.circle(src,(x-l,y-h),r,(61,72,101),-1,cv.LINE_AA)
  cv.addWeighted(sub,1-op/315,src,op/315,0,dst=sub)
 return im
def lut(col,offset):
 return np.clip(np.arange(256)[:,None]*np.array(col)+np.array(offset),0,255).astype(np.uint8).reshape(256,1,3)
tint=lut([1.075,.94,1.025],[6,0,2])
x=np.arange(256)/255
brightness=np.round(255*np.minimum(1,x+.135*np.sin(np.pi*x)**1.65)).astype('uint8')
def grade(im,f):
 if f<109:return smoke(im,f)
 if f<240 or 672<=f<=742 or 2000<=f<=2058:
  soft=cv.bilateralFilter(im,7,74,2.6)
  return cv.LUT(cv.addWeighted(soft,.94,im,.06,0),brightness)
 if 1355<=f<1442:return cv.LUT(im,tint)
 if f>=2346:return cv.GaussianBlur(im,(13,13),2.)
 return im
@lru_cache(maxsize=50)
def card(label,kind):
 font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',56)
 rows=[label]
 if font.getlength(label)>919:
  words=label.split();pairs=[[' '.join(words[:i]),' '.join(words[i:])] for i in range(1,len(words))]
  rows=min(pairs,key=lambda p:max(map(font.getlength,p)))
 w=round(max(map(font.getlength,rows)))+56;h=len(rows)*69+27
 assert w<1040,(label,w)
 p=Image.new('RGBA',(w,h));d=ImageDraw.Draw(p)
 d.rounded_rectangle((0,0,w-1,h-1),23,fill=(15,20,29,226))
 color={'amber':'#FFDB77','red':'#FF9990','neutral':'#FFFFFA'}[kind]
 for i,row in enumerate(rows):d.text((w/2,44+i*69),row,font=font,anchor='mm',fill=color)
 return p
def subtitle(im,i):
 for l,r,t,py,kind in CUES:
  if l<=i<r:
   p=card(t,kind);w,h=p.size
   if im.width!=1080:p=p.resize((round(w*im.width/1080),round(h*im.width/1080)),Image.Resampling.LANCZOS)
   im.paste(p,((im.width-p.width)//2,round(im.height*py-p.height/2)),p)
   break
 return im
def video_cmd(p,w,h,crf):
 return ['ffmpeg','-nostdin','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r','30','-i','-','-an','-c:v','libx264','-threads','2','-preset','veryfast','-pix_fmt','yuv420p','-crf',str(crf),'-video_track_timescale','60000',str(p)]
def bounds(n):
 chunks={1:(0,55),12:(55,77),13:(77,99),14:(99,120)}
 if n in chunks:return chunks[n]
 a,z=SCENES[n-1];k=z-z%2
 return MAP[a+a%2], MAP[k]+EXTRA.get(k,(0,))[0]+1
def receipts():
 rows={}
 for p in Path('receipts').glob('*_full.jsonl'):
  for x in p.read_text().splitlines():
   try:r=json.loads(x)
   except ValueError:continue
   rows[r['output']]=r
 return rows
def encode(n,R):
 start,end=bounds(n);proof=[]
 ps=[subprocess.Popen(video_cmd(folder/(f'{n:02d}-{kind}.mp4'),w,h,q),stdin=subprocess.PIPE) for kind,w,h,q in [('AV',1080,1920,16),('mute',360,640,18)]]
 for i in range(start,end):
  r=R[i];f=r['source_f'];k=r['new_beated_frame']
  assert i==MAP[f]+k and 0<=k<=EXTRA.get(f,(0,))[0]
  assert (r['engine']=='CYCLES')==(109<=f<=239 or 672<=f<=742 or 2000<=f<=2058 or f>=2346),(n,i)
  assert not any(t.get('new_mesh_intersections',[]) for t in r['expanded_acting_physical_clearance'])
  raw=Path('frames',r['file']).read_bytes();assert sha(raw)==r['sha256'] and r['wh']==[1080,1920]
  im=cv.imdecode(np.frombuffer(raw,np.uint8),cv.IMREAD_COLOR);assert im.shape==(1920,1080,3)
  im=grade(im,f)
  ps[1].stdin.write(cv.resize(im,(360,640),interpolation=cv.INTER_AREA).tobytes())
  if any(l<=i<h for l,h,*_ in CUES):
   im=cv.cvtColor(np.asarray(subtitle(Image.fromarray(cv.cvtColor(im,cv.COLOR_BGR2RGB)),i)),cv.COLOR_RGB2BGR)
  buf=im.tobytes();ps[0].stdin.write(buf)
  proof.append([i,f,k,r['sha256'],sha(buf)])
 for p in ps:
  p.stdin.close();assert p.wait()==0
 (folder/f'{n:02d}.json').write_text(json.dumps(proof))
 print('Verified and encoded',n,start,end,flush=True)
if __name__=='__main__':
 if not __debug__: raise RuntimeError('Optimized Python not allowed')
 encode(int(sys.argv[1]),receipts())
