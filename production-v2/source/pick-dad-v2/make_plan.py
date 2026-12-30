"""V2 edit decisions. Native 60Hz source sampling; 30Hz output, separate camera takes."""
import json,sys,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent
BASE=D.parent/'hydrated'/'production-assets'/'source'
# Each public-safe Blender source stays unaltered. Base motion uses pinned original roles.
# Delta: adjust acting, camera and scene timing inside a take, never interpolate across cuts.
files=[
 ('S01_M_SON','pick-dad','S01_01'),('S01_I_queue','pick-dad','S01_02'),('S01_G_SON','pick-dad','S01_03'),
 ('S02_G_walk','pick-dad','S02_04'),('S02_E_SON','pick-dad','S02_05'),('S02_B_clock','pick-dad','S02_06'),('S02_K_SON','pick-dad','S02_07'),
 ('S03_D2_walk','pick-dad','S03_08'),('S03_E_boast','pick-dad','S03_09'),('S03_remainder_SON','pick-dad','S03_10'),
 ('S04_H2_court','pick-dad-scene04','S04_COURT_H2'),('S04_forest_photo','pick-dad-scene04','S04_FOREST'),('S05_H4b','pick-dad-scene05','S05_H4b'),
 ('S06_court_F','pick-dad-scene06','S06_COURT_F'),('S06_field_G','pick-dad-scene06','S06_FIELD_G'),
 ('S07_court_F','pick-dad-scene07','S07_COURT_F'),('S07_classroom_after_QA','pick-dad-scene07','S07_CLASSROOM_R2'),
 ('S07_payoff_D','pick-dad-scene07','S07_PAYOFF_D'),('S07_flash_after_QA','pick-dad-scene07','S07_FLASH_R2')]
offsets=[0,93,142,227,338,383,423,462,506,623,764,906,1180,1487,1626,1790,2017,2177,2256]
# Narrative expansion by source-native range (inclusive), additional new output pictures.
extra=[(18,57,18),(165,208,11),(265,319,23),(385,420,25),(534,579,32),(903,939,15),(1057,1118,30),
 (1340,1380,21),(1393,1430,15),(1652,1718,25),(1750,1770,12),(1970,2005,19),(2138,2167,13),(2212,2252,48)]
# Original short wording, new sentence-level closed captions; boundaries refer to local reference
# motion/meaning positions, then map to the true V2 editorial timeline.
sub=[
 (0,58,"MOM: Pick your new dad."),
 (62,89,"Wait. MY new dad?"),
 (96,140,"Six men showed up."),
 (155,205,"I made myself the judge."),
 (246,320,"#1: Fastest man alive."),
 (343,382,"Then why are you late?"),
 (383,422,"10:20. Auditions began at 10."),
 (424,461,"NEXT."),
 (510,545,"#2: I turn invisible."),
 (552,618,"Can't see me now, can you?"),
 (630,681,"That's not invisibility."),
 (681,727,"That's a nap."),
 (733,762,"NEXT."),
 (800,866,"#3: Fought a bear. I won."),
 (877,905,"Look. I have proof."),
 (949,979,"That's a teddy bear."),
 (987,1044,"And it's missing an eye."),
 (1060,1119,"Pretty sure the bear won."),
 (1129,1179,"NEXT."),
 (1190,1244,"#4: I'm from the future."),
 (1250,1293,"In the future, I'm your dad."),
 (1306,1369,"So why do you have a Nokia?"),
 (1391,1443,"Nokia IS the future."),
 (1451,1486,"NEXT."),
 (1502,1550,"What can you do for me?"),
 (1569,1625,"#5: Give you ten brothers."),
 (1637,1731,"That's a whole football team."),
 (1743,1788,"MOM: NEXT."),
 (1810,1897,"#6… My principal?"),
 (1900,1955,"Pick me. Straight A's. Forever."),
 (1963,2067,"Even in the classes you skip."),
 (2074,2124,"Sir, your head is so shiny…"),
 (2159,2199,"Mom won't need a mirror."),
]
R=BASE.parent/'final-candidates'/'pick-dad-native1080-av-draft'/'recipes'/'native_source_even_frame_map.json'
j=json.loads(R.read_text())
jobs=[]
lookup=dict((s,(pkg,bl)) for s,pkg,bl in files)
lookupoff=dict(zip([x[0]for x in files],offsets))
for jo in j['actual_component_jobs']:
 k=jo['component']; pkg,bl=lookup[k]; p=BASE/pkg/'native'/f'{bl}.blend'
 jobs.append({'name':bl,'file':str(p.relative_to(BASE)), 'sha256':hashlib.file_digest(p.open('rb'),'sha256').hexdigest(),'spans':jo['source_native_ranges'],'offset':lookupoff[k],'photo':k=='S04_forest_photo'})
intervals=sorted((a,b,jj['name'])for jj in jobs for a,b in jj['spans'])
assert [x for a,b,_ in intervals for x in range(a,b+1)]==list(range(2268))
# Assign extension to a monotonic output clock. Force literal component boundaries.
d={k:0 for k in range(2268)}
for a,z,n in extra:
 for f in range(a,z+1): d[f]+=n/(z-a+1)
rows=[]
for a,z,name in intervals:
 job=next(x for x in jobs if x['name']==name)
 step=[0.]
 for f in range(a,z+1):step.append(step[-1]+.5+d[f])
 import numpy as np
 count=round(step[-1])
 for i in range(count):
  f=float(np.interp((i+.24)*step[-1]/count,step,list(range(a,z+2))))
  if f>z:f=float(z)
  rows.append({'out':len(rows),'src':round(f,5),'f':round(f-job['offset']+1,5),'name':name,'progress':round(i/max(1,count-1),5)})
assert len(rows)>=1390 and len(rows)<=1460,len(rows)
p={'name':'Pick Dad V2','fps':30,'width':1080,'height':1920,'frame_count':len(rows),'duration_s':len(rows)/30,'source_baseline':'528cd2dfec61b8ef20bd9cd8731ceacacb4be310','canonical_donor':'80a4d152e7f34c38513b5b0d8279552b41dc468f','jobs':jobs,'frames':rows,'captions_native_beats':sub,'added_span_frames':extra}
(D/'edit_plan.json').write_text(json.dumps(p,separators=(',',':'))+'\n')
print('frames/duration',p['frame_count'],p['duration_s'])
