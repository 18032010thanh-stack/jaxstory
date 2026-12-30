"""Rebuild only original authored current grass and seamless sky raster."""
import numpy as np
from PIL import Image
import argparse
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,required=True);F=p.parse_args().output;F.mkdir(parents=True,exist_ok=True)

N=1024;rng=np.random.default_rng(6607);noise=np.zeros((N,N));
for k,amp in ((12,3),(48,5),(128,9),(256,18),(512,18),(1024,20)):
 a=np.array(Image.fromarray((rng.random((k,k))*255).astype('uint8')).resize((N,N),Image.Resampling.BICUBIC),dtype=float)/255-.5;noise+=amp*a
col=np.uint8(np.clip(np.array([39,143,50])[None,None,:]+noise[:,:,None]*np.array([1.5,2.0,1.2]),0,255));Image.fromarray(col).save(F/'fine_grass.png')
W0,H=1024,512;Y=np.linspace(0,1,H)[:,None];top=np.array([122,198,222]);bottom=np.array([47,152,210]);sky=np.empty((H,W0,3));sky[:]=top[None,None,:]*(1-Y[:,:,None])+bottom[None,None,:]*Y[:,:,None];a=np.array(Image.fromarray(np.uint8(rng.random((12,18))*255)).resize((W0,H),Image.Resampling.BICUBIC),dtype=float)/255;cloud=np.clip((a-.63)*.65,0,.2)*(1-Y);cloud[:,0:32]*=np.linspace(0,1,32);cloud[:,-32:]*=np.linspace(1,0,32);sky=sky*(1-cloud[:,:,None])+np.array([229,239,236])*cloud[:,:,None];Image.fromarray(np.uint8(np.clip(sky,0,255))).save(F/'sky_final.png')
