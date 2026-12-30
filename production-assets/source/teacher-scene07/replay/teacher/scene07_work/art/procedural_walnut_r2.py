"""Original deterministic tileable anisotropic walnut grain; no source photos."""
import numpy as np
from PIL import Image
from pathlib import Path
N=1024;rng=np.random.default_rng(7307);freq=np.fft.fftfreq(N)
fx,fy=np.meshgrid(freq,freq)
def field(sx,sy):
 a=rng.normal(0,1,(N,N));s=np.exp(-.5*((fx/sx)**2+(fy/sy)**2));v=np.fft.ifft2(np.fft.fft2(a)*s).real;return v/v.std()
broad=field(.0038,.016);mid=field(.010,.075);fine=field(.027,.22);pore=field(.10,.32)
x,y=np.meshgrid(np.arange(N)*2*np.pi/N,np.arange(N)*2*np.pi/N)
# Low irregular horizontal drift; restrained wood veins, not sine-wave waves.
warpy=field(.0028,.006)*.035+.018*np.sin(3*x+.2*np.sin(y))
v=y+warpy;grain=(np.sin(151*v+mid*.65)+.36*np.sin(247*v+fine*.3))
dark=np.maximum(0,grain-.68)**2
base=np.array([113,48,19],dtype=float)
out=base + broad[...,None]*np.array([13,8,3.9])+mid[...,None]*np.array([10,6.0,3.2])+fine[...,None]*np.array([6,3.5,1.8])-dark[...,None]*np.array([22,12,6])+pore[...,None]*np.array([1.8,1.15,.7])
Image.fromarray(np.uint8(np.clip(out,0,255)),'RGB').save(Path(__file__).with_name('original_warm_walnut_r2.png'),compress_level=7)
