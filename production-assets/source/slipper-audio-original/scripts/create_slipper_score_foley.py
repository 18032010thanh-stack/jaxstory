"""Original Slipper phonk-inspired instrumental and causal procedural Foley.
No imported tracks, models, source recording, samples, narration or vocals.
Draft mode intentionally excludes all not-yet-approved late scene Foley.
Final mode refuses until eight independently accepted actual scene locks and
every cue is locked to an actual reviewed picture event. Exact 46.0s clock.
"""
from pathlib import Path
import argparse,json,math,hashlib
import numpy as np
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
SR=48000;N=2208000;BPM=152;BEAT=60/BPM;NATIVE=2759
P=argparse.ArgumentParser(description=__doc__);P.add_argument('--cue-map',type=Path,required=True);P.add_argument('--output',type=Path,required=True);P.add_argument('--mode',choices=['draft','final'],required=True);a=P.parse_args()
D=a.output.resolve();D.mkdir(parents=True,exist_ok=True);J=json.loads(a.cue_map.read_text())
assert J['source_native_count']==NATIVE and J['source_native_fps']==60 and J['final_video_count']==1380 and J['final_video_fps']==30 and J['pcm_samples_per_channel']==N
final=a.mode=='final'
if final:
 assert J.get('status')=='ALL_EIGHT_INDEPENDENT_ACTUAL_CUE_LOCKED'
 assert not J.get('awaiting_actual_independent_gate')
 assert [x['scene'] for x in J['actual_scene_gate_locks']]==list(range(1,9)) and all(x['independent_status'] in ('INDEPENDENT_SCENE_PASS','INDEPENDENT_PROVISIONAL_SCENE_PICTURE_PHYSICS_PASS') for x in J['actual_scene_gate_locks'])
 assert all(x['approval_state']=='actual_independent_accepted' for x in J['events'])
 E=J['events']
else:
 E=[x for x in J['events'] if x['scene']<=6 and x['approval_state']=='actual_independent_accepted']
rng=np.random.default_rng(613728);rf=np.random.default_rng(924163)
music=np.zeros((N,2),np.float32);fx=np.zeros_like(music)
def ts(d):return np.arange(max(1,round(d*SR)),dtype=np.float64)/SR
def freq(m):return 440*2**((m-69)/12)
def env(t,d,attack=.003,release=.025):return np.minimum(np.clip(t/attack,0,1),np.clip((d-t)/release,0,1))
def ex(t,dec=.1,att=.002):return np.minimum(t/att,1)*np.exp(-t/dec)
def noise(n,lo,hi,r):
 v=sosfilt(butter(2,[lo,hi],btype='bandpass',fs=SR,output='sos'),r.standard_normal(n));return v/(np.std(v)+1e-8)
def peak(x):return (x/(np.max(np.abs(x))+1e-9)).astype(np.float32)
def add(dst,z,w,g,pan=0.):
 s=round(z*SR);n=min(N-s,len(w))
 if n<=0:return
 q=(max(-1.,min(1.,pan))+1)*math.pi/4;dst[s:s+n,0]+=w[:n]*g*math.cos(q);dst[s:s+n,1]+=w[:n]*g*math.sin(q)
# Original chosen timbre: springy muted metal/rubber string partials, not the
# other episode's FM cowbell; low-mid saturation supports small phone speakers.
def kick():
 d=.24;t=ts(d);ph=2*np.pi*(47*t+102*.023*(1-np.exp(-t/.023)))
 y=np.sin(ph)*ex(t,.063,.0013)+.23*np.sin(2*ph+.2)*ex(t,.033,.0015)
 y+=.085*noise(len(t),450,4600,rng)*ex(t,.008,.0007)
 return peak(np.tanh(1.5*y)*env(t,d,.001,.017))
def snare():
 d=.20;t=ts(d);p=2*np.pi*(195*t-220*t*t)
 y=.64*noise(len(t),900,6800,rng)*(ex(t,.040,.001)+.34*np.where(t>.016,np.exp(-(t-.016)/.037),0))
 y+=.31*np.sin(p)*ex(t,.033,.001)
 return peak(np.tanh(y)*env(t,d,.001,.016))
