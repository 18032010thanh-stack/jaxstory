from episodes.ep03 import *
import subprocess,time,sys
D=Path('../out');D.mkdir(exist_ok=True)
W=1080;H=1920
def overlay(im):
 a=np.array(im);return a[:,:,:3],a[:,:,3:4].astype(np.float32)/255
def stamp(img,layer,x,y,alpha=1):
 fg,m=layer;bg=img[y:y+len(fg),x:x+fg.shape[1]]
 bg[:]=bg+(fg.astype(np.float32)-bg)*(m*alpha)
def heading():
 im=Image.new('RGBA',(W,142));p=ImageDraw.Draw(im)
 s='Will Jax hit 100 subs?'
 size=81
 while p.textlength(s,font(size))>W-96:size-=1
 for y,col,w in [(82,'#160e27',12),(73,'#ffffff',9)]:
  p.text((540,y),s,font=font(size),anchor='mm',fill=col,stroke_width=w,stroke_fill='#160e27')
 return overlay(im)
title=heading()
def subscribe(done):
 im=Image.new('RGBA',(610,216));p=ImageDraw.Draw(im)
 p.rounded_rectangle((40,23,570,165),75,'#391523')
 p.rounded_rectangle((40,13,570,155),75,'#12ae89' if done else '#f51b31','white',9)
 if done:p.line([(89,84),(108,100),(147,55)],'white',11,joint='curve')
 else:p.polygon([(92,52),(92,114),(143,83)],fill='white')
 p.text((339,84),'SUBSCRIBED' if done else 'SUBSCRIBE','white',font=font(50),anchor='mm')
 return overlay(im)
cta=[subscribe(False),subscribe(True)]
def confetti(im,f):
 rng=random.Random(92)
 for k in range(145):
  t=(f-924)/30; x=rng.random()*1270-90+65*sin(4*t+k)
  y=-rng.random()*1430+t*rng.uniform(623,1471)
  if y<-25 or y>1950 or (135<x<939 and 404<y<837) or (322<x<721 and 872<y<1550):continue
  box2=cv2.boxPoints(((x,y),(rng.random()*9+3,21),k*63+t*372))
  cv2.fillConvexPoly(im,np.int32(box2),ImageColor.getrgb('#'+COLORS[k%6]),cv2.LINE_AA)
def finish(im,f):
 if 881<=f<924:
  b=ease((f-881)/4)
  y=6
  stamp(im,cta[0],235,y,b)
  x=702
  dy=int(12*sin((f-881)*1.3))
  pts=np.int32([(0,0),(20,105),(43,78),(69,122),(91,109),(66,66),(103,61)])+[x,y+77+dy]
  cv2.fillPoly(im,[pts.astype('int32')],(255,255,255),cv2.LINE_AA)
  cv2.polylines(im,[pts.astype('int32')],True,(28,16,34),6,cv2.LINE_AA)
  if f>=885:cv2.circle(im,(x,y+77),10+((f-885)%6)*8,(255,255,255),4,cv2.LINE_AA)
 if 924<=f<962 or 990<=f<1044:confetti(im,f)
 if f>=1068:
  # Fire from the launcher in screen space. The ribbons arc under gravity.
  rng=random.Random(93)
  for j in range(316):
   dt=(f-1068-rng.uniform(0,7))/30
   x=795+dt*rng.uniform(-1630,1210)
   y=1320-dt*rng.uniform(1140,3350)+1580*dt*dt
   if dt<0 or (300<x<606 and 955<y<1340) or (90<x<990 and 476<y<770):continue
   rect=cv2.boxPoints(((x,y),(rng.uniform(6,17),rng.uniform(22,52)),j*63+dt*461))
   cv2.fillConvexPoly(im,np.int32(rect),ImageColor.getrgb('#'+COLORS[j%6]),cv2.LINE_AA)
  confetti(im,f-144)
 for peak,mag in [(214,24),(258,26),(418,21),(528,21),(677,30),(776,25),(924,43),(1068,31)]:
  if peak<=f<peak+6:im=cv2.convertScaleAbs(im,alpha=1,beta=mag*(1-(f-peak)/6))
 if f<53:stamp(im,title,0,31,1-ease((f-42)/10))
 return im
SAMPLES=[0,34,84,111,145,173,201,224,253,258,270,292,294,309,327,338,339,354,375,379,395,408,417,418,432,453,478,492,505,527,535,553,588,630,651,677,713,776,844,861,881,923,924,975,1006,1057,1085,1133]
def run():
 preview='--sample' in sys.argv
 setup(W);portrait_icons()
 sheet=Image.new('RGB',(216*8,384*6),'#241644')
 if not preview:
  cmd='ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i pipe:0 -an -vf scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p -c:v libx264 -crf 15 -threads 3 -preset veryfast -colorspace bt709 -color_trc bt709 -color_primaries bt709 ../out/picture.mp4'
  proc=subprocess.Popen(cmd.split(),stdin=subprocess.PIPE)
 start=time.monotonic()
 metrics=[]
 for f in SAMPLES if preview else range(END):
  im=frame(f)
  sample=im[::12,::12].astype(float)
  delta=float(np.abs(sample-prev).mean()) if metrics else 100.
  spread=float(sample.std())
  metrics.append((f,spread,delta));prev=sample
  if spread<12:raise RuntimeError(('Blank raw frame',f,spread))
  im=finish(im,f)
  if f in SAMPLES:
   k=SAMPLES.index(f);thumb=Image.fromarray(im).resize((216,384),Image.Resampling.LANCZOS)
   ImageDraw.Draw(thumb).text((3,1),str(f),font=font(16),fill='white',stroke_fill='black',stroke_width=2)
   sheet.paste(thumb,(216*(k%8),384*(k//8)))
   if f in [270,309,354,395,432,505,527,588,651,677,776,844,861,881,923,924,1085]:Image.fromarray(im).resize((540,960),Image.Resampling.LANCZOS).save(D/f'check_{f}.jpg',quality=94)
  if not preview:proc.stdin.write(im.tobytes())
  if f%100==0:print(f,round(time.monotonic()-start,2))
 if not preview:
  proc.stdin.close();assert proc.wait()==0
 sheet.save(D/'review.jpg',quality=94)
 json.dump({'count':len(metrics),'elapsed':round(time.monotonic()-start,3),'min_raw_standard_deviation':min(metrics,key=lambda x:x[1]),'identical_pairs':[f for f,s,d in metrics if d==0]},open(D/'frames.json','w'),indent=2)
if __name__=='__main__':run()
