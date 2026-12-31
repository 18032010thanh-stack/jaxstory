from pathlib import Path
import numpy as np, subprocess as sp, wave, re, sys, zipfile, os
R=48000
track=np.zeros(R*50)
rng=np.random.default_rng(321)
def run(*args,**kw):return sp.check_output(list(map(str,args)),**kw)
def decode(path):
    return np.frombuffer(run('ffmpeg','-v','error','-i',path,'-ar',R,'-ac',1,'-f','f32le','-'),dtype='<f4').astype(float)
def place(t,x,level):
    i=int(round(R*t))
    x=x[:len(track)-i].copy()
    if len(x)<2:return
    h=min(len(x)//2,300)
    x[:h]*=np.linspace(0,1,h)
    x[-h:]*=np.linspace(1,0,h)
    track[i:i+len(x)]+=x*level/max(abs(x).max(),.0001)
def speak(line,j):
    p=Path(f'line{j}.wav')
    try:
        run('voice/bin/python','-m','piper','-m','vi_VN-vais1000-medium.onnx','-f',p,input=(line+'\n').encode())
        x=decode(p)
        assert len(x)>10000
    except Exception:
        print('Using offline vi fallback',j)
        run('espeak-ng','-v','vi','-s','162','-w',p,line)
        x=decode(p)
    idx=np.flatnonzero(abs(x)>.011)
    return x[max(0,idx[0]-700):idx[-1]+1200]
def warp(x,pitch,duration):
    speed=max(.84,len(x)/(R*duration*pitch))
    raw=run('ffmpeg','-v','error','-f','f32le','-ar',R,'-ac',1,'-i','-','-af',f'asetrate={int(R*pitch)},aresample=48000,atempo={speed:.6f},highpass=f=90,acompressor=threshold=0.1:ratio=3:attack=5:release=70','-f','f32le','-',input=x.astype('<f4').tobytes())
    return np.frombuffer(raw,'<f4')[:int(duration*R)]
lines=Path('astra/pa10/Teacher50.srt').read_text(encoding='utf-8-sig').strip().split('\n\n')
for j,cue in enumerate(lines):
    if j<9:continue
    _,time,line=cue.split('\n',2)
    a,b=[float(v.split(':')[-1].replace(',','.')) for v in time.split(' --> ')]
    line=line.replace('\n',' ').replace('DAVIS','Đây vít').replace('link','linh').replace('“','').replace('”','')
    x=speak(line.replace('mic','mích').replace('…',','),j)
    if j==21:
        for q,p in enumerate([1.04,1.19,1.29,1.12,1.23]):
            place(a+.026*q,warp(x,p,1.18+.018*q),.29)
    else:
        pitch=.84 if j>=24 else (.935 if j in (11,12,19,23) else (1.21 if j==17 else 1.095))
        v=warp(x,pitch,b-a-.065)
        if j in (11,12,19,25):
            lo=np.convolve(v,np.ones(12)/12,'same')
            v=.45*v+.55*lo
            place(a+.064,v,.065)
        place(a+.012,v,.71)
assets=Path('sounds')
with zipfile.ZipFile(next(assets.glob('*.zip'))) as z:z.extractall(assets)
wavs=[p for p in assets.rglob('*') if p.suffix.lower()=='.wav' and not p.name.startswith('.')]
def find(pattern,duration):
    for p in sorted(wavs,key=lambda p:('teacher' not in str(p).lower(),len(p.name))):
        if re.search(pattern,p.stem.lower()) and p.stat().st_size>duration*90000:
            v=decode(p)
            if len(v)>=duration*R:return v
bed=find('teacher|davis',10)
if bed is not None:
    loop=bed.copy()
    for k in range(10,50):
        at=k*R
        ix=at%len(loop)
        track[at:at+R]+=np.take(loop,np.arange(ix,ix+R),mode='wrap')*.078/max(.001,abs(loop).max())
    track[10*R:10*R+12000]-=np.take(loop,np.arange(10*R,10*R+12000),mode="wrap")*.078/max(.001,abs(loop).max())*np.linspace(1,0,12000)
def effect(t,pattern,dur,level,default):
    x=find(pattern,0)
    if x is None or len(x)>4*R:x=default
    place(t,x[:int(dur*R)],level)
u=np.arange(R)/R
noise=rng.normal(size=R)
for t in (11.71,20.21,20.87,27.8,41.69):
    effect(t,'paper|page|rustle',.42,.11,noise*np.sin(32*u)**2*np.exp(-9*u))
for t in (28.1,28.46,28.8,29.3,29.72):
    place(t,noise*np.sin(42*u)**2*np.exp(-14*u),.086)
for t in (40.94,41.38):
    effect(t,'footstep|shoe|walk',.28,.12,np.convolve(noise,np.ones(65),'same')*np.exp(-19*u))
effect(42.4,'click|snap',.12,.14,noise*np.exp(-55*u))
effect(38.22,'chair|scrape',.36,.08,noise*np.exp(-11*u))
place(49.84,noise[:6500]*np.exp(-48*u[:6500]),.15)
track[-3500:]*=np.linspace(1,0,3500)
track*=.93/max(abs(track).max(),.01)
intro=decode('approved/Teacher.mp4')
assert len(intro)>=480000
track[:480000]=intro[:480000]
with wave.open('mix.wav','wb') as w:
    w.setparams((1,2,R,0,'NONE','NONE'))
    w.writeframes((track*32767).astype('<i2').tobytes())
