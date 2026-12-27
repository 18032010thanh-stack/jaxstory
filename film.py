from scene import *
sheet=Image.new('RGB',(6*162,6*288))
for j in range(34):
 im=shot(j+1,.54,j*2.33+.65)
 sheet.paste(im.resize((162,288)),(j%6*162,j//6*288))
sheet.save('out/scenes.jpg',quality=91)
if __import__('sys').argv[-1]=='proof':quit()
from mix import beats,FPS,lines
import subprocess
proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r',str(FPS),'-i','-','-i','mix.wav','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','faststart','out/Hem-17.mp4'],stdin=subprocess.PIPE)
counter=0
for i,(line,n) in enumerate(zip(lines,beats),1):
 print('scene',i,n)
 words=line.split();groups=[];group=[]
 for word in words:
  group.append(word)
  if len(group)>=4 or word[-1] in '!.?,' and len(group)>=2:
   groups.append(group);group=[]
 if group:
  if len(group)==1 and groups:groups[-1]+=group
  else:groups.append(group)
 for j in range(n):
  im=shot(i,j/(n-1),counter/FPS+.36);counter+=1
  d=ImageDraw.Draw(im)
  idx=int(max(0,j-1)/max(1,n-(15 if i in (12,16,21,25,26,28,31) else 30 if i==34 else 4))*len(words))
  for g in groups:
   if idx<len(g):break
   idx-=len(g)
  caption=' '.join(g)
  size=53
  while font(size).getlength(caption)>633:size-=2
  d.text((W/2,986),caption,font=font(size),fill='#ffde46' if any(v in caption.lower() for v in ('ngoại','màu vàng','ký ức','nam','mười hai')) else 'white',stroke_width=6,stroke_fill='#110e20',anchor='mm')
  if i==1:
   d.rounded_rectangle((215,109,505,181),18,'#bf3039')
   d.text((360,145),'HẺM 17',font=font(46),anchor='mm')
  if i==34 and j>n-24:im=Image.blend(im,Image.new('RGB',im.size,'#161127'),smooth((j-n+24)/23))
  proc.stdin.write(im.tobytes())
proc.stdin.close();assert proc.wait()==0
print(counter,counter/FPS)
