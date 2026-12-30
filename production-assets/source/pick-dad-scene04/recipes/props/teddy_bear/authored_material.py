from PIL import Image,ImageFilter
import numpy as np
from pathlib import Path
D=Path(__file__).resolve().parent
im=Image.open(D/'diffuse.jpg').convert('RGB');a=np.asarray(im,dtype=np.float32)
rng=np.random.default_rng(671)
s=a.mean(2);dark=a.max(2)<70
# retain donor physical tonal folds and eye/nose pixels; pull orange/cream
# to muted tan cotton fabric with multi-scale nap and authored fine yarn.
noise=rng.normal(0,5.5,s.shape)
m1=np.asarray(Image.fromarray(np.clip(rng.normal(127,34,(384,384)),0,255).astype(np.uint8)).resize(im.size,Image.Resampling.BICUBIC),dtype=np.float32)-127
m2=np.asarray(Image.fromarray(np.clip(rng.normal(127,22,(80,80)),0,255).astype(np.uint8)).resize(im.size,Image.Resampling.BICUBIC),dtype=np.float32)-127
shade=np.clip((s-146)*.10,-27,20)+noise+m1*.16+m2*.12
out=np.asarray([156,132,107],dtype=np.float32)[None,None,:]+shade[:,:,None]
out[dark]=a[dark]*.50+8
Image.fromarray(np.uint8(np.clip(out,0,255))).save(D/'PD_teddy_authored_tan_fabric.png')
