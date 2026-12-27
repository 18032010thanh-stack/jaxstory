"""A new 30-second stereo cue sheet. No audio from the reference movie."""
from pathlib import Path
import csv,subprocess as sp,numpy as np
from scipy.signal import resample_poly,butter,sosfilt
from scipy.io.wavfile import write
from functools import lru_cache
R=Path(__file__).resolve().parent;D=R/'takes';sr=48000
out=Path('out');out.mkdir(exist_ok=True)
@lru_cache(None)
def decode(p):
 return np.frombuffer(sp.check_output(['ffmpeg','-loglevel','error','-i',str(p),'-ar',str(sr),'-ac','1','-f','f32le','-']),dtype='f').astype(float)
def sec(t):
 h,m,s=t.replace(',','.').split(':');return int(h)*3600+int(m)*60+float(s)
def stamp(t):
 v=round(1000*t);return f'00:00:{v//1000:02},{v%1000:03}'
def add(x,at,level,pan=0):
 i=round(at*sr);x=x[:len(track)-i].copy();n=min(600,len(x)//4)
 x[:n]*=np.linspace(0,1,n);x[-n:]*=np.linspace(1,0,n)
 track[i:i+len(x)]+=x[:,None]*level*np.array([1-pan,1+pan])**.5
track=np.zeros((30*sr,2),float)
speech=decode(D/'English.mp3')
rows=list(csv.reader((D/'Timing.csv').open(encoding='utf-8-sig')))[1:]
lines=[]
def vo(scene,line,t,g=1,pan=0):
 _,s,e,actor,msg=[r for r in rows if int(r[0])==scene][line-1]
 x=speech[round((sec(s)-.028)*sr):round((sec(e)+.04)*sr)]
 v=x*.113/(np.mean(x*x)**.5+.0001)
 add(v,t,g,pan)
 lines.append((t,sec(e)-sec(s)+t,msg))
for n,start in enumerate([.08,1.54,3.43,5.86,8.13],1):vo(1,n,start,.87 if n==5 else 1)
vo(4,7,10.61);vo(4,10,15.51,1,-.09);vo(4,11,16.29,.8,.28)
vo(5,6,17.35);vo(5,7,19.53)
vo(14,2,21.62,.88);vo(14,7,23.13,.92);vo(14,9,26.08,.93);vo(14,10,28.32,.71)
with open(out/'Pilot-EN.srt','w') as f:
 for i,(t,end,msg) in enumerate(lines):f.write(f'{i+1}\n{stamp(t)} --> {stamp(end)}\n{msg}\n\n')
def fx(name,t,amp,rate=1,pan=0):
 x=decode(R/'foley'/(name+'.wav'))
 if rate!=1:x=resample_poly(x,100,round(100*rate))
 add(x/(abs(x).max()+1e-6),t,amp,pan)
def sweep(t,d,f0,f1,v,pan=0):
 x=np.arange(int(d*sr))/sr
 add(np.sin(2*np.pi*(f0*x+(f1-f0)*x*x/(2*d)))*np.sin(np.pi*x/d)**1.25,t,v,pan)
def dust(t,d,v,low,high,pan=0):
 x=np.random.default_rng(round(t*sr)).normal(size=int(sr*d))
 x=sosfilt(butter(3,[low,high],btype='bandpass',fs=sr,output='sos'),x)
 add(x/(abs(x).max()+.0001)*np.hanning(len(x)),t,v,pan)
dust(0,9.85,.009,550,3600)
fx('bird',.02,.054,1.06,-.36);fx('bird',3.02,.046,.94,.45)
fx('swish',.84,.2,1.53,.26);fx('body',1.21,.34,1.26);fx('touch',1.28,.25,1.34,-.16)
sweep(1.25,.24,420,155,.12,-.27)
fx('cloth',3.22,.1,1.54);fx('touch',4.91,.11,1.45)
fx('scarf',5.36,.09);fx('turf',6.05,.105,1.2);fx('whip',6.36,.08,.82)
fx('chasm',6.81,.067,.9);sweep(6.86,.68,124,40,.205)
fx('heart',7.41,.175,.8);fx('heart',8.76,.125,.7)
fx('swish',9.75,.22,1.32)
for i in range(4):
 fx('lock',10.08+i*.109,.23,.87+.12*i,(-1)**i*.54)
fx('engine',10.13,.185,.67);fx('engine',11.96,.2,.7)
for t,p in [(10.64,-.33),(11.57,.38),(12.45,-.25)]:
 fx('drag',t,.162,1.16,p);fx('turf',t,.118,.97,p)
 fx('body',t+.47,.29,.83,p);sweep(t+.45,.26,125,42,.185)
fx('pull',12.59,.27,.64,-.4);fx('stretch',12.86,.158,1.26);fx('whip',13.38,.34,1.27,-.25)
fx('impact',13.68,.51,.74,-.31);sweep(13.63,.35,148,42,.29,-.22)
fx('collision',13.76,.34,1.15,-.24);fx('rattle',13.91,.175,1.68)
for i in range(7):fx('drop',13.78+.062*i,.144-i*.012,1.44-i*.09,(-1)**i*.45)
fx('bird',14.42,.034,1.19,.61);fx('scarf',15.49,.092,1.27)
fx('lock',17.015,.36,.81);fx('stretch',17.36,.247,.93);fx('arm',17.95,.17,.88,.35)
fx('release',18.46,.405,.81);fx('rip',18.5,.395,.95);fx('swish',18.72,.33,.68,.56)
sweep(18.52,.38,265,55,.27);fx('clink',18.63,.134,1.63)
for i in range(2):
 sweep(19.28+.172*i,.135,980,910,.05,.64);sweep(19.28+.172*i,.135,1320,1280,.026,.64)
dust(20.88,2.4,.117,80,300)
for j in range(5):
 fx('release',21.14+j*.099,.128-j*.016,1.45-.12*j,(-1)**j*.52)
dust(21.04,.83,.16,63,432);sweep(21.16,.85,105,42,.15)
fx('cloth',23.32,.108,.77,-.16);fx('scarf',24.83,.095,.69,.3);dust(25.45,.49,.082,145,690)
fx('cloth',26.6,.067,.77)
dust(23.24,5.76,.018,155,760);dust(27.6,.57,.022,680,2200)
track=np.tanh(track*1.6)*.915
write(out/'mix.wav',sr,(track*32767).astype('int16'))
