import wave,numpy as np
from math import ceil
FPS=24
sr=22050
rng=np.random.default_rng(17)
lines=open('story.txt').read().splitlines()
beats=[];clips=[]
def fx(x,at,hz,duration,gain,noise=0,slide=0):
 k=int(sr*at);t=np.arange(min(len(x)-k,int(sr*duration)))/sr
 if len(t)==0:return
 env=np.minimum(t*80,1)*np.exp(-4*t/duration)
 x[k:k+len(t)]+=gain*env*(np.sin(2*np.pi*(hz*t+slide*t*t))+noise*rng.normal(size=len(t)))
for i,line in enumerate(lines,1):
 with wave.open(f'{i-1}.wav') as wf:
  assert wf.getframerate()==sr
  x=np.frombuffer(wf.readframes(wf.getnframes()),'<i2')/32768.
 rate=.965 if i in (7,28,31) else 1.035 if i in (6,13,29) else 1.
 x=np.interp(np.arange(0,len(x),rate),np.arange(len(x)),x)
 x*=.77/max(.11,np.max(abs(x)))
 n=ceil((len(x)/sr+(.62 if i in (12,16,21,25,26,28,31) else 1.28 if i==34 else .18))*FPS)
 beats.append(n)
 x=np.pad(x,(0,round(n*sr/FPS)-len(x)))
 if i in (1,11,16,34):
  for f in (588,1177,1750):fx(x,.04,f,1.8,.045)
 if i in (1,12,16,20):fx(x,.18,61,2,.119,.13,19)
 if i in (11,22):
  for j in range(5):fx(x,.09+.37*j,121,.15,.11,.48,-190)
 if i in (5,23,29):fx(x,.42,1460,.24,.024,.48,-680)
 if i in (9,10,13,14):fx(x,.11,326,.26,.078,.14,482)
 if i in (26,30,31):fx(x,.1,80,.39,.094);fx(x,.33,69,.52,.078)
 if i in (2,5,27,33,34):
  for a in (.07,.31):fx(x,a,2100,.26,.023,0,1600)
 clips.append(x)
with wave.open('mix.wav','wb') as wf:
 wf.setparams((1,2,sr,0,'NONE',''))
 wf.writeframes((np.tanh(np.concatenate(clips)*1.39)*32000).astype('<i2').tobytes())
