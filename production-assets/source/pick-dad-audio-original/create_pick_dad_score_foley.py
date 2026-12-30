"""Original procedural phonk-style music and picture-synchronous original
Foley for Pick Dad review. NO external recorded samples, NO reproduction of
any protected work/melody, NO source reference audio. Sound generator was
unavailable; deterministic synthesis is the approved fallback. Speech and
real recorded laughter are intentionally absent (no authorized source).
"""
from pathlib import Path
import json,csv,math,hashlib,os
import numpy as np
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
W=Path(__file__).resolve().parent;D=Path(os.environ.get('PICK_DAD_AUDIO_OUT',str(W)));D.mkdir(parents=True,exist_ok=True);S=48000;N=int(round(37.8*S));rng=np.random.default_rng(6042268)
M=np.zeros((N,2),np.float32);F=np.zeros_like(M)
def time(n):return np.arange(int(n*S),dtype=np.float64)/S
def hz(m):return 440*2**((m-69)/12)
def noise(t):return rng.normal(0,1,t.size)
def filt(x,cut,btype='low',order=2):
 return sosfilt(butter(order,cut,fs=S,btype=btype,output='sos'),x)
def norm(x):
 v=np.max(np.abs(x));return x/(v+1e-9)
def add(dst,x,t,amp=1,pan=0):
 n=round(t*S);k=min(len(x),N-n)
 if n<0 or k<1:return
 pan=np.clip(pan,-1,1)
 if x.ndim==1:
  # equal power.
  dst[n:n+k,0]+=x[:k]*amp*math.sqrt((1-pan)/2);dst[n:n+k,1]+=x[:k]*amp*math.sqrt((1+pan)/2)
 else:dst[n:n+k]+=x[:k]*amp
def sine_sweep(t,start,end,decay):
 f=end+(start-end)*np.exp(-t/decay);return np.sin(2*np.pi*np.cumsum(f)/S)
def fade_end(x,ms=8):
 n=min(len(x),round(ms*S/1000))
 if n:x[-n:]*=np.linspace(1,0,n)
 return x
def kick(v=1):
 t=time(.23);s=sine_sweep(t,167+9*v,45,.021);y=s*np.exp(-t/.074)+.17*filt(noise(t),[1300,6500],'band')*np.exp(-t/.006)
 return fade_end(norm(np.tanh(1.5*y)),10)
def snare(variant=0):
 t=time(.19);x=filt(noise(t),[950,7900],'band');y=.7*x*np.exp(-t/.039)
 for dt,g in ((.008,.35),(.018,.21)):
  i=round(dt*S);y[i:]+=g*filt(noise(t[:len(t)-i]),[1800,9400],'band')*np.exp(-t[:len(t)-i]/.024)
 y+=.19*np.sin(2*np.pi*(177+variant*6)*t)*np.exp(-t/.022)
 return fade_end(norm(y),7)
def hat(op=False):
 t=time(.14 if op else .055);x=filt(noise(t),[5900,13500],'band')
 for a,f in ((.035,5210),(.024,7414),(.02,9147)):x+=a*np.sign(np.sin(2*np.pi*f*t+float(rng.random()*math.tau)))
 return fade_end(norm(x*np.exp(-t/(.044 if op else .012))),4)
def metallic_note(m,dt=.16,tone=0):
 t=time(dt+.08);f=hz(m);# newly synthesized metallic bell-like percussion
 ph=2*np.pi*f*t
 a=.61*np.sin(ph)+.24*np.sin(1.48*ph+.32)+.14*np.sin(2.01*ph+.51)+.08*np.sign(np.sin(1.012*ph))
 # individual damped ringing partials; no existing cowbell sample
 y=(a*np.exp(-t/(.084+tone*.017))+.06*filt(noise(t),[2400,7200],'band')*np.exp(-t/.012))*np.minimum(1,t/.003)
 y=filt(np.tanh(1.2*y),6200,'low');return fade_end(norm(y),10)
