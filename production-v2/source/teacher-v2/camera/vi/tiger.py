"""Local extraction of supplied recordings. No signal generators, TTS or external audio."""
import hashlib, json, subprocess as sp, urllib.request, shutil, os, uuid, time
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy import fft,signal
import onnxruntime as ort
TIGER=('audiojs/tiger-dnr','65072a210374cac07ea2ac30a85a4a0b7c71a652','2189859ac7e89cf4d9d284c6f393e737aaa2b3233ed7ee424ad622012bce7bca')
RATE=44100
STEMS=('dialogue','music','effects')
def digest(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,x):
    p=Path(p);p.parent.mkdir(exist_ok=True,parents=True)
    t=p.with_name('.'+p.name+uuid.uuid4().hex)
    t.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n');t.replace(p)
def load(p):return json.loads(Path(p).read_text())
def model(root,name,spec):
    repo,rev,h=spec
    p=root/'models'/name;p.parent.mkdir(exist_ok=True,parents=True)
    if not p.exists():
        t=p.with_suffix('.download')
        with urllib.request.urlopen('https://huggingface.co/'+repo+'/resolve/'+rev+'/'+name,timeout=100) as src,t.open('wb') as f:shutil.copyfileobj(src,f)
        if digest(t)!=h:raise ValueError('Invalid model download '+name)
        t.replace(p)
    if digest(p)!=h:raise ValueError('Model checksum '+name)
    return p
def session(p):
    opt=ort.SessionOptions();opt.intra_op_num_threads=min(3,os.cpu_count() or 1);opt.inter_op_num_threads=1
    opt.log_severity_level=3
    return ort.InferenceSession(str(p),opt,providers=['CPUExecutionProvider'])
def separate(pcm,net,cache):
    # Centre inference with overlap. Allocate the original stereo side signal
    # by local source energy in each time-frequency bin, preserving stereo.
    cache.mkdir(exist_ok=True,parents=True)
    size=12*RATE;n=2048;hop=512
    win=signal.windows.hann(n,sym=False).astype('f')
    x=np.pad(pcm,((0,max(0,size-len(pcm))),(0,0)))
    count=max(1,int(np.ceil((len(x)-size)/(10*RATE)))+1)
    starts=np.linspace(0,len(x)-size,count,dtype=int)
    result=np.zeros((3,len(x),2),'f');weights=np.zeros(len(x),'f')
    den=np.zeros(size+n,'f')
    for j in range(1034):den[j*hop:j*hop+n]+=win**2
    def spec(a):
        buf=np.pad(a,1024,mode='reflect')
        return fft.rfft(np.lib.stride_tricks.sliding_window_view(buf,n)[::hop]*win).T
    for pos,i in enumerate(starts):
        path=cache/f'{i}.npy'
        if not path.exists() or not path.with_suffix('.json').exists() or digest(path)!=load(path.with_suffix('.json')):
            seg=x[i:i+size]
            z=spec(seg.mean(axis=1))
            side=spec((seg[:,0]-seg[:,1])*.5)
            data=np.stack([z.real,z.imag])[None].copy(order='C')
            raw=net.run(['stems_spec'],{'mix_spec':data})[0][0]
            mid=raw[::2]+1j*raw[1::2]
            power=np.abs(mid)**2+1e-9
            spread=side*power/power.sum(axis=0)
            yy=np.zeros((3,size+n,2),'f')
            for c,channel in enumerate([mid+spread,mid-spread]):
                blocks=fft.irfft(channel.transpose(0,2,1),n=n)*win
                for j in range(1034):yy[:,j*hop:j*hop+n,c]+=blocks[:,j]
            y=yy[:,1024:1024+size,:]/den[None,1024:1024+size,None]
            np.save(path,y);save(path.with_suffix('.json'),digest(path))
        weight=np.ones(size,'f')
        if pos:
            a=starts[pos-1]+size-i;weight[:a]=np.linspace(0,1,a)
        if pos+1<count:
            b=i+size-starts[pos+1];weight[-b:]=np.linspace(1,0,b)
        result[:,i:i+size]+=np.load(path)*weight[None,:,None]
        weights[i:i+size]+=weight
        print(f'TIGER {pos+1}/{count}',file=__import__('sys').stderr,flush=True)
    return result[:,:len(pcm)]/weights[None,:len(pcm),None]
