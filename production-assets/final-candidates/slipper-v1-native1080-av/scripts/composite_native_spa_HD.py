from pathlib import Path
from PIL import Image
import numpy as np,sys
r=Path(sys.argv[1]);f=int(sys.argv[2])
def read(d):
 im=Image.open(r/d/f'f{f:05}.png').convert('RGB');assert im.size==(1080,1920);return np.asarray(im,dtype=np.float32)/255
def lin(x):return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def srgb(x):return np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,0)**(1/2.4)-.055)
b=read('fluid_base');a=read('fluid_opaque');m=np.mean(read('fluid_mask'),axis=2,keepdims=True);alpha=.68*m
Image.fromarray(np.round(np.clip(srgb((1-alpha)*lin(b)+alpha*lin(a)),0,1)*255).astype('uint8')).save(r/f'f{f:05}.png',compress_level=3)
