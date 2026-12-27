"""Interleave original dialogue with approved V2 production sound, in whole frames."""
from pathlib import Path
import json,wave
import numpy as np

root=Path('sound')
def read(name):
    with wave.open(str(root/name)) as w:
        assert (w.getnchannels(),w.getframerate(),w.getsampwidth())==(1,24000,2)
        return np.frombuffer(w.readframes(w.getnframes()),'<i2')
def ambience(i,track,dialogue):
    # Quiet local sound beds plus short prop sounds. Leave the reveal unscored.
    rng=np.random.default_rng(301+i)
    n=len(track)
    env=np.zeros(n)
    def add(pos,secs,fx,gain):
        a=int(n*pos);size=min(int(24000*secs),n-a)
        if size<3:return
        t=np.arange(size)/24000
        white=rng.normal(size=size)
        noise=np.convolve(white,np.ones(14)/4,mode='same')
        fade=np.minimum(1,np.minimum(t,t[-1]-t)*40)
        if fx=='street':y=noise*(.7+.18*np.sin(7*t))
        elif fx=='paper':y=noise*(.5+.5*np.sin(53*t))**2
        elif fx=='rub':y=white*np.sin(28*t)**4
        elif fx=='crowd':y=noise*np.sin(11*t)**2
        elif fx=='water':y=noise*(.5+.22*np.sin(223*t))
        elif fx=='bite':y=white*np.exp(-23*t)*(.75+.25*np.cos(185*t))
        elif fx=='step':y=(.56*noise+np.sin(2*np.pi*(120-120*t)*t))*np.exp(-27*t)
        elif fx=='shutter':y=noise*(np.exp(-120*abs(t-.04))+.8*np.exp(-130*abs(t-.12)))
        elif fx=='duck':y=np.sin(6.28*(560*t+7*np.sin(11*t)))*(.56+.23*np.sin(29*t))*np.sin(t*np.pi/secs)
        elif fx=='chair':y=(.35*noise+np.sin(6.28*(225*t+4*np.sin(17*t))))*np.sin(3.14*t/secs)
        elif fx=='tap':y=(np.sin(t*9366)+.42*np.sin(t*16100))*np.exp(-22*t)
        env[a:a+size]+=y*fade*gain
    if i in (1,4,11,12,15,16,17,18,19,27,28,29,31,48,49,50,51,52):
        add(0,n/24000,'street',.008)
    if i in (4,6,8,14,18,32,51):add(0,n/24000,'crowd',.014)
    if i in (13,32,44):add(.02,.86,'rub',.018)
    if i in (4,18,46,48,49,50):
        for t in np.arange(.08,.9,6900/n):add(t,.12,'step',.073)
    if i in (5,7,11,14,22,23,27,29,30,34,37,39,40,43,46,50,52):add(.43,.32,'paper',.036)
    if i in (6,19,21,35,45):add(.54,.2,'tap',.12)
    if i in (17,51):add(.79,.18,'shutter',.14)
    if i in (16,21):add(.74,.24,'bite',.055)
    if i in (28,52):add(.84,.27,'duck',.056)
    if i==26:add(.08,n/24000*.82,'water',.023)
    if i==33:add(.26,.21,'chair',.024)
    return np.clip(track.astype(float)+env*32767,-32300,32300).astype('<i2')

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
            data.append(ambience(i,orig[start*800:end*800],rows))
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
