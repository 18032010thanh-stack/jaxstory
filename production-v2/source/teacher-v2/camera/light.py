import cv2 as cv,numpy as np
from functools import lru_cache
@lru_cache(None)
def curve(level):
    x=np.arange(256,dtype=np.float32)/255.
    # Smooth toe, peak lift at midgray, avoid white clipping.
    return np.uint8(np.rint(255*x+level*(4*x*(1-x))**1.35).clip(0,255))
def light(im,level):
    return cv.LUT(im,curve(level)) if level else im
def score(im):
    g=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
    h,w=g.shape
    roi=g[int(.21*h):int(.75*h),int(.08*w):int(.92*w)]
    return [round(float(x),2) for x in (g.mean(),roi.mean(),*np.percentile(roi,[10,50,90]),100*(g>=250).mean())]
