from pathlib import Path
import numpy as np, subprocess as sp, wave, re, sys, zipfile, os
R=48000
track=np.zeros(R*10)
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
lines=Path('astra/pa10/intro.srt').read_text(encoding='utf-8-sig').strip().split('\n\n')
for j,cue in enumerate(lines):
    _,time,line=cue.split('\n',2)
    a,b=[float(v.split(':')[-1].replace(',','.')) for v in time.split(' --> ')]
    x=speak(line.replace('mic','mích').replace('…',','),j)
    if j==3:
        for q,p in enumerate([1.04,1.19,1.29,1.12,1.23]):
            place(a+.026*q,warp(x,p,.84+.007*q),.29)
    else:
        v=warp(x,.935 if j in (2,4,8) else 1.095,b-a-.042)
        if j in (2,4,8):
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
    bed=bed[:10*R].copy()
    bed[-12000:]*=np.linspace(1,0,12000)
    place(0,bed,.094)
def effect(t,pattern,dur,level,default):
    x=find(pattern,0)
    if x is None or len(x)>4*R:x=default
    place(t,x[:int(dur*R)],level)
u=np.arange(R)/R
noise=rng.normal(size=R)
effect(1.48,'bell|chime',.58,.14,np.sin(2*np.pi*1070*u)*np.exp(-7*u))
effect(3.38,'chair|scrape',.36,.10,np.convolve(noise,np.ones(35),'same')*np.exp(-8*u))
effect(5.40,'switch|click',.16,.31,noise*np.exp(-64*u))
effect(7.10,'static|crackl|sputter',.34,.22,noise*np.exp(-9*u))
place(9.31,noise*np.exp(-27*u),.055)
track*=.93/max(abs(track).max(),.01)
with wave.open('mix.wav','wb') as w:
    w.setparams((1,2,R,0,'NONE','NONE'))
    w.writeframes((track*32767).astype('<i2').tobytes())