def bass(m,dur,glide=0):
 t=time(dur+.09);f=hz(m)+hz(m)*glide*np.exp(-t/.072);p=2*np.pi*np.cumsum(f)/S
 z=np.sin(p)+.19*np.sin(2*p)+.05*np.sin(3*p)
 env=np.minimum(1,t/.012)*np.exp(-t/max(.08,dur*.78));r=np.clip((dur+.08-t)/.08,0,1)
 return fade_end(norm(np.tanh(1.75*z)*env*r),10)
def pad(notes,dur):
 t=time(dur+.12);z=np.zeros(t.size)
 for i,m in enumerate(notes):
  # quiet newly authored sine/triangle-like atmospheric sustained harmony
  f=hz(m);z+=(np.sin(2*np.pi*f*t+i*.71)+.17*np.sin(2*np.pi*f*2*t+i*.43))*(.86+.14*np.sin(2*np.pi*(.16+i*.03)*t+i))
 env=np.clip(t/.17,0,1)*np.clip((dur+.12-t)/.22,0,1)
 return norm(filt(z*env,1500,'low'))
# Original authored pitch/rhythm motifs, minor + flat-2 color, no sampled
# track/hook. Tempo 146 BPM; music does not dictate the exact Foley PTS.
beat=60/146;bar=4*beat;totalbars=math.ceil(37.8/bar)
roots=[29,25,32,27,29,25,34,27,29,32,25,27,29,25,32,27,29,34,25,27,29,25,32,27]
# distinct sparse phrase variants, original short motif intentionally avoids
# existing phonk melodies/hooks; generic independently authored intervals.
patterns=[
 [(0.25,77),(1.50,72),(2.25,74),(3.50,73)],
 [(0.0,76),(1.0,72),(2.75,77),(3.25,70)],
 [(0.50,73),(1.75,77),(2.50,68),(3.75,72)],
 [(0.0,72),(0.75,75),(2.0,70),(3.0,77)],
 [(0.5,77),(1.25,70),(2.50,72),(3.50,73)],
 [(0.25,75),(1.75,68),(2.25,72),(3.0,74)],
 [(0,77),(1.25,72),(2.0,73),(3.75,70)],
 [(0.50,70),(1.5,75),(2.75,73),(3.50,77)]
]
kick_times=[]
for k in range(totalbars):
 t=k*bar
 quiet = .67 if k in (0,1,6,7,17,18,22) else 1.
 chord=[roots[k%len(roots)]+36,roots[k%len(roots)]+39,roots[k%len(roots)]+43]
 add(M,pad(chord,bar),t,.032*quiet,0)
 kpat=(0,1.75,2.5)if k%4==0 else((0,1.5,2.75)if k%4==1 else((0,2.0,3.25)if k%4==2 else(.5,1.75,2.5)))
 if k in (0,7,15,22):kpat=(0,2.)
 for i,o in enumerate(kpat):
  st=t+o*beat
  if st>=37.53:continue
  kick_times.append(st);add(M,kick(i*.3),st,.18*quiet,0)
  bnote=roots[k%len(roots)]+(0 if i<2 else(7 if k%4==2 else -2));nd=.9*beat if i<2 else .68*beat
  add(M,bass(bnote,nd,.09 if i==0 else-.045),st+.005,.14*quiet,0)
 # backbeat, smaller source mix with voice/text cues in front.
 for o in ((1,3)if k not in(0,7,22)else(3,)):
  st=t+o*beat
  if st<37.55:add(M,snare(k%3),st,.092*quiet,(-.10 if k%2 else.10))
 # sparse swinging eighth hats, occasional brief triplet fill; no sampled loops
 for i in range(8):
  if k in (0,6,7,17,22)and i%2:continue
  st=t+(i*.5+(.045 if i%2 else 0))*beat
  if st>=37.55:continue
  add(M,hat(op=(i==6 and k%3==1)),st,(.037 if i%2==0 else.025)*quiet,(-.18 if i%2 else .18))
 if k%4==3 and k<22:
  for q in (.12,.26,.40):
   add(M,hat(),t+(3+q)*beat,.017*quiet,.22)
 pat=patterns[k%len(patterns)]
 for j,(o,m)in enumerate(pat):
  if k in (0,6,7,18,22)and j%2:continue
  # source original score varies sparse register with narrative; no known hook.
  st=t+o*beat
  if st>=37.55:continue
  y=metallic_note(m+(12 if k in(9,16)and j==2 else 0),.14+.028*(j%3),k%2)
  add(M,y,st,.078*quiet,(-.14 if j%2 else.14))
  add(M,y,st+.061,.012*quiet,(-.35 if j%2 else.35))
