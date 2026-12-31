from light import *
from pathlib import Path
import json,os
assert os.environ['GITHUB_ACTIONS']=='true'
cv.setNumThreads(1)
out=Path('proofs');out.mkdir(exist_ok=True)
src=cv.VideoCapture('teacher-comparison/TEACHER-Goc-V1-V2.mp4')
ids=[0,19,42,58,76,90,108,118,390,412,461,611,646,968,991,1004,1020,1048,1065]
table={}
for idx in ids:
 src.set(cv.CAP_PROP_POS_FRAMES,idx)
 ok,frame=src.read();assert ok
 ref=frame[90:1178,20:632];prev=frame[90:1178,1288:1900]
 n,start=(1,0) if idx<120 else (5,496) if 496<=idx<695 else (8,949) if idx>=949 else (0,0)
 if n:
  cap=cv.VideoCapture(f'scenes/{n:02}-AV.mp4')
  cap.set(cv.CAP_PROP_POS_FRAMES,idx-start)
  ok,prev=cap.read();assert ok
  cap.release()
 samples=[ref,prev,light(prev,16),light(prev,28),light(prev,40)]
 table[idx]=[score(p) for p in samples]
 row=np.hstack([cv.resize(p,(180,320),interpolation=cv.INTER_AREA) for p in samples])
 cv.putText(row,str(idx),(3,310),0,.58,(50,240,230),2,cv.LINE_AA)
 if idx in [0,19,90,108,390,1020,1065]:cv.imwrite(str(out/f'{idx}.jpg'),row,[cv.IMWRITE_JPEG_QUALITY,94])
(out/'meters.json').write_text(json.dumps(table))