def cym(long=False):
 d=.15 if long else .052;t=ts(d);y=noise(len(t),4800,11800,rng)+.18*np.sin(2*np.pi*7893*t)
 return peak(y*ex(t,.043 if long else .014,.0008)*env(t,d,.001,.007))
def rubber_bass(m,d):
 t=ts(d);f=freq(m);ph=2*np.pi*(f*t+(f*.075)*.035*(1-np.exp(-t/.035)))
 w=np.sin(ph)+.38*np.sin(2*ph+.3)+.24*np.sin(3*ph+.04)+.11*np.sin(4*ph+.18)
 w=np.tanh(1.27*w)*ex(t,d*.59,.006)*env(t,d,.006,.024)
 return peak(w)
def mallet(m,d=.25,kind=0):
 t=ts(d);f=freq(m);bend=.012*np.exp(-t/.07);phase=2*np.pi*f*(t+.012*.07*(1-np.exp(-t/.07)))
 y=np.sin(phase)+.40*np.sin(2.01*phase+.36)*np.exp(-t/.074)+.24*np.sin((3.07+.12*kind)*phase)*np.exp(-t/.043)
 y+=.19*np.sin(4.56*phase)*np.exp(-t/.031)
 return peak(y*ex(t,.084+.023*kind,.002)*env(t,d,.002,.016))
def rim():
 d=.065;t=ts(d);y=.55*np.sin(2*np.pi*920*t)+.30*np.sin(2*np.pi*1745*t)+.35*noise(len(t),1450,6800,rng)
 return peak(y*ex(t,.012,.0008)*env(t,d,.001,.007))
def soft_pad(notes,d=1.0):
 t=ts(d);y=np.zeros(len(t))
 for i,m in enumerate(notes):
  f=freq(m);y+=np.sin(2*np.pi*f*t+i*.4)+.22*np.sin(2*np.pi*(f*1.003)*t+i*.2)
 return peak(y*env(t,d,.13,.12))
# Original rhythmic cells, centered E minor/G relative. These are original
# note decisions, not extracted or timed against a published song.
roots=[40,40,43,47,40,45,43,40,40,48,47,43,40,45,47,40,43,45,40,47,40,43,40,45,43,47,40,43,43,40]
motifs=[
 [(0,76),(3,67),(7,74),(10,71),(15,79)],
 [(1,74),(4,71),(8,66),(12,69)],
 [(0,79),(5,71),(7,76),(11,74),(14,67)],
 [(2,71),(6,76),(9,78),(13,74)],
 [(0,76),(4,69),(7,67),(10,74),(14,71)],
 [(1,79),(5,74),(8,71),(11,67),(15,76)],
 [(0,74),(6,67),(9,71),(13,78)]
]
# Story beats are timed to actual first 6 scene locks; last two score sections
# use fixed source concept/clock, later actual Foley is separately gated.
sections=[
 (0,77,'curiosity and planted approach',.74),(77,155,'pickup / panic',.73),(155,272,'magic transformation',1.0),
 (272,343,'brother standoff',.79),(343,424,'real Mom satisfaction',.53),(424,463,'spa comic respite',.38),
 (463,653,'scold and unopened toothbrush',.84),(653,718,'sole flight',.66),(718,810,'tap / return catch',.66),
 (810,949,'mocking bully',.79),(949,1084,'shirt/laces setup',.69),(1084,1153,'phone/rain gag',.53),(1153,1283,'three desk taps / cap reaction',.67),
 (1283,1384,'principal enters / authority',.60),(1384,1481,'glasses / fear',.52),(1481,1603,'principal chase',.91),
 (1603,1683,'bank exit',.74),(1683,1765,'challenge and launch',.65),(1765,1877,'short flight and separate falls',.67),(1877,1936,'medal reward',.55),
 (1936,2046,'Dad arrives',.79),(2046,2137,'Dad boast and Son anger',.71),(2137,2245,'mud and shoe reveal',.48),(2245,2312,'comic rubber tap',.71),(2312,2365,'cartoon wall flight',.42),
 (2365,2419,'quiet after time cut',.50),(2419,2496,'scrub and fold montage',.61),(2496,2551,'quiet supported bed',.32),
 (2551,2647,'real Mom returns',.62),(2647,2699,'restoration and return flight',.61),(2699,2759,'happy ending',.52)]
