"""Check the decoded delivery against V1 and the approved V2 proof sheets."""
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
import json,sys
from functools import lru_cache
from fullhd import base, CAM, plan, spans, edges

root=Path(__file__).parent
dst=Path(sys.argv[1])
@lru_cache(maxsize=4)
def sheet(path):
    return Image.open(path).convert('RGB')

def tile(path,row,col,pitch=276):
    x,y=col*144,row*pitch
    return sheet(path).crop((x,y,x+144,y+256))

def reduced(image):
    return np.asarray(image.resize((54,96),Image.Resampling.LANCZOS),dtype=np.int16)

def read_sample(folder,k,j):
    return tile(folder/f'final-{k//8:02}.jpg',k%8,j)

old={(s['scene'],s['start']):k for k,s in enumerate(base['shots'])}
images={}
scores=[]
for k,s in enumerate(plan['shots']):
    i=s['scene']
    for j,f in enumerate(s['frames']):
        if i in CAM:
            r=spans(i).index((s['start'],s['end']))
            ref=tile(root/'qa-v2'/f'c{i:02}.jpg',r,j,278)
        else:
            ref=read_sample(root/'qa',old[i,s['start']],j)
        current=read_sample(dst,k,j)
        images[f]=current
        scores.append((round(float(np.abs(reduced(current)-reduced(ref)).mean()),2),i,f))
assert len(images)==447
print('Largest differences (0-255), scene, frame',sorted(scores,reverse=True)[:10])
def montage(pairs,name,columns):
    page=Image.new('RGB',(columns*300,((len(pairs)+columns-1)//columns)*283),'#132632')
    for j,(title,left,right) in enumerate(pairs):
        x=300*(j%columns)
        y=283*(j//columns)
        page.paste(images[left],(x,y))
        page.paste(images[right],(x+144,y))
        ImageDraw.Draw(page).text((x+6,y+259),title,fill='white')
    page.save(dst/name,quality=92)

pairs=[]
for s in plan['scenes'][1:]:
    i,n=s['scene'],s['start']
    pairs.append((f'C{i-1:02} > C{i:02}   {n-1} / {n}',n-1,n))
for i in range(3):
    montage(pairs[i*17:i*17+17],f'seams-{i+1}.jpg',3)
report=json.loads((dst/'report.json').read_text())
assert len(pairs)==51 and report['review']==len(scores)
print('Batch edges flagged',[n for n,diff in report['jumps'] if n in edges])
print('Low change',report['near_static'])
print('New flags',set(n for n,d in report['jumps'])-set(n for n,d in json.loads((root/'qa/report.json').read_text())['jumps']))
summary={'checked':len(scores),'retake_samples':sum(i in CAM for d,i,n in scores),
         'seams':len(pairs),'mean_absolute_difference':round(float(np.mean([d for d,i,f in scores])),2),
         'largest':sorted(scores,reverse=True)[:10]}
(dst/'comparison.json').write_text(json.dumps(summary,indent=1)+'\n')
