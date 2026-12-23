"""Stereo short-film mixer. Keep one bed, one complete rapid click take and separate buses."""
import json
from pathlib import Path
import numpy as np
import soundfile as sf
from library.audio import stems,S

def score(clock,events,levels):
    music,bank=stems()
    step=S//30
    n=clock.END*step
    buses={k:np.zeros((n,2)) for k in ('effects','reactions')}
    rng=np.random.default_rng(clock.END)
    cues=[]
    def event(frame,key,db=-18,pan=0,length=18,speed=1):
        start=frame*step
        assert 0<=start<n and -1<=pan<=1
        size=min(length*step,(clock.CLICK*step if frame<clock.CLICK else n)-start)
        t=np.arange(size)/S
        if key=='splat':
            x=(rng.normal(size=size)*.21+np.sin(62*(1-np.exp(-t*19))))*np.exp(-14*t)
        elif key=='whistle':
            x=np.sin(6.283*(420*t+1150*t*t-1000*t**3))*np.sin(np.pi*t/t[-1])**2
        elif key.startswith('drum'):
            hz=int(key[4:])
            x=(np.sin(2*np.pi*(hz*t+1.8*(1-np.exp(-t*56))))+.38*np.sin(2*np.pi*hz*1.54*t))*np.exp(-12*t)
            x+=rng.normal(size=size)*np.exp(-102*t)*.28
        elif key=='tin':
            x=sum(np.sin(2*np.pi*hz*t) for hz in (689,941,1543,2098,3115))*np.exp(-13*t)
        elif key=='hat':
            x=np.diff(rng.normal(size=size+1))*np.exp(-45*t)
        else:
            x=bank[key].copy()
            if x.ndim==2:x=x.mean(axis=1)
            if speed!=1:x=np.interp(np.arange(0,len(x),speed),np.arange(len(x)),x)
            if key=='click_run':assert size>=len(x)
            x=x[:size].copy()
        if key!='click_run':
            a=min(len(x)//4,1120)
            x[:48]*=np.linspace(0,1,48)
            x[-a:]*=np.linspace(1,0,a)
        rms=np.sqrt(np.max(np.convolve(x[::14]**2,np.ones(153)/153,'same')))
        g=min(10**(db/20)/max(rms,.00001),.54/max(abs(x).max(),.00001))
        track='reactions' if key.startswith('laugh') or key in ('sniff','panic','oh','wow','giggle','surprise','gasp','chuckle','relieved','sigh','final_laugh','whimper','inhale') else 'effects'
        buses[track][start:start+len(x)]+=g*x[:,None]*np.sqrt([1-pan,1+pan])
        cues.append(dict(frame=frame,clip=key,pan=pan,track=track,target_db=db,speed=speed,samples=len(x)))
    for e in events:event(*e)
    event(clock.CLICK,'click_run',-14,0,29,1.5)
    event(clock.REVEAL,'reveal',-15,0,36)
    event(clock.REVEAL,'bell_9',-18,0,20)
    bed=music[:n]*np.interp(np.arange(n)/step,*zip(*levels))[:,None]
    raw=bed+buses['effects']+buses['reactions']
    mix=.87*np.tanh(raw/.87)
    out=Path('out')
    def db(x):return round(10*np.log10(np.mean(x*x)+1e-12),2)
    for name,x in dict(buses,music=bed,mix=mix).items():sf.write(out/(name+'.flac'),x,S,subtype='PCM_24')
    data=dict(music_start_frame=0,music_in=0,music_speed=.82,original_pitch=False,first_frame_dbfs=db(bed[:step]),
              peak=float(abs(mix).max()),cues=sorted(cues,key=lambda c:c['frame']),
              sections=[(i,db(mix[i*step:(i+30)*step])) for i in range(0,clock.END,30)])
    (out/'audio.json').write_text(json.dumps(data,indent=2))
