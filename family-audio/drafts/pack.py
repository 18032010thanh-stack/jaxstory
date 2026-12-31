import soundfile as sf,numpy as np
from pathlib import Path
out=Path('stems');out.mkdir(exist_ok=True)
tracks={}
for n in ['bass','drums','other','vocals']:
    x,r=sf.read('separated/htdemucs/input/'+n+'.wav')
    assert r==44100
    tracks[n]=x
tracks['bed']=tracks['bass']+tracks['drums']+tracks['other']
tracks['rhythm']=tracks['bass']+tracks['drums']
tracks['sides']=((tracks['bed'][:,0]-tracks['bed'][:,1])*.5)
for n,x in tracks.items():
    sf.write(out/(n+'.flac'),x/max(1,abs(x).max()*1.02),r,subtype='PCM_16')
