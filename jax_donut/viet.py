from stage import *
import actors,stage,faces_v2 as v
stage.face=actors.face=v.face
Path('views').mkdir(exist_ok=True)
setup(360)
sheet=Image.new('RGB',(1860,6*296+85),'#191925')
p=ImageDraw.Draw(sheet)
def f(n):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
p.text((20,16),'JAX   /   31 BIỂU CẢM     •     V2',font=f(38),fill='#ffd5ba')
for i,name in enumerate(v.names):
 camera((0,4.56,0),2.38,0,0,0,.28)
 actor('j',T(0,3,0),i,sit=False)
 a=Image.fromarray(render()).crop((0,176,360,464)).resize((300,240))
 x=6+i%6*310;y=82+i//6*296
 sheet.paste(a,(x,y));p.text((x+6,y+247),v.labels[i],font=f(23))
sheet.save('views/Jax-V2.jpg',quality=96)
