from art import *
names='neutral content happy grin bigGrin grinCheeky grinSmug grinWink grinBig grinJoy laughing joy smug scheming sideGrin slyGrin wink nervous worried scared superScared shocked sad angry rage skeptic thinking deadpan sleepy asleep wince'.split()
labels='Bình thường|Hài lòng|Vui|Cười toe|Cười lớn|Cười tinh nghịch|Cười đắc ý|Cười nháy mắt|Cười tròn mắt|Cười híp mắt|Cười sặc sụa|Sung sướng|Tự mãn|Mưu mô|Cười nhếch|Cười ranh mãnh|Nháy mắt|Hồi hộp|Lo lắng|Sợ hãi|Sợ tột độ|Ngạc nhiên|Buồn|Giận|Giận sôi máu|Nghi ngờ|Suy nghĩ|Mặt lạnh|Buồn ngủ|Ngủ|Nhăn mặt'.split('|')
@lru_cache(None)
def face(e):
 i,g,blink=e if isinstance(e,tuple) else (e,0,False)
 key=str(e)
 ink='#180f1c';white='#fffafa'
 im=Image.new('RGBA',(512,512),'#d8211a' if i==24 else (0,0,0,0));d=ImageDraw.Draw(im)
 def line(p,w=8,c=ink):d.line(p,c,w,joint='curve')
 def curve(x,y,w,h,l=0):
  return [(x+w*u,y+h*(1-u*u)+l*u) for u in np.linspace(-1,1,41)]
 def poly(p,c,w=7):d.polygon(p,c);line(p+[p[0]],w)
 def eye(x,y,r,h,c):d.ellipse((x-r,y-h,x+r,y+h),c)
 for s in [-1,1]:
  x=256+89*s;y=263
  if blink or i==29:line(curve(x,y,52,29));continue
  if i in (9,11) or i in (7,16) and s<0:line(curve(x,y+13,51,-35));continue
  if i==10 or i==30 and s<0:line([(x+s*39,218),(x-s*36,260),(x+s*39,293)]);continue
  r=67 if i in (8,19,20,21) else 55
  h=r+5
  eye(x,y,r,h,ink);eye(x,y,r-7,h-7,white)
  a=x+g*13+(-s*12 if i in (13,23) else 0)
  b=y- (27 if i==26 else 10)
  size=14 if i in (18,20,24) else 23 if i in (19,21) else 30
  eye(a,b,size,size+5,ink);eye(a-9,b-11,6,7,white)
  if i in (1,5,6,7,12,13,15,23,24,25,27,28,30):
   slope=-s*(31 if i in (13,23,24) else 17 if i==5 or i==25 and s==1 else 4)
   level={1:220,5:229,6:247,7:245,12:246,15:259 if s<0 else 218,25:252 if s<0 else 219,27:245,28:268}.get(i,232)
   p=curve(x,level,65,2,slope)
   d.polygon([(x-66,160),(x+66,160)]+p[::-1],'#d8211a' if i==24 else (0,0,0,0))
   line(p,9)
  elif i in (17,18,19,20,22):line(curve(x,184,50,-8,s*19),8)
  elif i in (3,4,14):line(curve(x,188,47,-11,-s*7),7)
  if i==20:
   line(curve(x,341,48,12),6);a=x+s*104
   poly([(a,270),(a-14,304),(a-10,317),(a,321),(a+13,310)],'#bdeafa',4)
 if i in (2,10,11):
  poly(curve(256,341,82,15,9)+curve(256,341,82,95,9)[::-1],'#420d21')
  eye(253,410,35,16,'#e63961')
 elif i in (3,4,5,6,7,8,9,13,14,15,17):
  w={4:88,17:61,13:64}.get(i,75);sl=-24 if i in (13,14,15) else 13 if i in range(5,10) else 0
  x=269 if i==14 else 256
  poly(curve(x,351,w,14,sl)+curve(x,351,w,78 if i!=17 else 54,sl)[::-1],white)
  if 5<=i<=9:line([(190,382),(207,385),(215,378),(229,382)],4)
  else:line(curve(x,358,w-9,27,sl),4)
 elif i in (1,12,16,25,26):line(curve(256,380,43,10,-10 if i!=1 else 0))
 elif i in (18,19):line([(256+k*12,389+7*cos(k*2)) for k in range(-2 if i==18 else -5,3 if i==18 else 6)])
 elif i==20:
  poly([(256+k*14,384-25*(1-k*k/36)+4*cos(k*3)) for k in range(-6,7)]+curve(256,386,84,38)[::-1],'#760f27')
  line(curve(256,409,57,-7),9,white)
 elif i==21:eye(256,383,19,22,ink)
 elif i in (22,23,30):line(curve(256,390,34,-11))
 elif i==24:
  poly([(177,346),(335,346),(316,449),(196,449)],ink)
  for k in range(6):
   x=196+k*23
   for y,v in [(355,1),(440,-1)]:d.polygon([(x-9,y),(x+9,y),(x,y+v*24)],white)
 else:line([(235,382),(277,382)])
 texture(key,im);return key