def section(t):
 f=int(t*60)
 for i,(lo,hi,label,g)in enumerate(sections):
  if lo<=f<hi:return i,g
 return len(sections)-1,0.
soft_sections={4,5,11,14,19,22,24,25,27,30}
for b in range(30):
 bt=b*4*BEAT;root=roots[b]
 ks=((0,5,10,14),(0,3,8,12),(0,7,11),(0,6,9,13))[b%4]
 for st in ks:
  z=bt+st*BEAT/4;i,g=section(z)
  if i not in soft_sections:add(music,z,kick(),.245*g)
 for st in (4,12):
  z=bt+st*BEAT/4;i,g=section(z)
  if i not in soft_sections:add(music,z,snare(),.122*g,pan=0.) # fixed below
 for st in (2,6,10,14):
  z=bt+st*BEAT/4+.006;i,g=section(z)
  if i not in soft_sections:add(music,z,cym(st==14),.040*g,-.24 if st%4==2 else .22)
 for st in (1,7,11,15) if b%4==2 else (3,11):
  z=bt+st*BEAT/4;i,g=section(z)
  if i not in soft_sections:add(music,z,rim(),.045*g,.16 if st%4==3 else -.12)
 for st,n,d in [(0,root,6),(7,root if b%3 else root+12,4),(12,root+7 if b%2 else root,3)]:
  z=bt+st*BEAT/4;i,g=section(z)
  if i not in {5,11,19,24,27,30}:add(music,z,rubber_bass(n,d*BEAT/4),.18*g)
 for j,(st,n) in enumerate(motifs[b%len(motifs)]):
  z=bt+st*BEAT/4;i,g=section(z)
  if i not in {5,11,24,27,30}:
   w=mallet(n,.22 if j%2 else .27,(b+j)%2);side=-.16 if j%2==0 else .16
   add(music,z,w,.086*g,side);add(music,z+.052,w,.014*g,-side)
 # Original alternating E minor/G-major lower color; sparse tonal bed only.
 if b%2==0:
  i,g=section(bt)
  if i not in {5,11,24,27,30}:add(music,bt,soft_pad([root+24,root+27,root+31],.87),.024*g)
# Soft custom spa transition, real award warmth, bedtime quiet and final
# happy pulse are original short scored tonal punctuations, not source audio.
for f,m,d,g in [(424,79,.22,.07),(435,74,.26,.055),(449,71,.28,.06),(1881,76,.24,.050),(1906,83,.31,.10),(1918,79,.30,.07),(2496,67,.35,.035),(2518,71,.48,.035),(2699,67,.30,.06),(2705,74,.28,.07),(2720,79,.40,.08),(2738,83,.28,.05)]:
 add(music,f/60,mallet(m,d,1),g,-.10 if f%2 else .10)
