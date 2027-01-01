"""Time an offline German Piper read to the locked 30 fps master; no sound synthesis for effects."""
from piper import PiperVoice
import hashlib,os,json,wave,subprocess as sp
from pathlib import Path
import numpy as np
from scipy.signal import resample_poly
import soundfile as sf
assert os.environ['GITHUB_ACTIONS']=='true'
root=Path(__file__).parent
voice=PiperVoice.load(Path(os.environ['MODEL_PATH']),use_cuda=False)
lines=[line.split('\t') for line in (root/'lines.tsv').read_text().splitlines()]
starts=[int(x[0]) for x in lines]+[1178]
cache=Path('speech-cache')
cache.mkdir(exist_ok=True)
identity=hashlib.sha256(Path(os.environ['MODEL_PATH']).read_bytes()+Path(os.environ['MODEL_PATH']+'.json').read_bytes()).hexdigest()
out=np.zeros(1180*1600,'f')
report=[]
for i,(_,role,text) in enumerate(lines):
    spoken=text.replace('Grüezi','Grüetzi').replace(' …','')
    take=cache/(hashlib.sha256((identity+spoken).encode()).hexdigest()+'.wav')
    if not take.exists():
        with wave.open(str(take),'wb') as w:voice.synthesize_wav(spoken,w)
    raw,hz=sf.read(take,dtype='float32')
    assert hz==22050 and raw.ndim==1
    bounds=np.flatnonzero(abs(raw)>.003)
    raw=raw[max(0,bounds[0]-500):bounds[-1]+900]
    a,b=starts[i]*1600,starts[i+1]*1600
    room=b-a-1000
    rate=round(hz*{'Lehrer':.947,'Schüler':1.045,'Klasse':1.065,'Rektor':.89,'Erzähler':1}[role])
    speed=max(.91,len(raw)/rate/(room/48000)*1.025)
    for attempt in range(4):
        buf=sp.check_output(['ffmpeg','-loglevel','error','-f','f32le','-ac','1','-ar',str(rate),'-i','-','-af',f'atempo={speed**.5},atempo={speed**.5},aresample=48000','-f','f32le','-'],input=raw.tobytes())
        x=np.frombuffer(buf,'f').copy()
        if len(x)<=room:break
        speed*=1.035*len(x)/room
    assert 4800<len(x)<=room and np.isfinite(x).all(),(i,len(x),room)
    x*=min(.14/np.sqrt(np.mean(x**2)),.80/np.max(abs(x)))
    x[:144]*=np.linspace(0,1,144);x[-240:]*=np.linspace(1,0,240)
    out[a:a+len(x)]=x
    report.append(dict(start=starts[i],end=starts[i+1],role=role,caption=text,tempo=round(speed,3),spoken_seconds=round(len(x)/48000,3)))
    print(i,report[-1],flush=True)
sf.write('de-ch.wav',out,48000,subtype='PCM_24')
Path('timing.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
