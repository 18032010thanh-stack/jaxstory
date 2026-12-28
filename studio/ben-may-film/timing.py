"""Bến Mây picture conform. Run in jax_donut with PYTHONPATH=."""
from bisect import bisect_right
from pathlib import Path
import json
from locks3 import START, EXTRA, V2
from environment_plan import EDITS
from episode52 import FRAMES


FPS = 30
TOTAL = 5370
# Original acting beats to land on the second line, in storyboard coordinates.
BEATS = {1:73,2:183,3:234,4:433,5:614,6:713,7:855,8:999,
         9:1125,10:1188,11:1357,12:1440,13:1511,14:1711,15:1858,16:1973,
         17:2108,18:2273,19:2413,20:2624,21:2710,22:2788,23:2842,24:2922,
         25:3051,27:3223,28:3319,29:3357,30:3447,31:3592,32:3672,33:3723,
         34:3830,35:3981,36:4040,37:4127,39:4300,40:4403,41:4471,42:4540,
         43:4630,44:4748,45:4833,46:4947,47:5020,48:5078,49:5124,50:5169,
         51:5272,52:5316}
# Include camera changes inside the V1 helpers as well as the locked cuts.
def threshold(a,b,u):
    return a+(b-a)*u

def boundaries():
    cuts=set(START+EXTRA+EDITS+[621]) - {1511,3000}
    cuts.update(111+n*236/257 for n in (44,78,134,176,197,219))
    cuts.update(2857+n*90/111 for n in (22,46,79))
    for i,events in {5:[.6],11:[.56,.72],12:[.51],13:[.21,.55],14:[.33,.72],
                     15:[.5],17:[.46],20:[.62],21:[.55],22:[.52],23:[.52],
                     26:[.61],27:[.33],28:[.72],32:[.45],35:[.5],37:[.51],
                     43:[.46,.76],45:[.36],47:[.57],51:[.54]}.items():
        cuts.update(threshold(START[i-1],START[i],u) for u in events)
    return sorted(cuts)

def build():
    timeline=[]
    scenes=[]
    for i,entry in enumerate(V2,1):
        a,b=START[i-1:i+1]
        left,right=entry['start'],entry['end']
        assert len(timeline)==left and 1<=len(entry['lines'])<=2
        keys=[(left,a)]
        if i in BEATS:
            keys.append((round(entry['lines'][1][0]),BEATS[i]))
        keys.append((right,b))
        for (start,x),(end,y) in zip(keys,keys[1:]):
            assert start<end and x<y
            timeline.extend(x+(y-x)*(f-start)/(end-start) for f in range(start,end))
        scenes.append(dict(scene=i,start=left,end=right,anchors=keys,lines=entry['lines'],
                           approved=FRAMES[i-1]))
    assert len(timeline)==TOTAL and all(x<y for x,y in zip(timeline,timeline[1:]))
    from bisect import bisect_left
    cuts=sorted({bisect_left(timeline,t) for t in boundaries()})
    shots=[]
    for i,(a,b) in enumerate(zip(cuts,cuts[1:]),1):
        scene=bisect_right(START,timeline[a])
        assert scene==bisect_right(START,timeline[b-1])
        shots.append(dict(id=i,scene=scene,start=a,end=b,frames=[a,(a+b)//2,b-1]))
    assert cuts[0]==0 and cuts[-1]==TOTAL and {s['start'] for s in scenes}<=set(cuts)
    return timeline,dict(fps=FPS,frames=TOTAL,scenes=scenes,shots=shots)

TIMES,PLAN=build()
SAMPLES={f for s in PLAN['shots'] for f in s['frames']}
SAMPLES.update(round(k*FPS/4) for k in range(12))
SAMPLES.update(round(t) for r in V2 for t,_,_ in r['lines'])
SAMPLES.update(min(range(TOTAL),key=lambda j:abs(TIMES[j]-p)) for p in FRAMES)
if __name__=='__main__':
    import hashlib
    base=Path('../studio/ben-may-52')
    for shot,scene in zip(json.loads((base/'shots.json').read_text()),PLAN['scenes'],strict=True):
        assert shot['scene']==scene['scene'] and shot['frame']==scene['approved']
        assert shot['lines']==[line[2] for line in scene['lines']]
        assert hashlib.sha256((base/shot['file']).read_bytes()).hexdigest()==shot['sha256']
    print(len(PLAN['shots']),'shots',len(SAMPLES),'samples')
    print('short ranges',[(r['id'],r['start'],r['end']) for r in PLAN['shots'] if r['end']-r['start']<3])
    Path('picture-plan.json').write_text(json.dumps(PLAN,ensure_ascii=False,indent=1)+'\n')
