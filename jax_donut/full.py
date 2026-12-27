"""Render every frame of Jax. Run from this directory with Python 3.12."""
import subprocess
from story import *
W,H=1080,1920
setup(W)
make_icons()
def overlay(im):
 a=np.array(im);return a[:,:,:3],a[:,:,3:4].astype(np.float32)/255
def stamp(img,layer,x,y,alpha=1):
 fg,m=layer;bg=img[y:y+len(fg),x:x+fg.shape[1]]
 bg[:]=bg+(fg.astype(np.float32)-bg)*(m*alpha)
def heading():
 s='When you have 0 subscribers'
 im=Image.new('RGBA',(W,142));p=ImageDraw.Draw(im)
 size=67
 while p.textlength(s,font(size))>W-101:size-=1
 for y,col,w in [(80,'#23152c',12),(71,'#ffffff',9)]:
  p.text((540,y),s,font=font(size),anchor='mm',fill=col,stroke_width=w,stroke_fill='#1d1520')
 return overlay(im)
title=heading()
def subscribe():
 im=Image.new('RGBA',(610,216));p=ImageDraw.Draw(im)
 p.rounded_rectangle((40,23,570,165),80,'#391523')
 p.rounded_rectangle((40,13,570,155),80,'#f51b31','white',9)
 p.polygon([(92,52),(92,114),(143,83)],fill='white')
 p.text((339,84),'SUBSCRIBE','white',font=font(53),anchor='mm')
 return overlay(im)
cta=subscribe()
def pointer():
 im=Image.new('RGBA',(158,172));p=ImageDraw.Draw(im)
 pts=[(14,9),(41,142),(69,108),(100,161),(127,144),(95,94),(139,86),(14,9)]
 p.polygon(pts,'white');p.line(pts,'#21141c',8,joint='curve')
 return overlay(im)
cursor=pointer()
def vignette():
 y,x=np.ogrid[-1:1:480j,-1:1:270j]
 return cv2.resize((1.0-.036*(x*x+y*y)**1.65).astype('f'),(W,H))[:,:,None]
vign=vignette()
def sparks(im,a):
 overlay=np.zeros((960,540,3),np.uint8)
 rng=random.Random(19)
 for i in range(218):
  x=rng.uniform(-.07,1.07);v=rng.uniform(.36,1.14)
  y=(a*v+rng.uniform(0,1))%1.4
  x+=sin(7*a+10*y+i)*.041
  radius=int(rng.uniform(2,11)*max(.38,(1.5-y)))
  cv2.circle(overlay,(int(x*540),int(960-840*y)),radius,(255,147+rng.randint(-57,88),51),-1,cv2.LINE_AA)
 light=cv2.addWeighted(overlay,.74,cv2.GaussianBlur(overlay,(41,41),11),2.1,0)
 # Luminous waves at the bottom of the reveal, with the number kept clear.
 y,x=np.ogrid[0:1:960j,0:1:540j]
 z=np.maximum(0,1-((1-y)*3.42)+.1*np.cos(x*26+a*21)+.051*np.sin(x*61-a*17))
 fire=np.clip(z[:,:,None]**1.6*[370,181,39],0,255).astype(np.uint8)
 return cv2.addWeighted(im,1,cv2.resize(cv2.add(light,fire),(W,H)),min(1,(1.63-a)*2.1),max(0,1-a*4.7)*157)
def composite(im,f):
 im=cv2.convertScaleAbs(im,alpha=1.035,beta=-4)
 np.multiply(im,vign,out=im,casting='unsafe')
 if 884<=f<928:
  k=ease((f-884)/6);im=cv2.convertScaleAbs(im,alpha=1-.142*k)
  stamp(im,cta,235,1245+int(75*(1-k)),k)
  x=684;y=1331+int(99*(1-ease((f-884)/13))+13*sin(.39*f))
  stamp(im,cursor,x,y,k)
  t=((f-896)%20)/20
  if f>=896:
   cv2.circle(im,(x+17,y+12),int(20+143*t),(255,255,255),max(1,int(7*(1-t))),cv2.LINE_AA)
  cv2.rectangle(im,(307,1510),(771,1529),(255,255,255),-1)
  cv2.rectangle(im,(311,1514),(311+int(456*(f-884)/43),1525),(251,25,43),-1)
 if 928<=f<977:im=sparks(im,(f-928)/30)
 for peak in [635,659,682,713]:
  if peak<=f<=peak+6:im=cv2.convertScaleAbs(im,alpha=1,beta=39*(1-(f-peak)/7))
 stamp(im,title,0,164)
 return im
if __name__=='__main__':
 cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','pipe:0','-an','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','15','-threads','3','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-t','38.933333','-movflags','+faststart','Jax-Donut.mp4']
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 min_spread=(999.,0)
 for f in range(1168):
  if f%120==0:print('Frame',f)
  scene=frame(f)
  min_spread=min(min_spread,(float(scene[::12,::12].std()),f))
  proc.stdin.write(composite(scene,f).tobytes())
 print('Lowest frame standard deviation and index:',min_spread)
 proc.stdin.close()
 raise SystemExit(proc.wait())
