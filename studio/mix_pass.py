"""Place original foley and isolated reactions on the current picture clock."""
import json
from pathlib import Path
from hashlib import sha256
import numpy as np
import soundfile as sf
from library.audio import stems,S

def mix(ep,clock,edits,envelope,*,pov=False):
    bed,bank=stems()
    step=S//30
    n=step*clock.END
    cues=[]
    buses={k:np.zeros((n,2)) for k in ('effects','reactions')}
    prompt=[] if pov else [(clock.CLICK,'click_run',-14,0,29,0,1.5)]
    for f,clip,db,pan,duration,offset,rate in edits+prompt:
        start=f*step
        clip_path=Path('studio/foley')/ep/(clip+'.wav')
        source={}
        if clip_path.exists():
            data,sr=sf.read(clip_path)
            source=dict(source_episode=ep,source_sha256=sha256(clip_path.read_bytes()).hexdigest())
            track='effects'
        else:
            data,sr=bank[clip],S
            track='effects' if clip=='click_run' else 'reactions'
        if data.ndim>1:data=data.mean(axis=1)
        data=data[int(sr*offset):]
        x=np.interp(np.arange(0,len(data),rate*sr/S),np.arange(len(data)),data)
        size=min(duration*step,(clock.CLICK*step if not pov and f<clock.CLICK else n)-start)
        if clip=='click_run':assert size>=len(x)
        x=x[:size].copy()
        assert len(x)>64 and np.max(abs(x))>1e-5,(clip,offset)
        if clip!='click_run':
            fade=min(1100,len(x)//5)
            x[:36]*=np.linspace(0,1,36)
            x[-fade:]*=np.linspace(1,0,fade)
        level=np.sqrt(np.max(np.convolve(x[::12]**2,np.ones(172)/172,'same')))
        gain=min(10**(db/20)/max(level,.00002),.57/max(abs(x).max(),1e-5))
        buses[track][start:start+len(x)]+=(gain*x)[:,None]*np.sqrt([1-pan,1+pan])
        cues.append(dict(frame=f,clip=clip,pan=pan,track=track,target_db=db,speed=rate,offset=offset,samples=len(x),**source))
    # Keep the remaining picture silent on the music bus after the source ends.
    if len(bed)<n:
        bed=np.pad(bed,((0,n-len(bed)),(0,0)))
    music=bed[:n]*np.interp(np.arange(n)/step,*zip(*envelope))[:,None]
    combined=.88*np.tanh(music+buses['effects']+buses['reactions'])
    for k,v in dict(buses,music=music,mix=combined).items():sf.write('out/'+k+'.flac',v,S,subtype='PCM_24')
    def rms(x):return round(10*np.log10(np.mean(x*x)+1e-12),2)
    info=dict(music_start_frame=0,music_in=0,music_speed=.82,original_pitch=False,first_frame_dbfs=rms(music[:step]),
              peak=float(abs(combined).max()),cues=sorted(cues,key=lambda c:c['frame']),
              sections=[(i,rms(combined[i*step:(i+30)*step])) for i in range(0,clock.END,30)])
    Path('out/audio.json').write_text(json.dumps(info,indent=2))
