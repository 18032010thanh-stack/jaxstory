from episodes.ep03v2 import *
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
  t=(f-928)/30; x=rng.random()*1270-90+65*sin(4*t+k)
  y=-rng.random()*1430+t*rng.uniform(623,1471)
  if y<-25 or y>1950 or (135<x<939 and 404<y<837) or (322<x<721 and 872<y<1550):continue
  box2=cv2.boxPoints(((x,y),(rng.random()*9+3,21),k*63+t*372))
  cv2.fillConvexPoly(im,np.int32(box2),ImageColor.getrgb('#'+COLORS[k%6]),cv2.LINE_AA)
def shine(im,f):
 import engine
 from library.creator import spark_points
 if not spark_points:return
 for peak,k in [(255,0),(286,2),(295,1),(305,3),(393,0),(585,2),(636,1)]:
  if abs(peak-f)>=7:continue
  x,y,_,w=engine.VP@spark_points[-4+k]
  if w<0:continue
  x=int((1+x/w)*540);y=int((1-y/w)*960)
  r=round((1-abs(peak-f)/7)**2*min(123,490/w))
  if r<3:continue
  for a in range(8):
   angle=a*pi/4+f*.036
   size=r if a%2==0 else r*.4
   u,v=cos(angle),sin(angle)
   pts=np.int32([(x-size*.058*v,y+size*.058*u),(x+size*u,y+size*v),(x+size*.058*v,y-size*.058*u)])
   cv2.fillConvexPoly(im,pts,(255,253,231),cv2.LINE_AA)
  cv2.circle(im,(x,y),max(1,r//10),(255,255,255),-1,cv2.LINE_AA)
 spark_points.clear()
def finish(im,f):
 shine(im,f)
 if 885<=f<928:
  b=ease((f-885)/4)
  y=6
  stamp(im,cta[0],235,y,b)
  x=702
  dy=int(12*sin((f-885)*1.3))
  pts=np.int32([(0,0),(20,105),(43,78),(69,122),(91,109),(66,66),(103,61)])+[x,y+77+dy]
  cv2.fillPoly(im,[pts.astype('int32')],(255,255,255),cv2.LINE_AA)
  cv2.polylines(im,[pts.astype('int32')],True,(28,16,34),6,cv2.LINE_AA)
  if f>=889:cv2.circle(im,(x,y+77),10+((f-889)%6)*8,(255,255,255),4,cv2.LINE_AA)
 if 928<=f<975 or 1013<=f<1080:confetti(im,f)
 if f>=1104:
  # Fire from the launcher in screen space. The ribbons arc under gravity.
  rng=random.Random(93)
  for j in range(316):
   dt=(f-1104-rng.uniform(0,7))/30
   x=795+dt*rng.uniform(-1630,1210)
   y=1320-dt*rng.uniform(1140,3350)+1580*dt*dt
   if dt<0 or (300<x<606 and 955<y<1340) or (90<x<1090 and 476<y<770):continue
   rect=cv2.boxPoints(((x,y),(rng.uniform(6,17),rng.uniform(22,52)),j*63+dt*461))
   cv2.fillConvexPoly(im,np.int32(rect),ImageColor.getrgb('#'+COLORS[j%6]),cv2.LINE_AA)
  confetti(im,f-176)
 for peak,mag in [(181,19),(196,29),(249,44),(257,58),(271,49),(279,45),(291,32),(302,21),(539,33),(722,23),(752,29),(816,19),(928,39),(1104,28)]:
  if peak<=f<peak+6:im=cv2.convertScaleAbs(im,alpha=1,beta=mag*(1-(f-peak)/6))
 if f<53:stamp(im,title,0,31,1-ease((f-42)/10))
 return im
SAMPLES=[0,45,76,102,134,157,175,181,191,201,237,248,257,271,277,286,303,311,327,349,352,367,377,396,413,430,444,457,471,485,502,516,527,539,548,557,566,576,584,600,612,628,647,664,682,698,722,752,781,816,839,848,865,885,927,928,956,983,1011,1031,1068,1086,1118,1159]
def run():
 preview='--sample' in sys.argv
 setup(W);portrait_icons()
 sheet=Image.new('RGB',(216*8,384*8),'#241644')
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
   if f in [175,181,257,271,277,303,352,367,413,444,502,516,539,557,576,600,628,664,722,752,816,885,928,1118]:Image.fromarray(im).resize((432,768),Image.Resampling.LANCZOS).save(D/f'check_{f}.jpg',quality=93)
  # Live counts create a unique texture per frame. Release it once the frame is read.
  if f>=REVEAL:
   for key in list(texs):
    if key.startswith('live(') or key.endswith('live_result'):texs.pop(key).release()
  if not preview:proc.stdin.write(im.tobytes())
  if f%100==0:print(f,round(time.monotonic()-start,2))
 if not preview:
  proc.stdin.close();assert proc.wait()==0
 sheet.save(D/'review.jpg',quality=94)
 json.dump({'count':len(metrics),'elapsed':round(time.monotonic()-start,3),'min_raw_standard_deviation':min(metrics,key=lambda x:x[1]),'identical_pairs':[f for f,s,d in metrics if d==0]},open(D/'frames.json','w'),indent=2)
if __name__=='__main__':run()