# A sustained soft original concluding G/E tonal resolution, no external stinger.
add(music,2717/60,soft_pad([55,62,67],.66),.042,0)
# Duck only around real meaningful interactions; continual footsteps are lower
# than transient groups, to preserve cohesion without false ambient noise.
dips=[(0,42,.46),(73,96,.31),(101,115,.40),(218,241,.42),(299,320,.60),(400,415,.32),(568,602,.48),(646,668,.38),(711,734,.24),(787,805,.35),(1078,1112,.27),(1162,1177,.39),(1182,1195,.29),(1209,1224,.29),(1230,1246,.29),(1254,1275,.27),(1286,1307,.49),(1408,1430,.45),(1435,1463,.37),(1481,1603,.39),(1604,1683,.42),(1761,1775,.38),(1821,1839,.27),(1840,1856,.23),(1860,1872,.27),(1903,1920,.31),(1937,1996,.48),(1986,1998,.22),(2137,2190,.50),(2243,2276,.32),(2306,2360,.38),(2419,2495,.55),(2496,2551,.65),(2551,2597,.38),(2605,2622,.38),(2650,2675,.34),(2698,2729,.42)]
duck=np.ones(N,np.float32)
for f0,f1,depth in dips:
 s=max(0,f0*800);e=min(N,f1*800);nn=e-s;w=np.ones(nn,np.float32)*depth;k=min(round(.028*SR),nn//2)
 if k:w[:k]=np.linspace(1,depth,k,endpoint=False);w[-k:]=np.linspace(depth,1,k)
 duck[s:e]=np.minimum(duck[s:e],w)
# Short linked music attenuation at actual real visible grounded step/contact
# events. Keeps footfall timbre audible rather than replacing it with kick.
for c in E:
 if 'step' not in c['sound']:continue
 k=c['native_frame']*800;s=max(0,k-600);e=min(N,k+3600);w=np.full(e-s,.64,np.float32);n=min(600,len(w)//2)
 if n:w[:n]=np.linspace(1,.64,n,endpoint=False);w[-n:]=np.linspace(.64,1,n)
 duck[s:e]*=w
music*=duck[:,None]
# --------------- Synthetic causal Foley, independent from score ---------------
def spring_tap(v='grip'):
 d={'grip':.13,'desk':.16,'comic':.18}[v];t=ts(d)
 f={'grip':410,'desk':590,'comic':330}[v];ph=2*np.pi*(f*t-410*t*t)
 y=.48*np.sin(ph)*ex(t,.031,.001)+.39*noise(len(t),680,5100,rf)*ex(t,.018,.0009)
 if v=='desk':y+=.21*np.sin(2*np.pi*1390*t)*ex(t,.021,.001)
 if v=='comic':y+=.16*np.sin(2*np.pi*760*t)*ex(t,.058,.002)
 return peak(np.tanh(1.2*y)*env(t,d,.001,.017))
def swish(d=.23,kind='rubber'):
 t=ts(d);lo,hi={'rubber':(370,5100),'cloth':(280,2900),'wash':(830,5200),'paper':(900,6500),'panel':(180,4200)}[kind]
 y=noise(len(t),lo,hi,rf);w=np.sin(np.pi*t/d)**1.45
 if kind in ('rubber','paper'):w*=.80+.20*np.sin(2*np.pi*(20*t+9*t*t))
 if kind=='wash':w*=.63+.37*np.sin(2*np.pi*19*t)**2
 if kind=='panel':w*=.58+.42*np.sin(2*np.pi*17*t)**2
 return peak(y*w*env(t,d,.004,.02))
def step(v='wood'):
 d=.115 if v!='heavy' else .19;t=ts(d)
 lo,hi={'wood':(250,3900),'woodsoft':(330,3000),'tile':(420,5100),'run':(260,4600),'path':(300,4100),'heavy':(160,3300)}[v]
 y=.50*noise(len(t),lo,hi,rf)*ex(t,.020 if v!='heavy' else .038,.0014)
 f={'wood':145,'woodsoft':180,'tile':275,'run':190,'path':180,'heavy':112}[v]
 ph=2*np.pi*(f*t-145*t*t);y+=.35*np.sin(ph)*ex(t,.031,.0015)
 if v in ('tile','wood'):y+=.18*np.sin(2*np.pi*1980*t)*ex(t,.008,.001)
 return peak(y*env(t,d,.002,.018))
def star(m,d=.24):
 t=ts(d);f=freq(m);y=np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*1.73*f*t)*np.exp(-t/.07)+.18*np.sin(2*np.pi*2.19*f*t)*np.exp(-t/.04)
 return peak(y*ex(t,.09,.004)*env(t,d,.003,.025))
def reveal(low=True):
 d=.22;t=ts(d);f=270 if low else 500;ph=2*np.pi*(f*t-75*t*t)
 y=np.sin(ph)+.42*np.sin(2*ph+.2);return peak(y*ex(t,.078,.004)*env(t,d,.003,.02))
def magic():
 d=.36;t=ts(d);y=.22*noise(len(t),500,5500,rf)*np.sin(np.pi*t/d)**1.7
 for i,m in enumerate((76,79,83,86)):
  s=round(i*.037*SR);nn=min(len(t)-s,round(.24*SR));tt=np.arange(nn)/SR;f=freq(m)
  y[s:s+nn]+=(np.sin(2*np.pi*f*tt)+.26*np.sin(2*np.pi*1.8*f*tt))*ex(tt,.066,.004)*env(tt,nn/SR,.003,.018)*(.48-i*.065)
 return peak(y*env(t,d,.006,.035))
def bubble():
 d=.22;t=ts(d);y=.10*noise(len(t),700,3900,rf)*ex(t,.08,.006)
 for i,k in enumerate((0,.054,.11)):
  s=round(k*SR);nn=min(len(t)-s,round(.085*SR));tt=np.arange(nn)/SR;f=540+i*160;ph=2*np.pi*(f*tt+900*tt*tt)
  y[s:s+nn]+=.65*np.sin(ph)*ex(tt,.019,.004)*env(tt,nn/SR,.003,.012)
 return peak(y*env(t,d,.002,.025))
def click(glass=False,door=False):
 d=.14;t=ts(d);f=1840 if glass else 480 if door else 890
 y=.44*noise(len(t),700,6400,rf)*ex(t,.012,.001)+.40*np.sin(2*np.pi*f*t)*ex(t,.022,.001)
 if door:y+=.33*np.sin(2*np.pi*120*t)*ex(t,.04,.001)
 return peak(y*env(t,d,.001,.015))
def phone(short=False):
 d=.14 if short else .19;t=ts(d);f=655 if short else 713;g=947 if short else 1034
 return peak((np.sin(2*np.pi*f*t)+.47*np.sin(2*np.pi*g*t))*(.88+.12*np.sin(2*np.pi*14*t))*env(t,d,.009,.021))
def bag():
 d=.22;t=ts(d);p=2*np.pi*(135*t-80*t*t)
 y=.44*np.sin(p)*ex(t,.041,.003)+.49*noise(len(t),240,2900,rf)*ex(t,.054,.003)
 return peak(y*env(t,d,.002,.022))
def medal():
 d=.26;t=ts(d);y=.57*np.sin(2*np.pi*1082*t)*ex(t,.071,.001)+.29*np.sin(2*np.pi*1731*t)*ex(t,.038,.001)+.14*noise(len(t),1600,7200,rf)*ex(t,.014,.001)
 return peak(y*env(t,d,.001,.022))
def door_hinge():
 d=.25;t=ts(d);p=2*np.pi*(360*t+235*t*t-440*t*t*t)
 y=.25*np.sin(p)*np.sin(np.pi*t/d)**1.9+.46*noise(len(t),330,2600,rf)*np.sin(np.pi*t/d)**1.7
 return peak(y*env(t,d,.008,.03))
def waveform(k):
 return {
  'wood_step':lambda:step('wood'),'wood_step_soft':lambda:step('woodsoft'),'tile_step':lambda:step('tile'),'path_run_step':lambda:step('run'),'path_step_soft':lambda:step('path'),'heavy_wood_step':lambda:step('heavy'),
  'rubber_grip':lambda:spring_tap('grip'),'rubber_desk_tap':lambda:spring_tap('desk'),'rubber_cartoon_tap':lambda:spring_tap('comic'),'rubber_flight':lambda:swish(.26,'rubber'),'rubber_flight_short':lambda:swish(.17,'rubber'),
  'comic_reveal':lambda:reveal(True),'comic_sad_pluck':lambda:reveal(False),'comic_star':lambda:star(86,.21),'magic_chime':lambda:star(83,.24),'magic_transform':magic,'reward_chime':lambda:star(88,.32),
  'cloth_swish':lambda:swish(.17,'cloth'),'package_crinkle':lambda:swish(.19,'paper'),'spa_bubble':bubble,'glass_click':lambda:click(True),'phone_ui_chirp':lambda:phone(False),'phone_ui_chirp_short':lambda:phone(True),
  'bag_setdown':bag,'soft_body_settle':bag,'medal_clink':medal,'door_hinge':door_hinge,'door_close':lambda:click(False,True),
  'wall_comic_panel_rustle':lambda:swish(.24,'panel'),'dish_scrub':lambda:swish(.18,'wash'),'laundry_soft_fold':lambda:swish(.20,'cloth')
 }[k]()
cues=[]
for c in E:
 f=c['native_frame'];assert c['onset_sample']==f*800;w=waveform(c['sound']);g=c['linear_peak_gain'];add(fx,f/60,w,g,c['pan'])
 c=c.copy();nz=np.flatnonzero(np.abs(w)*g>1.e-4)
 assert len(nz)
 c.update(first_generated_audible_local_sample=int(nz[0]),duration_samples=min(len(w),N-f*800),generated_wave_peak=float(np.max(np.abs(w))*g),native_time_s=round(f/60,9),onset_offset_before_first_visible_s=round((f%2)/60,9),first_visible_even_native_frame=f+f%2)
 cues.append(c)
tail=round(.02*SR);fade=np.linspace(1,0,tail,dtype=np.float32);music[-tail:]*=fade[:,None];fx[-tail:]*=fade[:,None];mix=music+fx
def pcm(n,x):
 assert x.shape==(N,2) and np.isfinite(x).all() and np.max(np.abs(x))<1
 wavfile.write(D/n,SR,np.rint(x*32767).astype('<i2'))
prefix='Slipper_original' if final else 'SLIPPER_DRAFT'
names=[prefix+'_phonk_score_stem.wav',prefix+'_action_Foley_stem.wav',prefix+'_picture_sync_mix.wav']
pcm(names[0],music);pcm(names[1],fx);pcm(names[2],mix)
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def sig(x):return dict(peak=float(np.max(np.abs(x))),peak_dBFS=float(20*np.log10(max(1.e-9,np.max(np.abs(x))))),rms=float(np.sqrt(np.mean(x*x))))
M={'mode':'FINAL_ACTUAL_CUE_LOCKED' if final else 'DRAFT_S01–06_ACCEPTED_FOLEY_ONLY_LATE_SCENES_NOT_APPROVED','source_native_count':2759,'source_native_rate':60,'source_native_range':[0,2758],'final_even_ordinal_policy':'0,2,...2758; output n shows source 2*n, original continuous onset=f*800 samples; at most one native frame before represented even','final_fps':30,'final_video_frames':1380,'sample_rate':SR,'stereo_channels':2,'exact_samples_per_channel':N,'duration_seconds':N/SR,'cue_map_sha256':H(a.cue_map),'actual_scene_gate_locks':J['actual_scene_gate_locks'],'owner_picture_asset_status':J.get('owner_picture_asset_status','late scenes provisional pending their independent actual gates'),'music':{'tempo_BPM':BPM,'tonal_center':'E minor with G-major relative resolution','palette':'Original springy muted metal/membrane mallet, rubber-bent saturated bass, dry synthetic kick/snare/hat/rim, soft original tonal pads, no imported sound','seed_score':613728,'seed_foley':924163,'sections':sections,'duck_windows':dips},'foley_provenance':'Original procedural oscillator/noise synthesis. No external recording, source audio, copyrighted melody, speech, cloned narration, laughter or random ambience. No literal animal audio for metaphorical puppy ending. Each effect labeled diegetic or score punctuation.','event_cues':cues,'untested_late_cues_excluded':len(J['events'])-len(cues),'pre_master_signal':{'music':sig(music),'foley':sig(fx),'mix':sig(mix)},'files':{n:dict(bytes=(D/n).stat().st_size,sha256=H(D/n))for n in names},'perceptual_listening':'not verified; tools cannot perceive audio in current environment'}
(D/('audio_original_manifest.json' if final else 'draft_audio_manifest.json')).write_text(json.dumps(M,indent=2)+'\n')
print(M['mode'],'events',len(cues),'excluded provisional',M['untested_late_cues_excluded'],'samples',N,'pre-master',M['pre_master_signal'],flush=True)
