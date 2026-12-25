"""Check the empty sets from every principal camera before blocking."""
from library.home import *
setup(432)
portrait_icons()
dst=Path('../out');dst.mkdir(exist_ok=True)
sheet=Image.new('RGB',(4*288,2*512))
for i,(mode,target,w,yaw,el,lens) in enumerate([
 ('inside',(0,6,0),10,0,4,.75),
 ('inside',(5,4,2),10,20,10,1.04),
 ('all',(0,4,13),12.5,180,6,.94),
 ('all',(0,2,6),17,179,66,1.0),
 ('all',(0,6,13),15,0,4,.85),
 ('all',(0,4,1),9,0,1,.37),
 ('lane',(-8,4,22),11,74,7,.96),
 ('award',(0,5,0),13,0,3,.67)]):
 if mode=='award':awards_hall()
 else:
  set_home(0,mode)
  if mode!='lane':board(0,98,target=100)
 camera(target,w,yaw,el,lens=lens)
 im=Image.fromarray(render())
 im.save(dst/f'set_{i}.jpg',quality=93)
 sheet.paste(im.resize((288,512),Image.Resampling.LANCZOS),(288*(i%4),512*(i//4)))
sheet.save(dst/'review.jpg',quality=94)
