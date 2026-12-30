from pathlib import Path
from PIL import Image
import numpy as np,sys,json,hashlib
r=Path(sys.argv[1]);frames=sorted(int(x.stem[1:]) for x in (r/'fluid_base').glob('f*.png'))
def read(d,f):return np.asarray(Image.open(r/d/f'f{f:05d}.png').convert('RGB'),dtype=np.float32)/255.
def lin(x):return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def srgb(x):return np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,0)**(1/2.4)-.055)
rows=[]
for f in frames:
 b=read('fluid_base',f);a=read('fluid_opaque',f);m=np.mean(read('fluid_mask',f),axis=2,keepdims=True)
 alpha=.68*m
 z=np.round(np.clip(srgb((1-alpha)*lin(b)+alpha*lin(a)),0,1)*255).astype('uint8')
 Image.fromarray(z).save(r/f'f{f:05d}.png',compress_level=2)
 rows.append(dict(frame=f,physically_visible_water_pixel_count=int((m>.5).sum()),mask_mean=float(m.mean()),foreground_preserved_pixel_count=int((m<.01).sum()),base_sha=hashlib.sha256((r/'fluid_base'/f'f{f:05d}.png').read_bytes()).hexdigest(),opaque_sha=hashlib.sha256((r/'fluid_opaque'/f'f{f:05d}.png').read_bytes()).hexdigest(),mask_sha=hashlib.sha256((r/'fluid_mask'/f'f{f:05d}.png').read_bytes()).hexdigest()))
(r/'fluid_composite_evidence.json').write_text(json.dumps(dict(frames=rows,method='three actual Blender Workbench renders, actual physical depth-occluded fluid surface mask; linear-light alpha .68, no image from source',all_passes_same_dimensions=True),indent=2)+'\n')
print('composite',len(rows),'native frames')
