"""Compare matching frame ordinals from the owner-approved picture with the new export."""
import cv2 as cv,numpy as np
import json
from pathlib import Path
import subprocess as sp
from collections import Counter
from itertools import groupby
cv.setNumThreads(1)
out=Path('delivery')
old=cv.VideoCapture('production-v2/delivery/teacher39-family/TEACHER-JaxFamily-39.mp4')
new=cv.VideoCapture(str(out/'TEACHER-39-DE-CH.mp4'))
assert old.isOpened() and new.isOpened()
def grain(a,b):
    # Avoid text, black bars and object edges in BOTH versions. Measure grayscale
    # high frequency residual in matched smooth regions, in 8-bit luma levels.
    data=[];select=[]
    for x in (a,b):
        x=cv.cvtColor(x[490:1730,64:-64],cv.COLOR_BGR2GRAY)
        y=cv.GaussianBlur(x,(15,15),3.)
        edges=cv.morphologyEx(y,cv.MORPH_GRADIENT,np.ones((7,7),'uint8'))
        select.append((edges<=5)&(y>22)&(y<240))
        data.append(cv.absdiff(x,cv.GaussianBlur(x,(5,5),1.1)))
    m=select[0]&select[1]
    assert m.sum()>5000
    return [round(float(np.sqrt(np.mean(np.minimum(d[m],24).astype('f')**2))),4) for d in data]
scores={};motion=[];last=None;views=[];proof=[]
for i in range(1180):
    ok,b=new.read();assert ok
    if i<=1030:assert old.grab()
    if 55<=i<120 or 336<=i<=371 or 1000<=i<=1029:
        ok,a=old.retrieve();assert ok
        scores[i]=grain(a,b)
        if i in (60,90,340,1007):
            views.append(np.hstack([cv.resize(x,(270,480),interpolation=cv.INTER_AREA) for x in (a,b)]))
            if i==60:
                cv.imwrite(str(out/'02s-100pct.png'),np.hstack([x[520:1190,230:850] for x in (a,b)]))
    if i in (0,60,125,173,193,301,390,539,665,811,914,1130):
        proof.append(cv.resize(b,(270,480),interpolation=cv.INTER_AREA))
    x=cv.resize(cv.cvtColor(b[490:1380],cv.COLOR_BGR2GRAY),(216,178),interpolation=cv.INTER_AREA)
    if last is not None:motion.append(float(cv.absdiff(x,last).mean()))
    last=x
assert not new.grab()
new.release();old.release()
cv.imwrite(str(out/'Bildrauschen.jpg'),np.vstack(views),[cv.IMWRITE_JPEG_QUALITY,95])
cv.imwrite(str(out/'Kontaktbogen-DE-CH.jpg'),np.vstack([np.hstack(proof[i:i+4]) for i in range(0,len(proof),4)]),[cv.IMWRITE_JPEG_QUALITY,95])
holds=[];i=1
for still,run in groupby(motion,key=lambda v:v<.025):
    n=len(list(run))
    if still and n>=8:holds.append([i-1,i+n-1])
    i+=n
ranges=[[55,120],[336,372],[1000,1030]]
windows=[np.mean([scores[i] for i in range(a,b)],axis=0).round(4).tolist() for a,b in ranges]
pcm=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(out/'TEACHER-39-DE-CH.mp4'),'-vn','-ac','2','-ar','48000','-f','f32le','-']),'f').reshape(-1,2)[:1180*1600]
assert len(pcm)==1180*1600 and np.isfinite(pcm).all()
peaks=float(np.abs(pcm).max())
timing=json.loads(Path('voiced/timing.json').read_text())
rms=[float(np.sqrt(np.mean(pcm[r['start']*1600:r['end']*1600]**2))) for r in timing]
metrics=dict(frame60=scores[60],ranges=ranges,old_new_flat_residual_rms=windows,static_regions_for_review=holds,
             samples=len(pcm),peak=peaks,min_cue_rms=min(rms),voice_cues=len(timing),fastest_tempo=max(c['tempo'] for c in timing),raw=scores)
(out/'qa-de-ch.json').write_text(json.dumps(metrics,indent=2))
print({k:v for k,v in metrics.items() if k!='raw'})
assert min(rms)>.003 and peaks<1.025 and len(timing)==38
assert windows[0][1]<windows[0][0] and scores[60][1]<scores[60][0],metrics['frame60']
