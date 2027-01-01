"""Prepare lossless, silent scene segments with no caption or flip baked in."""
from pathlib import Path
import json,sys,subprocess as sp,os
import numpy as np
from PIL import Image,ImageDraw
ep,scene=sys.argv[1:]
assert os.environ['GITHUB_ACTIONS']=='true' and __debug__
w=Path('work')
rows=sorted(json.loads(x) for x in (w/'poses.jsonl').read_text().splitlines())
dst=Path('picture')
dst.mkdir()
mp=dst/(scene+'.mkv')
def spa(i):
    def lin(a):return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
    def srgb(x):return np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,0)**(1/2.4)-.055)
    b,front,mask=[np.asarray(Image.open(w/'08'/('fluid_'+k)/f'f{i:05}.png').convert('RGB'),np.float32)/255 for k in ('base','opaque','mask')]
    a=np.mean(mask,axis=2,keepdims=True)*.68
    return Image.fromarray(np.round(np.clip(srgb(lin(b)*(1-a)+lin(front)*a),0,1)*255).astype('uint8'))
p=sp.Popen(['ffmpeg','-v','error','-f','rawvideo','-s','1080x1920','-pix_fmt','rgb24','-r','30','-i','-','-an','-c:v','libx264rgb','-threads','3','-crf','0','-preset','veryfast',str(mp)],stdin=sp.PIPE)
photos=[]
for i,_,tag,*_ in rows:
    im=spa(i) if tag=='08' else Image.open(w/f'{i:04}.png').convert('RGB')
    if tag=='S04_FOREST':
        assert im.size==(1000,1460)
        card=Image.new('RGB',(1080,1920),'#d7d1c3')
        ImageDraw.Draw(card).rounded_rectangle((18,118,1062,1785),23,'#faf5e9','#ae9d86',4)
        card.paste(im,(40,150))
        im=card
        photos.append(i)
    assert im.size==(1080,1920)
    p.stdin.write(im.tobytes())
p.stdin.close()
assert p.wait()==0
mp.with_suffix('.json').write_text(json.dumps(dict(indices=[r[0] for r in rows],photos=photos)))
