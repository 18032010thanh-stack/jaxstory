"""Interleave original dialogue with approved V2 production sound, in whole frames."""
from pathlib import Path
import json,wave
import numpy as np

root=Path('sound')
def read(name):
    with wave.open(str(root/name)) as w:
        assert (w.getnchannels(),w.getframerate(),w.getsampwidth())==(1,24000,2)
        return np.frombuffer(w.readframes(w.getnframes()),'<i2')
def build():
    A=json.loads((root/'cues.json').read_text())
    B=json.loads((root/'times.json').read_text())
    orig=read('mix.wav')
    data=[]; idx=0; cues=[]
    for i,c in enumerate(A,1):
        if i in (3,10,25):continue
        if i in (2,9,24):
            j=(2,9,24).index(i)
            length,rows=B[j]
            samples=read(str(j)+'.wav')
            assert len(samples)==length*800
            data.append(samples)
            for a,b in [(0,rows[2][0]),(rows[2][0],length)]:
                cues.append(dict(start=idx+a,end=idx+b,lines=[[idx+s,idx+e,text] for s,e,pitch,text in rows if a<=s<b]))
            idx+=length
        else:
            start,end=c['start'],c['end']-2-int(i in (12,15))
            assert end>=c['lines'][-1][1]
            rows=[[s-start+idx,e-start+idx,text] for s,e,text in c['lines']]
            data.append(orig[start*800:end*800])
            cues.append(dict(start=idx,end=idx+end-start,lines=rows))
            idx+=end-start
    assert len(cues)==52 and all(cues[i]['start']==cues[i-1]['end'] for i in range(1,52))
    assert 5250<=idx<5400
    with wave.open('sound/master.wav','wb') as w:
        w.setparams((1,2,24000,0,'NONE',''))
        w.writeframes(np.concatenate(data).tobytes())
    Path('sound/edit.json').write_text(json.dumps(cues,ensure_ascii=False))
    print('Frames:',idx)
if __name__=='__main__':build()
