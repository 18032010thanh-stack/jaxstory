"""Offline Vietnamese speech and per-scene sync for the 30 fps master."""
from piper import PiperVoice
from pathlib import Path
import numpy as np
import imageio_ffmpeg as ff
import wave, subprocess, json, re
voice=PiperVoice.load('vi_VN-vais1000-medium.onnx')
sr=24000
lines=Path('diem/lines.txt').read_text().strip().splitlines()
assert len(lines)==52
def read(s):
    with wave.open('tmp.wav','wb') as f:
        voice.synthesize_wav(s.replace('Jax','Giắc').replace('Ben','Ben'),f)
    with wave.open('tmp.wav') as f:
        rate=f.getframerate()
        x=np.frombuffer(f.readframes(f.getnframes()),'<i2')
    a=np.where(np.abs(x)>110)[0]
    return x[max(0,a[0]-380):a[-1]+900],rate
parts=[]
for i,s in enumerate(lines,1):
    for j,d in enumerate(re.split(r'(?<=[.!?]) ',s)):
        x,rate=read(d)
        pitch={3:1.05,6:.91,8:.89,22:1.11,27:1.06,38:1.05,42:1.04,46:1.12,50:1.11,52:.95}.get(i,1) if j or i==38 else 1
        parts.append((i,d,x,rate,pitch))
total=sum(len(x)/rate for _,_,x,rate,_ in parts)
speed=total/164.
print('raw seconds',total,'tempo',speed,flush=True)
out=[]; sync=[]; frames=0
for k,(i,d,x,rate,pitch) in enumerate(parts):
    r=speed*(.89 if i in (37,38,39,41,42,49,50,52) else 1.01)/pitch
    y=subprocess.check_output([ff.get_ffmpeg_exe(),'-loglevel','error','-f','s16le','-ar',str(round(rate*pitch)),'-i','pipe:0','-af',f'atempo={r},acompressor=threshold=0.11:ratio=3:makeup=2','-ar',str(sr),'-f','f32le','pipe:1'],input=x.tobytes())
    y=np.frombuffer(y,'<f4').copy()
    y*=.78/max(abs(y))
    y[-180:]*=np.linspace(1,0,180)
    if len(sync)<i:sync.append(dict(start=frames,lines=[]))
    sync[-1]['lines'].append([frames,frames+len(y)/800,d])
    pause=2 if k+1<len(parts) and parts[k+1][0]==i else 4
    if i in (30,39,42,49,50,52):pause+=5
    n=int(np.ceil(len(y)/800))+pause
    frames+=n
    sync[-1]['end']=frames
    out.append(np.pad(y,(0,n*800-len(y))))
track=np.concatenate(out)
rng=np.random.default_rng(9)
def fx(f,hz,noise=.1,vol=.09,decay=26):
    t=np.arange(min(10000,len(track)-f*800))/sr
    track[f*800:f*800+len(t)]+=vol*np.exp(-t*decay)*(noise*rng.normal(size=len(t))+(1-noise)*(np.sin(t*6.283*hz)+.43*np.sin(t*6.283*hz*2.37)))
for i,c in enumerate(sync,1):
    f=c['start'];g=c['lines'][-1][0]
    if i in (1,2,4,7,11,14,24,30,39,40,45,46,50):fx(g,1180,.04,.17,12)
    if i in (3,8,10,21,33,43,49,52):fx(g,125,.02,.24,14)
    if i in (1,2,5,7,12,13,14,18,23,24,25,29,30,37,39,40,43,44,46,48,50,51):fx(f+6,420,.89,.05)
    if i in (6,9,10,21,35,45):
        for j in range(3):fx(f+4+j*8,1610-j*210,.17,.09,18)
    if i in (15,16,23,28,31,48,49):
        for a in range(f+1,c['end']-1,10):fx(a,97,.38,.11,31)
    if i in (17,51):fx(g+7,2240,.7,.12,50)
Path('sound').mkdir(exist_ok=True)
Path('sound/cues.json').write_text(json.dumps(sync,ensure_ascii=False))
with wave.open('sound/mix.wav','wb') as w:
    w.setparams((1,2,sr,0,'NONE',''))
    w.writeframes((np.tanh(track*1.55)*32000).astype('<i2').tobytes())
print(frames,frames/30)