# Independent physical event Foley: original synthetic impulses/modal/damped
# noise, not reference samples. Real footsteps unavailable on selected computer.
def wood_step():
 t=time(.17);x=.62*sine_sweep(t,134+rng.uniform(-16,16),57,.024)*np.exp(-t/.031)
 x+=.24*filt(noise(t),[170,1500],'band')*np.exp(-t/.018)
 d=round(S*.037);x[d:]+=.21*filt(noise(t[:len(t)-d]),[530,3700],'band')*np.exp(-t[:len(t)-d]/.016)
 return fade_end(norm(x),10)
def wood_gavel():
 t=time(.22);x=.40*filt(noise(t),[350,5600],'band')*np.exp(-t/.007)
 for i,f in enumerate([151,307,574,932,1679,2310]):
  x+=(.65/(i+1)**.6)*np.sin(2*np.pi*(f+rng.uniform(-11,11))*t)*np.exp(-t/(.09/(1+i*.38)))
 return fade_end(norm(x),12)
def paper(dt=.14):
 t=time(dt);x=filt(noise(t),[1500,9200],'band')*(np.sin(np.pi*np.minimum(1,t/dt))**.64)*(.58+.36*np.sin(2*np.pi*23*t)**2);return fade_end(norm(x),8)
def splash():
 t=time(.21);x=filt(noise(t),[450,6700],'band')*np.exp(-t/.037)
 for _ in range(12):
  p=int(rng.uniform(.005,.115)*S);t2=t[:len(t)-p];x[p:]+=.15*np.sin(2*np.pi*np.cumsum(700*rng.uniform(.4,1.7)*np.exp(-t2/.028)+130)/S)*np.exp(-t2/.018)
 return fade_end(norm(x),10)
def sip():
 t=time(.22);x=filt(noise(t),[330,2800],'band')*(np.sin(np.pi*t/.22)**2)+.10*np.sin(2*np.pi*(330*t+370*t*t))*np.exp(-t/.11);return fade_end(norm(x),8)
def creak(dt=.16):
 t=time(dt);p=2*np.pi*np.cumsum(100+52*np.sin(2*np.pi*9*t)+30*t/dt)/S;x=.33*np.sin(p)+.25*filt(noise(t),[220,1300],'band');x*=np.sin(np.pi*t/dt)**.5;return fade_end(norm(x),8)
def whoosh(dt=.12,down=True):
 t=time(dt);x=filt(noise(t),[450,5300],'band');env=np.sin(np.pi*t/dt)**1.7;x=.85*x+.15*sine_sweep(t,900 if down else 320,260 if down else 1350,.06);return fade_end(norm(x*env),8)
def shimmer(dt=.18):
 t=time(dt+.05);x=np.zeros(t.size)
 for i,f in enumerate([931,1249,1661,2093]):
  d=round(i*.018*S);u=t[:len(t)-d];x[d:]+=(.70/(i+1)**.42)*np.sin(2*np.pi*(f*u+190*u*u))*np.exp(-u/.042)
 return fade_end(norm(x),10)
