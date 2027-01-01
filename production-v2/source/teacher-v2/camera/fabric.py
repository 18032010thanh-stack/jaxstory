from PIL import Image,ImageDraw,ImageFont
import numpy as np,math
rng=np.random.default_rng(14)
iv='#fff2d6';nav='#182840';gold='#efb347';red='#db2032'
colors=['#254268','#8ecbc6','#f3e4bd','#722939','#26574c','#424972','#b06235','#adc6d8','#352949','#80465a','#3e7490','#111016']
accent=['#678abb',iv,'#ac4966',iv,gold,iv,nav,nav,'#b5a0cf',iv,iv,red]
y,x=np.mgrid[:512,:512]
for i,c in enumerate(colors):
 for part in (['body','arm','L','R'] if i==11 else ['body','arm']):
  a=accent[i];im=Image.new('RGB',(512,512),c);d=ImageDraw.Draw(im)
  def rect(x,y,w,h,col):d.rectangle((x,y,x+w,y+h),col)
  def line(points,col,w):d.line(points,fill=col,width=w,joint='curve')
  def poly(points,col):d.polygon(points,fill=col)
  def text(t,x,y,size,col):
   d.text((x,y),t,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',size),fill=col,anchor='mm')
  def collar():
   for s in [-1,1]:poly([(256,52),(256+s*94,0),(256+s*126,69),(256+s*47,126)],a)
  def star(cx,cy,r,col):
   poly([(cx+math.sin(j*math.pi/5)*r*(.43 if j%2 else 1),cy-math.cos(j*math.pi/5)*r*(.43 if j%2 else 1)) for j in range(10)],col)
  if i<11:
   if i in [2,10]:
    for j in range(115,440,65 if i==2 else 240):rect(0,j,512,15 if i==2 else 52,a)
   if i==9:
    for j in range(0,512,82):
     rect(j,0,18,512,'#5f354c');rect(0,j,512,18,'#683348');rect(j+26,0,3,512,'#de9b85');rect(0,j+26,512,3,'#de9b85')
   if part=='arm':
    if i==4:
     for j in (94,131):rect(0,j,512,18,a)
    if i==0:rect(0,0,512,92,a)
    rect(0,386,512,51,c);rect(0,394,512,8,a)
   else:
    if i in (1,3,7,9):
     rect(249,0,14,512,nav if i==3 else c)
     for j in range(110,481,86):d.ellipse((249,j,263,j+14),iv)
     collar()
    if i in (3,5):
     poly([(100,0),(412,0),(256,197)],a);poly([(132,0),(380,0),(256,166)],iv if i==3 else nav)
     if i==3:poly([(225,0),(287,0),(271,51),(282,102),(256,147),(230,102),(241,51)],nav)
    if i in (0,6):
     poly([(74,0),(438,0),(350,80),(256,118),(162,80)],a)
     poly([(119,0),(393,0),(256,93)],nav)
     for j in [196,316]:line([(j,65),(j,201)],iv,7)
     line([(83,458),(147,325),(365,325),(429,458)],a,9)
    if i==4:
     text('07',256,240,165,iv);rect(0,415,512,19,gold)
    if i==7:
     line([(310,155),(426,155),(426,269),(368,293),(310,269),(310,155)],nav,5);rect(310,160,116,19,nav)
    if i==8:
     d.ellipse((143,-100,369,89),a);d.ellipse((159,-100,353,68),nav);star(256,233,79,a)
    if i in (1,10):star(374,149,31,nav)
    if i==2:poly([(178,0),(334,0),(256,76)],a)
    rect(0,476,512,36,c);rect(0,478,512,5,a)
  elif part in ('L','R'):
   fade=np.exp(-((x-260)/163)**2-((y-254)/197)**2)
   q=fade*68+6*np.sin(.98*(x+y))+rng.normal(0,6,x.shape)+9*np.sin(y*.14+np.sin(x*.018)*2)*fade
   im=Image.fromarray(np.clip(q[:,:,None]+[23,31,46],0,255).astype('uint8'));d=ImageDraw.Draw(im)
   rect(0,0,512,49,'#0f1017');rect(0,49,512,5,'#ac8d6e')
   line([(4,125),(111,114),(190,53)],'#b0a28c',5);rect(101,2,38,70,'#374251')
   rect(10,54,5,420,'#83705d');rect(0,463,512,49,'#151923')
   for j in range(3):line([(75,287+j*12),(318-j*42,280+j*13)],'#acb0b4',4)
   if part=='R':im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
  else:
   v=np.sin(x*.036+np.sin(y*.026)*2.4)+np.cos(y*.048+x*.013)+np.sin(x*.09+y*.04)
   q=48+101*np.clip(.48+v*.32,0,1)+rng.normal(0,6,x.shape)
   im=Image.fromarray(np.clip(np.stack((q,q*.094,q*.183),-1),0,255).astype('uint8'));d=ImageDraw.Draw(im)
   for flip in (1,-1):
    def shape(points,col):poly([(u if flip==1 else 512-u,v) for u,v in points],col)
    shape([(0,0),(116,0),(41,168),(114,126),(0,347)],'#110f18')
    shape([(0,290),(166,124),(91,246),(176,211),(4,408),(69,285)],'#f22839')
   if part=='body':
    poly([(116,0),(396,0),(346,512),(166,512)],'#101016')
    for s in [-1,1]:
     poly([(256+s*144,0),(256+s*196,72),(256+s*156,100),(256+s*177,129),(256+s*92,282)],'#400f1a')
     line([(256+s*141,0),(256+s*93,512)],'#c4b5af',5)
     for j in range(27):
      u=256+s*(106-j*4);v=10+6*j
      d.ellipse((u-5,v-5,u+5,v+5),'#dadbe1')
     line([(256+s*218,369),(256+s*135,430)],'#160e15',17)
    star(256,201,47,'#fff7eb');star(256,201,26,'#a40d1d')
    text('ĐÊM',256,318,34,iv);rect(200,345,112,6,red)
    rect(0,474,512,38,'#15131a')
   else:
    rect(0,361,512,76,'#121017');rect(0,387,512,13,red)
    line([(60,305),(337,115),(247,217),(462,138),(147,349)],'#1a0e17',19)
  im.save(f'{i}-{part}.png')
# Staff shirts use the same C6 torso and sleeve coordinates.
for i in (12,13):
 for part in ('body','arm'):
  teacher=i==12
  cloth='#29496a' if teacher else '#662435'
  shade='#162f4d' if teacher else '#431628'
  shirt='#d9ecf4' if teacher else '#fff9ef'
  tie='#c47821' if teacher else '#17384a'
  im=Image.new('RGB',(512,512),shirt if teacher and part=='arm' else cloth)
  d=ImageDraw.Draw(im)
  if part=='arm':
   if teacher:
    rect(0,367,512,63,'#b9d5e6');rect(0,373,512,5,'#fcffff')
    d.ellipse((383,389,402,408),'#577898')
   else:
    rect(0,402,512,38,shirt)
    for j in range(3):d.ellipse((74,294+35*j,95,315+35*j),'#d0a76b')
  else:
   depth=178 if teacher else 260
   poly([(95,0),(417,0),(256,depth)],shirt)
   poly([(219,0),(293,0),(271,50),(241,50)],tie)
   poly([(241,48),(271,48),(286,depth-47),(256,depth),(226,depth-47)],tie)
   for s in (-1,1):
    poly([(256+s*31,0),(256+s*107,0),(256+s*79,85),(256+s*16,47)],'#ffffff')
   if teacher:
    for width,col in [(29,shade),(12,'#edc886')]:
     line([(96,0),(256,depth),(416,0)],col,width)
    rect(0,462,512,50,shade);rect(0,473,512,7,'#edc886')
    rect(345,218,104,13,shade);rect(363,177,10,42,'#f3cd86')
   else:
    for s in [-1,1]:
     poly([(256+s*138,0),(256+s*185,64),(256+s*131,85),(256+s*165,116),(256,303)],shade)
     line([(256+s*137,0),(256,270)],'#a75957',5)
     rect(46 if s==-1 else 350,380,116,22,shade)
    poly([(358,193),(395,163),(405,176),(439,156),(457,193)],shirt)
    rect(343,193,127,14,shade)
    line([(256,274),(256,512)],shade,6)
    for y0 in (322,427):d.ellipse((243,y0,269,y0+26),'#d8ad65')
  im.save(f'{i}-{part}.png')

# Project Family fabric onto the original rig's six 320px UV islands.
from pathlib import Path
for p in Path('.').glob('[0-9]*-*.png'):
 face=Image.open(p).convert('RGB').resize((320,320),Image.Resampling.LANCZOS)
 atlas=Image.new('RGB',(960,640))
 for sx,sy in [(0,0),(320,0),(640,0),(0,320),(320,320),(640,320)]:
  tile=face.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if (sx,sy)==(0,0) else face.crop((7,0,14,320)).resize((320,320))
  if sy and sx:tile=Image.new('RGB',(320,320),face.getpixel((15,12)))
  atlas.paste(tile,(sx,sy))
 atlas.save(p)

# Vietnamese UI and test sheet, UV pre-compensated for the final mirrored shot.
def ui_font(n):
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
for incoming in (True,False):
 display=Image.new('RGB',(512,1024),'#162334')
 pen=ImageDraw.Draw(display)
 pen.rounded_rectangle((8,8,504,1016),38,outline='#415169',width=5)
 def circle(x,y,r,color):pen.ellipse((x-r,y-r,x+r,y+r),color)
 pen.text((256,90),'Cuộc gọi đến' if incoming else 'Đang gọi',fill='white',font=ui_font(45),anchor='mm')
 for x in (152,360):
  circle(x,248,66,'#b6703c');circle(x,248,33,'#f2ac74')
 pen.ellipse((101,213,411,466),'#db915b')
 for x in (198,314):circle(x,321,12,'#352320')
 pen.ellipse((183,336,329,436),'#ffd196')
 pen.arc((220,344,292,405),0,180,fill='#513229',width=5)
 pen.ellipse((231,343,281,375),'#352320')
 pen.text((256,559),'GẤU CƯNG',font=ui_font(69),anchor='mm',fill='#fff4d9')
 pen.text((256,672),'♥',font=ui_font(112),anchor='mm',fill='#ff4a70')
 for x,col in ([(132,'#ef3548'),(380,'#26c791')] if incoming else [(256,'#ef3548')]):
  circle(x,848,67,col)
  pen.arc((x-42,825,x+42,886),190,350,fill='white',width=14)
 display.transpose(Image.Transpose.FLIP_LEFT_RIGHT).save('call_'+('incoming' if incoming else 'connected')+'.png')
page=Image.new('RGB',(768,896),'#fffdf3');pen=ImageDraw.Draw(page)
pen.text((384,75),'KIỂM TRA TOÁN',fill='#17253c',font=ui_font(54),anchor='mm')
pen.text((66,136),'Họ tên: _____________________',fill='#455464',font=ui_font(28))
for row in range(223,861,70):pen.line((72,row,696,row),fill='#617991',width=6)
page.transpose(Image.Transpose.FLIP_LEFT_RIGHT).save('original_math_worksheet_readable.png')
