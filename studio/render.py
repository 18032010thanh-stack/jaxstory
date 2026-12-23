from episodes.ep02 import *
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
 s='When you almost hit 10 subscribers'
 size=64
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
  t=(f-660)/30; x=rng.random()*1270-90+65*sin(4*t+k)
  y=-rng.random()*1430+t*rng.uniform(623,1471)
  if y<-25 or y>1950 or (220<x<860 and 408<y<1240):continue
  box2=cv2.boxPoints(((x,y),(rng.random()*9+3,21),k*63+t*372))
  cv2.fillConvexPoly(im,np.int32(box2),ImageColor.getrgb('#'+COLORS[k%6]),cv2.LINE_AA)
def finish(im,f):
 if 617<=f<660:
  b=ease((f-617)/4)
  y=1480+int(80*(1-b))
  stamp(im,cta[0],235,y,b)
  x=666
  dy=int(12*sin((f-617)*1.3))
  pts=np.int32([(0,0),(20,105),(43,78),(69,122),(91,109),(66,66),(103,61)])+[x,y+94+dy]
  cv2.fillPoly(im,[pts.astype('int32')],(255,255,255),cv2.LINE_AA)
  cv2.polylines(im,[pts.astype('int32')],True,(28,16,34),6,cv2.LINE_AA)
  if f>=621:cv2.circle(im,(x,y+94),17+((f-621)%6)*13,(255,255,255),4,cv2.LINE_AA)
 if f>=660 and not 686<=f<710:confetti(im,f)
 for peak,mag in [(94,32),(551,35),(571,38),(660,43)]:
  if peak<=f<peak+6:im=cv2.convertScaleAbs(im,alpha=1,beta=mag*(1-(f-peak)/6))
 if f<90:stamp(im,title,0,31,1-ease((f-81)/8))
 return im
SAMPLES=[0,34,65,86,94,101,111,128,145,180,211,237,253,258,262,277,285,311,334,367,397,437,474,508,530,551,571,576,580,597,614,633,652,659,660,665,675,693,714,724,737,742]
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
   if f in [580,597,614,633,659,660,665,675]:Image.fromarray(im).resize((540,960),Image.Resampling.LANCZOS).save(D/f'check_{f}.jpg',quality=94)
  if not preview:proc.stdin.write(im.tobytes())
  if f%100==0:print(f,round(time.monotonic()-start,2))
 if not preview:
  proc.stdin.close();assert proc.wait()==0
 sheet.save(D/'review.jpg',quality=94)
 json.dump({'count':len(metrics),'elapsed':round(time.monotonic()-start,3),'min_raw_standard_deviation':min(metrics,key=lambda x:x[1]),'identical_pairs':[f for f,s,d in metrics if d==0]},open(D/'frames.json','w'),indent=2)
if __name__=='__main__':run()