def neutral_pulse():
 t=time(.20);x=.42*sine_sweep(t,130,57,.03)*np.exp(-t/.070)+.4*filt(noise(t),[420,2000],'band')*(np.sin(np.pi*t/.2)**1.4)
 return fade_end(norm(x),16)
def small_click():
 t=time(.075);x=.30*filt(noise(t),[1800,7400],'band')*np.exp(-t/.008)+.5*np.sin(2*np.pi*1950*t)*np.exp(-t/.012);return fade_end(norm(x),5)
def soft_pop():
 t=time(.11);x=.5*sine_sweep(t,430,170,.02)*np.exp(-t/.034)+.17*filt(noise(t),[600,2800],'band')*np.exp(-t/.027);return fade_end(norm(x),5)
cues=json.load(open(Path(os.environ.get('PICK_DAD_AUDIO_CUES',str(W/'PICK_DAD_AUDIO_CUE_MAP.json')))))['picture_anchors'];performed=[];duck=np.ones(N,np.float32);last_step=-1.
def apply_duck(st,depth=.52,width=.19):
 a=max(0,int((st-.016)*S));z=min(N,int((st+width)*S));u=(np.arange(a,z)/S-st);q=np.where(u<0,np.clip((-u)/.016,0,1),np.clip(u/width,0,1));env=depth+(1-depth)*q;duck[a:z]=np.minimum(duck[a:z],env)
for c in cues:
 f=c['source_native_f'];st=f/60;kind=c['kind'];a=c['action'].lower();typ=None;vol=.0;pan=0.;fn=None
 if 'voice' in kind.lower() or 'reaction' in kind.lower():continue
 if 'plant' in a:
  if st-last_step<.086:continue
  last_step=st;fn=wood_step;typ='original synthesized real-world-like wood step';vol=.085+float(rng.uniform(-.012,.018));pan=float(rng.uniform(-.17,.17))
 elif 'gavel' in a and 'strike' in a:
  fn=wood_gavel;typ='original wood modal gavel';vol=.42;apply_duck(st,.38,.23)
 elif 'invitation sign' in a:continue # static grip, no fabricated impact
 elif 'juice straw sip' in a:fn=sip;typ='original soft sip';vol=.15;apply_duck(st,.70,.18)
 elif 'juice spit' in a:fn=splash;typ='original short splash';vol=.29;apply_duck(st,.50,.20)
 elif 'chair swivel' in a:fn=lambda:creak(.20);typ='original short chair creak';vol=.08
 elif 'clock insert' in a:fn=small_click;typ='one source-insert clock tick';vol=.075
 elif 'closes' in a or 'close stage' in a or 'closed stage' in a:
  fn=wood_step;typ='original light wood panel closure';vol=.17;apply_duck(st,.65,.12)
 elif 'hatch' in a or 'trap opening' in a:
  fn=creak;typ='original physical hinge release';vol=.15;apply_duck(st,.66,.16)
 elif 'fall' in a or 'whip' in a:
  fn=lambda:whoosh(.13,True);typ='original short airy source movement';vol=.13;apply_duck(st,.72,.16)
 elif 'paper' in a or 'report card' in a or 'a+ sheet' in a:
  fn=paper;typ='original paper rustle';vol=.13 if f in(2035,2044)else.10;apply_duck(st,.72,.12)
 elif 'polaroid' in a or 'photo fantasy' in a:
  fn=small_click;typ='original soft photo cue';vol=.10
 elif 'missing-eye' in a:fn=small_click;typ='original tiny comic click';vol=.075
 elif 'bear-wins' in a:fn=soft_pop;typ='original simple comic hit';vol=.14;apply_duck(st,.74,.16)
 elif 'nokia' in a:fn=small_click;typ='original small prop handling cue (no fake keypad press)';vol=.075
 elif 'futuristic reveal' in a:fn=shimmer;typ='original short abstract shimmer';vol=.10
 elif 'fan rays' in a:fn=lambda:shimmer(.22);typ='original expanding-ray accent';vol=.14
 elif 'football fantasy' in a:fn=soft_pop;typ='original brief source-edit comic reveal';vol=.095
 elif 'scalp sparkle' in a:fn=lambda:shimmer(.22);typ='original shiny scalp cue';vol=.18;apply_duck(st,.64,.20)
 elif 'lipstick' in a:
  fn=lambda:paper(.08);typ='original extremely gentle makeup rustle';vol=.055
 elif 'neutral short comedic flash' in a:
  fn=neutral_pulse;typ='original neutral optical-impact cue, not realistic attack sound';vol=.26;apply_duck(st,.25,.18)
 if not fn:continue
 x=fn();add(F,x,st,vol,pan);performed.append(dict(f=f,time_s=st,sample=round(st*S),kind=typ,source='original procedural synthesis/no samples',duration_ms=round(len(x)*1000/S),gain=vol))
