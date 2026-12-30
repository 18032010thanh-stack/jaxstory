from PIL import Image
from pathlib import Path
ids=[1,5,8,14,16,17,18,20,23,25,39,44,47,52,59,88,98,99,102,121,133,137,116,95];d=next(Path('../common/native_cast/face').rglob('Misc'))
im=Image.new('RGBA',(6*192,4*192),(0,0,0,0))
for j,i in enumerate(ids):im.paste(Image.open(d/f'texture.{i:04d}.png').convert('RGBA').resize((192,192),Image.Resampling.LANCZOS),((j%6)*192,(j//6)*192))
im.save('private/authentic-Misc-ep.png')
