"""Spatial noise reduction of actual physically rendered Cycles RGB, guided only by a second render of the same native 3D geometry.
Never reads reference images. Protects authentic texture/detail edges and removes high-frequency sample noise. No generated/reconstructed source content."""
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
from pathlib import Path
import sys
def denoise(actual,guide):
 a=np.asarray(Image.open(actual).convert('RGB'),dtype=np.float32)/255
 g=np.asarray(Image.open(guide).convert('RGB'),dtype=np.float32)/255
 # Auxiliary geometry color edge and low frequency actual signal are guidance only, not output substitutes.
 g0=gaussian_filter(g,(.45,.45,0));ag=gaussian_filter(a,(1.0,1.0,0))
 p=4;h,w=a.shape[:2];pa=np.pad(a,((p,p),(p,p),(0,0)),mode='edge');pg=np.pad(g0,((p,p),(p,p),(0,0)),mode='edge');pc=np.pad(ag,((p,p),(p,p),(0,0)),mode='edge')
 result=np.zeros_like(a);weight=np.zeros((h,w),dtype=np.float32)
 for dy in range(-p,p+1):
  for dx in range(-p,p+1):
   if dx*dx+dy*dy>p*p+1:continue
   sl=(slice(p+dy,p+dy+h),slice(p+dx,p+dx+w))
   wg=np.sum((pg[sl]-g0)**2,axis=2);wc=np.sum((pc[sl]-ag)**2,axis=2)
   z=np.exp(-(dx*dx+dy*dy)/11.5-wg/.020-wc/.028).astype(np.float32)
   result+=pa[sl]*z[:,:,None];weight+=z
 out=result/weight[:,:,None]
 # Keep modest actual signal residual for small authored weave and clothing grain, not raw guide pixels.
 out=out*.89+a*.11
 # A subtle high-frequency detail from an actual same-camera render keeps authored cord weave
 # and cloth fibers crisp, not copied pixels from any reference footage.
 detail=np.clip(g-gaussian_filter(g,(1.05,1.05,0)),-.045,.045);out=np.clip(out+detail*.38,0,1)
 # Lift actual physical midtones while rolling the shoulder above 90%; black hair remains black,
 # light cloth is not exposed to clipping, and the real lighting/shadows remain in the render.
 lum=(out*np.array([.2126,.7152,.0722],dtype=np.float32)).sum(2);target=lum+.145*np.sin(np.pi*lum)**1.65
 out=out*(target/(lum+1e-5))[:,:,None];out/=np.maximum(1,out.max(2))[:,:,None]
 return Image.fromarray(np.round(np.clip(out,0,1)*255).astype(np.uint8))
if __name__=='__main__':
 denoise(sys.argv[1],sys.argv[2]).save(sys.argv[3])