# Narrative music dynamics, leaving a short punchline break and final bloom.
times=np.arange(N)/S
env=np.ones(N)
for lo,hi,a in [(0,.85,.68),(1.18,1.55,.72),(6.36,7.18,.72),(9.48,10.48,.66),(14.95,15.75,.70),(18.5,19.05,.80),(23.90,24.60,.74),(34.0,34.85,.76),(35.45,37.45,.73)]:
 m=(times>=lo)&(times<hi);env[m]*=a
# Kick sidechain gentle only (music already subordinate).
for st in kick_times:
 m=(times>=st)&(times<st+.12);env[m]*=(.79+.21*np.clip((times[m]-st)/.12,0,1))
env*=np.clip((37.76-times)/.28,0,1)
env[:int(.045*S)]*=np.linspace(0,1,int(.045*S))
M*=env[:,None]
M*=duck[:,None]
# conservative bus gain. Keep action above score; source has no narration.
mix=M+F;peak=np.max(np.abs(mix));gain=min(1.,.86/(peak+1e-6));mix*=gain;M*=gain;F*=gain
for z in (M,F,mix):
 z[-round(.012*S):]*=np.linspace(1,0,round(.012*S))[:,None]
def write(name,a):
 dither=(rng.random(a.shape,dtype=np.float32)-rng.random(a.shape,dtype=np.float32))/65536
 wavfile.write(D/name,S,np.int16(np.clip(a+dither,-.999,.999)*32767))
write('PD_original_phonk_score_stem.wav',M);write('PD_original_action_Foley_stem.wav',F);write('PD_original_picture_sync_mix.wav',mix)
def stats(x):
 return dict(peak=float(np.max(np.abs(x))),peak_dBFS=20*math.log10(max(float(np.max(np.abs(x))),1e-10)),RMS_dBFS=20*math.log10(max(float(np.sqrt(np.mean(x*x))),1e-10)),samples=len(x),duration=len(x)/S,clipped=int(np.sum(np.abs(x)>=.999)))
rep=dict(status='original synthesized audio draft; actual perceptual hearing unavailable, not approved final',generated_original_score='independently authored 146 BPM algorithmic modern phonk-style; no sampled/protected music, no recognizable protected hook or work, no external soundtrack',generated_original_foley='modal wood/steps, filtered noise paper/splash, original neutral stylized cues; locally authorized real source SFX unavailable, actual recorded speech/laughter omitted',sample_rate=S,channels=2,exact_native_duration=37.8,applied_action_cues=performed,music=stats(M),foley=stats(F),mix=stats(mix),audio_source='original code synthesis, no copyrighted source samples or external track',voice='none; visible captions carry story, no reference narrator cloned')
(D/'audio_original_manifest.json').write_text(json.dumps(rep,indent=2)+'\n')
print(json.dumps({'score':stats(M),'foley':stats(F),'mix':stats(mix),'cues':len(performed)},indent=2))
