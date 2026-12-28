import sys,time,os,json,subprocess,hashlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from beat import *
from motion import actors
import imageio_ffmpeg
out=Path('results')
mode=sys.argv[1] if len(sys.argv)>1 else ''
W=540
def log(*args): print('LAB',*args,flush=True)
def sheet(frames,path,n,w,h):
 im=Image.new('RGB',(n*w,((len(frames)+n-1)//n)*(h+26)),'#16212d')
 p=ImageDraw.Draw(im);font=ImageFont.truetype('A/fonts/DejaVuSans.ttf',14)
 for i,(name,x) in enumerate(frames):
  a=i%n*w;y=i//n*(h+26)
  im.paste(x.resize((w,h),Image.Resampling.LANCZOS),(a,y))
  p.text((a+5,y+h+4),str(name),font=font,fill='white')
 im.save(out/path,quality=92)
def legacy():
 import legacy,engine as e,town
 town.signs()
 e.setup(W)
 def render(f,view):
  town.town()
  for d,a in enumerate(actors(f)):legacy.player(a,expression(f,d),d)
  e.camera(view[:3],*view[3:])
  return Image.fromarray(e.render())
 return render
def key_times():
 return sorted(set(range(0,300,4))|{10,25,63,75,82,88,93,96,99,101,106,116,128,142,153,165,178,200,218,235,251,268,281,290,299})
def modern():
 import bridge as b
 for f in key_times():
  for (r,_,_),a in zip(b.players,actors(f)):b.key(r,a,f)
 for r in list(b.roots)+list(b.roots.values()):
  for c in r.animation_data.action.fcurves:
   for k in c.keyframe_points:k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
 def render(f,view):
  return b.frame(f,[expression(f,0),expression(f,1)],view,W)
 return render
def faces():
 import bridge as b
 frames=[]
 for i,name in enumerate(FACES):
  b.key(b.players[0][0],(0,3,0,0,0,0,0,0,3,3,4,4,0,0,0,0),-1)
  img=b.frame(-1,[i,0],(0,4.44,0,2.25,0,1,0,.42),324,True)
  frames.append((f'{i+1:02}  '+name,img))
 sheet(frames,'JAX-30.jpg',5,246,246)
def study(new):
 start=time.perf_counter()
 render=modern() if new else legacy()
 tag='Next' if new else 'V1'
 log('setup',tag,time.perf_counter()-start)
 if new:faces()
 frames=[]
 for f in [8,36,70,88,99,106,130,152,165,190,219,248,277,299]:
  t=time.perf_counter()
  im=render(f,camera_at(f,*actors(f),False))
  log(tag,f,round(time.perf_counter()-t,3))
  frames.append((str(f),im))
  sheet(frames,tag+'.jpg',7,170,302)
if __name__=='__main__':
 if mode=='preview':
  # Separate processes so the GL capture tables always start clean.
  for step in ('new','old'):subprocess.run([sys.executable,__file__,step],check=True)
 else:study(mode=='new')
