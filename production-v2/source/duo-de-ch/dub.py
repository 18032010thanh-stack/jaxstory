"""Offline German speech over the approved V1 recording. No score or FX synthesis."""
from pathlib import Path
import hashlib,gzip,subprocess as sp,os,json,sys,wave,tarfile,io
from piper import PiperVoice
import numpy as np
import soundfile as sf
assert __debug__ and os.environ['GITHUB_ACTIONS']=='true'
ep=sys.argv[1]
sl=ep=='slipper'
end=1380 if sl else 1134
src=Path('v1/production-assets/source')/(ep+'-audio-original')
target=Path('voice')
target.mkdir()
def verified(data,digest):
    assert hashlib.sha256(data).hexdigest()==digest
    return data
if sl:
    group=json.loads((src/'TRANSPORT.json').read_text())['groups']['audio']
    archive=verified(b''.join(verified((src/p['path']).read_bytes(),p['sha256']) for p in group['parts']),group['archive']['sha256'])
    with tarfile.open(fileobj=io.BytesIO(sp.check_output(['zstd','-qdc','--long=27'],input=archive))) as tar:
        bed=verified(tar.extractfile('wav/Slipper_original_picture_sync_master.wav').read(),'4581eb795d37449bb96dce0d0ed4877bf38039f8f6c6646ad2b92ef2709cca81')
else:
    data=b''.join(p.read_bytes() for p in sorted((src/'transport').glob('PD_original_picture_sync_master.wav.gz.part*')))
    bed=verified(gzip.decompress(data),'2c366861cea312a4d142b7f65e7d3ba2160517d42d7c6eaebc1d08463e55016a')
back,hz=sf.read(io.BytesIO(bed),dtype='float32')
assert hz==48000 and back.shape==(end*1600,2)
model=Path(os.environ['MODEL_PATH'])
voice=PiperVoice.load(model,use_cuda=False)
cache=Path('takes')
cache.mkdir(exist_ok=True)
lines=[s.split('\t') for s in Path(__file__).with_name(ep+'.tsv').read_text().splitlines()]
starts=[int(s[0]) for s in lines]+[end]
assert starts==sorted(set(starts)) and starts[0] in (0,1)
mix=back*.36
report=[]
for i,(_,role,text) in enumerate(lines):
    assert 'ß' not in text and len(text)<55
    spoken=text.replace(' …','').replace('k. o.','K. O.').replace(' IST ',' ist ')
    key=cache/(hashlib.sha256(spoken.encode()).hexdigest()+'.wav')
    if not key.exists():
        with wave.open(str(key),'wb') as wf:voice.synthesize_wav(spoken,wf)
    x,hz=sf.read(key,dtype='float32')
    idx=np.flatnonzero(abs(x)>.003)
    x=x[max(0,idx[0]-440):idx[-1]+550]
    rate=round(hz*{'ich':1.06,'mama':1.09,'rotzlöffel':1.02,'mann':.96,'rektor':.91}[role])
    a,z=starts[i:i+2]
    room=(z-a)*1600-950
    speed=max(.95,len(x)/rate*48000/room*1.02)
    for _ in range(5):
        buf=sp.check_output(['ffmpeg','-v','error','-f','f32le','-ar',str(rate),'-ac','1','-i','-','-af',f'atempo={speed**.5},atempo={speed**.5},aresample=48000','-f','f32le','-'],input=x.tobytes())
        y=np.frombuffer(buf,'f').copy()
        if len(y)<=room:break
        speed*=len(y)/room*1.05
    assert 4500<len(y)<=room and np.isfinite(y).all(),(text,len(y),room)
    y*=min(.151/np.sqrt(np.mean(y*y)),.85/np.max(abs(y)))
    y[:160]*=np.linspace(0,1,160)
    y[-260:]*=np.linspace(1,0,260)
    mix[a*1600:a*1600+len(y)]+=y[:,None]
    report.append(dict(start=a,end=z,role=role,caption=text,tempo=round(speed,3),samples=len(y)))
mix*=min(1,.94/np.max(abs(mix)))
sf.write(target/'dub.wav',mix,48000,subtype='PCM_24')
(target/'timing.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print('Cues',len(report),'fastest',max(x['tempo'] for x in report))
