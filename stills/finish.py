import os
assert os.environ.get('GITHUB_ACTIONS')=='true'
from pathlib import Path
import zipfile
from PIL import Image
ims=[Image.open(f'out/EP01-{i:02d}.png') for i in range(1,10)]
w,h=ims[0].size
page=Image.new('RGB',(w*3,h*3))
with zipfile.ZipFile('frames.zip','w') as z:
 for i,im in enumerate(ims):
  page.paste(im,(i%3*w,i//3*h))
  for ext in ['png','json']:
   n=f'EP01-{i+1:02d}.'+ext;z.write('out/'+n,n)
 page.save('out/overview.jpg',quality=92);z.write('out/overview.jpg','overview.jpg')
 for n in ['Jax0','Jax1','Mia10,000,000']:z.write('out/'+n+'.png',n+'.png')
