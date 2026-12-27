from stage import *
import stage,engine
Path('views').mkdir(exist_ok=True)
setup(720)
texture('pink',Image.open('pink.png'))
def v2(e):
 if 'v2' not in texs:
  im=Image.new('RGBA',(512,512));d=ImageDraw.Draw(im);ink='#15101b'
  for x in (170,342):
   d.ellipse((x-63,220,x+63,356),'white',ink,8)
   d.ellipse((x-32,238,x+36,317),ink)
   d.ellipse((x-21,245,x-4,262),'white')
   d.arc((x-59,168,x+55,243),201,337,ink,9)
  d.polygon([(185,364),(220,376),(261,379),(301,373),(332,356),(313,398),(287,423),(262,433),(239,431),(208,408)],'white',ink,8)
  d.arc((196,325,322,398),30,151,ink,5)
  texture('v2',im)
 return 'v2'
stage.face=v2
def frame(a=0,z=1,move=False,wall=False):
 w=6.6/z
 if wall:
  camera((-4.9,4.85,-3.5),w,0,0,0,w/17.5)
 else:
  camera((0,3.7+.79*(1-1/z),0),w,a,4,0,w/(14/z if move else 14))
  actor('j',T(0,3,0),'grin',sit=False,arms=(4,9),out=(3,3))
 flat(T(0,7.2,-3.5),21.6,14.4,'pink')
 box(T(0,-.15,4),80,.3,15,'d9deeb')
 for j in range(-9,10):
  box(T(2*j,.002,4),.013,.002,15,'b2b5c9')
  if j>=0:box(T(0,.002,2*j-1.5),55,.002,.013,'b2b5c9')
 return Image.fromarray(render())
def sheet(name,title,rows,cols):
 w,h=396,704
 out=Image.new('RGB',((w+12)*cols+12,84+(h+58)*(len(rows)//cols)),'#101929')
 d=ImageDraw.Draw(out)
 def fn(n):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
 d.text((17,16),title,'white',font=fn(31))
 for j,(key,caption,im) in enumerate(rows):
  im.save('views/'+key+'.jpg',quality=96,subsampling=0)
  x=12+(j%cols)*(w+12);y=77+(j//cols)*(h+58)
  out.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y))
  d.text((x+6,y+h+8),caption,'#ffccdf',font=fn(23))
 out.save('views/'+name+'.jpg',quality=94)
sheet('orbit','01    /    Xoay quanh Jax   •   Nền cố định',[(f'a{a}',f'{a}°',frame(a)) for a in [0,10,20,30,40,45,55,65]],4)
sheet('zoom','02    /    Zoom và tiến máy   •   Cùng hướng nhìn',[(f'z{m}{z}',('Tiến máy' if m else 'Zoom')+f'   {z}×',frame(0,z,m)) for m in (0,1) for z in (1.5,2,3)],3)
sheet('near','03    /    Cận cảnh   •   Xoay máy và soi nền',[(f'near{a}',f'Tiến 2×   ·   {a}°',frame(a,2,True)) for a in (15,35,55)]+[(f'wall{z}',f'Riêng nền   ·   {z}×',frame(0,z,False,True)) for z in (1,2,4)],3)
