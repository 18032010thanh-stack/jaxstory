"""One complete S01 native post pass; source-time captions and authored translucent puffs."""
import ast,sys,filecmp,os
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parent;T=D.parent
P=D/(sys.argv[1] if len(sys.argv)>1 else 'scene01_v1');N=P/'native';O=P/'composite';O.mkdir(exist_ok=True)
def kmap(path):
 t=ast.parse(path.read_text())
 for v in t.body:
  if isinstance(v,ast.Assign) and any(isinstance(k,ast.Name) and k.id=='K' for k in v.targets):
   return ast.literal_eval(v.value)
 raise ValueError(path)
K0=kmap(T/'opening_post.py');K1=kmap(T/'post_shot02.py')
def puffs(K,f):
 if f in K:return K[f]
 a=max(k for k in K if k<f);z=min(k for k in K if k>f);u=(f-a)/(z-a)
 return [tuple(v+(q-v)*u for v,q in zip(x,y)) for x,y in zip(K[a],K[z])]
# Exact visible word transitions observed in native source, not timing guessed from old captions.
keys=[(0,'OUR'),(15,'MATH'),(29,'TEACHER'),(48,'ROASTS'),(68,'US'),(80,'EVERY'),(99,'DAY'),
      (112,'TODAY'),(134,'HE'),(141,'ROASTED'),(158,'HIMSELF'),(182,'IN'),(192,'FRONT'),(199,'OF'),(205,'THE'),(208,'WHOLE'),(223,'SCHOOL')]
font=ImageFont.truetype(os.environ.get('STORYTIME_DEJAVU_BOLD','DejaVuSans-Bold.ttf'),34)
for file in sorted(N.glob('render_*.png')):
 f=int(file.stem[-4:])
 if '--retain-certified-exterior' in sys.argv and f>=109:
  old=D/'scene01_r2'/'native'/file.name;old_comp=D/'scene01_r2'/'composite'/file.name
  assert filecmp.cmp(file,old,shallow=False) and filecmp.cmp(O/file.name,old_comp,shallow=False),f
  continue
 im=Image.open(file).convert('RGBA')
 if f<=108:
  col=(102,73,62) if f<62 else (91,63,55)
  for x,y,r,a in puffs(K0 if f<62 else K1,f):
   if r<2 or a<4:continue
   layer=Image.new('RGBA',im.size);dr=ImageDraw.Draw(layer);dr.ellipse((x-r,y-r,x+r,y+r),fill=(*col,int(a)))
   im=Image.alpha_composite(im,layer)
 word=next(t for n,t in reversed(keys) if n<=f)
 d=ImageDraw.Draw(im);d.text((270,146),word,font=font,fill='#fffdfa',stroke_width=3,stroke_fill='#201813',anchor='mm')
 im.convert('RGB').save(O/file.name,compress_level=4)
print('scene S01 composites',len(list(O.glob('render_*.png'))))
