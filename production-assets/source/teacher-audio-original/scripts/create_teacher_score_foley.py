"""Original picture-synchronous Teacher score and Foley; no imported audio.
All sound is synthesized from oscillator/noise/envelope coefficients, one
deterministic seed, 48 kHz stereo PCM. Native cue clock f/60 (f*800 samples).
Generic phonk-inspired rhythm, no protected tune, sample, source recording,
artist/voice cloning, or external media. Scored accents are non-diegetic.
"""
from pathlib import Path
import argparse, json, math, hashlib, wave, subprocess
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
SR=48000; SOURCE_NATIVE=2359; OUTPUT_FRAMES=1180; N=OUTPUT_FRAMES*1600; BPM=138; BEAT=60/BPM
P=argparse.ArgumentParser(description=__doc__);P.add_argument('--output',type=Path,required=True);a=P.parse_args();D=a.output.resolve();D.mkdir(parents=True,exist_ok=True)
rng=np.random.default_rng(539814)
rfx=np.random.default_rng(812061)
music=np.zeros((N,2),np.float32);fx=np.zeros_like(music)
def tsec(d):return np.arange(max(1,round(d*SR)),dtype=np.float64)/SR
def midi(m):return 440*2**((m-69)/12)
def smooth_inout(t,d,a=.004,r=.025):
 return np.minimum(np.clip(t/a,0,1),np.clip((d-t)/r,0,1))
def exp_env(t,dec=.1,att=.003):return np.exp(-t/dec)*np.minimum(t/att,1)
def nband(n,lo,hi,rng):
 w=rng.standard_normal(n)
 v=sosfilt(butter(2,[lo,hi],btype='bandpass',fs=SR,output='sos'),w)
 return v/(np.std(v)+1.e-7)
def peak(x):return (x/(np.max(np.abs(x))+1.e-8)).astype(np.float32)
def add(dst,start,mono,gain,pan=0):
 k=max(0,int(round(start*SR)));z=min(N,k+len(mono));n=z-k
 if n<=0:return
 theta=(max(-1,min(1,pan))+1)*math.pi/4
 dst[k:z,0]+=mono[:n]*gain*math.cos(theta);dst[k:z,1]+=mono[:n]*gain*math.sin(theta)
def kick():
 t=tsec(.27);phase=2*np.pi*(46*t+(132-46)*.026*(1-np.exp(-t/.026)))
 y=np.sin(phase)*exp_env(t,.074,.0016)+.28*np.sin(2*phase)*exp_env(t,.036,.0012)
 y+=.11*nband(len(t),680,3500,rng)*exp_env(t,.006,.0008)
 return peak(np.tanh(y*1.7)*smooth_inout(t,.27,.001,.018))
def snare():
 t=tsec(.19);no=nband(len(t),820,7500,rng);body=np.sin(2*np.pi*186*t)*exp_env(t,.035,.001)
 env=(exp_env(t,.043,.001)+.37*np.where(t>.012,np.exp(-(t-.012)/.032),0))
 return peak(np.tanh(.67*no*env+.35*body)*smooth_inout(t,.19,.001,.015))
def hat(long=False):
 d=.18 if long else .069;t=tsec(d);env=exp_env(t,.055 if long else .017,.001)
 y=nband(len(t),4900,11700,rng)*env+.25*(np.sin(2*np.pi*6721*t)+np.sin(2*np.pi*8429*t))*env
 return peak(y*smooth_inout(t,d,.001,.009))
def bass(note,d):
 t=tsec(d);f=midi(note);ph=2*np.pi*(f*t+f*.06*.035*(1-np.exp(-t/.035)))
 # Strong controlled second/third harmonics for audible small-speaker bass.
 y=np.sin(ph)+.45*np.sin(2*ph)+.23*np.sin(3*ph)+.075*np.sin(5*ph)
 return peak(np.tanh(1.12*y)*exp_env(t,max(.13,d*.54),.008)*smooth_inout(t,d,.006,.032))
def bell(note,d=.23,colour=0):
 t=tsec(d);f=midi(note);m=(1.86+.15*colour)*f
 y=np.sin(2*np.pi*f*t+.66*np.exp(-t/.10)*np.sin(2*np.pi*m*t))
 y+=.33*np.sin(2*np.pi*(2.67+.09*colour)*f*t)*np.exp(-t/.047)
 y+=.17*np.sin(2*np.pi*2*f*t)*np.exp(-t/.09)
 return peak(y*exp_env(t,.078+.015*colour,.003)*smooth_inout(t,d,.003,.018))
def soft_pluck(note,d=.38):
 t=tsec(d);f=midi(note);y=np.sin(2*np.pi*f*t+.25*np.sin(2*np.pi*2*f*t)*np.exp(-t/.12))+.30*np.sin(2*np.pi*2*f*t)*np.exp(-t/.10)
 return peak(y*exp_env(t,.12,.009)*smooth_inout(t,d,.008,.04))
def pad(notes,d):
 t=tsec(d);y=0
 for i,m in enumerate(notes):
  fr=midi(m);y+=np.sin(2*np.pi*fr*t+i*.23)+.17*np.sin(2*np.pi*(fr*1.0015)*t+i*.6)
 return peak(y*smooth_inout(t,d,.12,.14))
# Sections correspond to real visual narrative, not to any reference song.
# Reduced music during intentional joke/detection and prop contact windows.
sections=[
 (0,240,'roast hook',1.0),(240,400,'booth setup',.76),
 (400,578,'private bathroom / PA comic instrumental',.69),
 (578,781,'incoming phone / school reacts',.81),
 (781,981,'hallway swagger',.94),(981,1103,'papers fall / grade reveal',.57),
 (1103,1243,'student grievance',.77),(1243,1442,'principal insult / memory',.71),
 (1442,1518,'coffee recoil hold',.44),(1518,1682,'mic discovery / panic',.51),
 (1682,1903,'listening excuse and question',.76),(1903,2000,'worried answer',.60),
 (2000,2154,'school callback and grades',.91),(2154,2210,'PA crackle',.32),
 (2210,2285,'principal controls booth',.58),(2285,2314,'teacher panic',.82),
 (2314,2346,'phone falls / comic hold',.40),(2346,2359,'original light-puff punctuation',.0)]
def state(t):
 f=int(t*60)
 for i,(lo,hi,n,g) in enumerate(sections):
  if lo<=f<hi:return i,g
 return len(sections)-1,0.
# Entire original recurring rhythmic cells and melodic figures, D-minor-centered.
roots=[38,38,46,43,38,41,43,38,46,43,38,45,38,38,41,43,46,38,43,45,38,38,38]
patterns=[
 [(0,74),(3,69),(6,72),(10,65),(14,79)],
 [(1,77),(4,72),(7,69),(11,74),(15,67)],
 [(0,70),(5,77),(8,74),(12,69)],
 [(2,67),(6,70),(9,72),(13,74)],
 [(0,74),(4,65),(7,69),(10,72),(13,76)],
 [(0,77),(3,74),(8,69),(11,67),(14,72)]
]
# Short patterned groove with changing kicks, room for the captions/cues.
for b in range(23):
 bt=b*4*BEAT;si,vol=state(bt);root=roots[b]
 # Each instrument triggered only where the actual cue section is appropriate.
 kicks=(0,6,10,13) if b%4==0 else (0,7,10) if b%4==1 else (0,3,8,14) if b%4==2 else (0,6,11,14)
 for st in kicks:
  z=bt+st*BEAT/4;i,g=state(z)
  if i not in (2,8,13,16,17):
   add(music,z,kick(),.28*g,0)
 for st in (4,12):
  z=bt+st*BEAT/4;i,g=state(z)
  if i not in (2,8,13,16,17):add(music,z,snare(),.135*g,(-.045 if st==4 else .06))
 for st in range(0,16,2):
  z=bt+st*BEAT/4;i,g=state(z)
  if i not in (2,5,8,9,13,16,17):add(music,z+(0.006 if st%4==2 else 0),hat(st==14),.037*g*(1.12 if st%4==0 else .67),-.19 if st%4==0 else .21)
 for st,note,ln in [(0,root,6),(7,root+12 if b%4==1 else root,4),(12,root if b%2==0 else root+7,3)]:
  z=bt+st*BEAT/4;i,g=state(z)
  if i not in (2,8,13,16,17):add(music,z,bass(note,ln*BEAT/4),.19*g)
 for j,(st,n) in enumerate(patterns[b%len(patterns)]):
  z=bt+st*BEAT/4;i,g=state(z)
  if i not in (2,8,13,16,17):
   # Alternating dry plucked metal and shorter muted wood colour.
   q=bell(n,.20 if j%2 else .26,(b+j)%2);p=-.14 if j%2==0 else .14
   add(music,z,q,.088*g,p);add(music,z+.055,q,.011*g,-p)
 # Tiny warm lower harmony, not environment sound or a borrowed song.
 if b%2==0:
  z=bt;i,g=state(z)
  if i not in (2,8,13,16,17):add(music,z,pad([root+24,root+27,root+31],min(1.05,4*BEAT)),.026*g,0)
# Original short instrumental bathroom motif, cheeky altered rhythm and
# progressively narrow-band PA colour. No speech, singing sample or source tune.
bath=[(405,69),(420,74),(433,76),(447,70),(466,72),(478,65),(491,74),(505,69),(516,76),(530,74)]
for j,(f,note) in enumerate(bath):
 q=soft_pluck(note,.24);p=-.15 if j%2==0 else .15
 if f>=512:q=peak(sosfilt(butter(2,[480,3500],btype='bandpass',fs=SR,output='sos'),q))
 add(music,f/60,q,.085,p);add(music,f/60+.046,q,.019,-p)
# Use interval gain shape to duck continuous score around meaningful contacts.
duck=np.ones(N,np.float32)
def gain_dip(f0,f1,depth=.45,edge=.04):
 a=round(f0*800);b=round(f1*800);k=round(edge*SR)
 a=max(0,a);b=min(N,b)
 if a>=b:return
 v=np.full(b-a,depth,np.float32);n=min(k,len(v)//2)
 if n:v[:n]=np.linspace(1,depth,n,endpoint=False);v[-n:]=np.linspace(depth,1,n,endpoint=True)
 duck[a:b]=np.minimum(duck[a:b],v)
for lo,hi,g in [(0,17,.30),(105,129,.27),(140,158,.30),(176,195,.30),(335,366,.28),(574,641,.25),(625,640,.17),(897,920,.29),(976,1101,.24),(1058,1079,.23),(1456,1498,.29),(1549,1629,.25),(1770,1794,.45),(2106,2144,.54),(2154,2210,.17),(2309,2345,.26),(2346,2359,0.)]:
 gain_dip(lo,hi,g)
music*=duck[:,None]
# Very short fade-out before final completely original authored picture stinger.
music[2346*800:]=0
# ---------------- Original synthetic action Foley ----------------
def tap(kind='normal'):
 d=.105;t=tsec(d);fr=500 if kind=='soft' else 1150 if kind=='switch' else 730
 y=.48*np.sin(2*np.pi*fr*t)*exp_env(t,.017,.0007)+.44*nband(len(t),1100,6500,rfx)*exp_env(t,.009,.0006)
 if kind=='switch':y+=.28*np.sin(2*np.pi*2480*t)*exp_env(t,.006,.0008)
 return peak(y*smooth_inout(t,d,.001,.012))
def airy(d=.24,colour='paper'):
 t=tsec(d);lo,hi={'paper':(580,5300),'cloth':(330,2700),'whoosh':(200,4100),'steam':(950,6550),'puff':(230,5200)}[colour]
 y=nband(len(t),lo,hi,rfx)
 if colour=='paper':env=(.6+.4*np.sin(2*np.pi*(12*t+8*t*t)))*np.sin(np.pi*t/d)**1.1
 else:env=np.sin(np.pi*t/d)**1.7
 return peak(y*env*smooth_inout(t,d,.004,.018))
def paper_land():
 t=tsec(.15);y=.58*nband(len(t),650,5400,rfx)*exp_env(t,.023,.001)+.21*np.sin(2*np.pi*305*t)*exp_env(t,.016,.001)
 y+=.24*nband(len(t),220,2100,rfx)*exp_env(t,.06,.004)
 return peak(y*smooth_inout(t,.15,.001,.018))
def fire_pop(d=.28):
 t=tsec(d);y=.13*nband(len(t),700,5900,rfx)*exp_env(t,.1,.005)
 for k in [0,.047,.103,.157]:
  s=round(k*SR);nn=min(len(t)-s,round(.055*SR))
  if nn>0:
   tt=np.arange(nn)/SR;y[s:s+nn]+=(.6*nband(nn,900,7500,rfx)+.25*np.sin(2*np.pi*(380+rfx.uniform(0,220))*tt))*exp_env(tt,.011,.001)*rfx.uniform(.32,1)
 return peak(y*smooth_inout(t,d,.001,.025))
def ring(k):
 d=.18;t=tsec(d);f=702+13*k;g=981-21*k
 y=(np.sin(2*np.pi*f*t)+.50*np.sin(2*np.pi*g*t)+.14*np.sin(2*np.pi*(2*f+.5*g)*t))*(.8+.2*np.sin(2*np.pi*10*t))
 return peak(y*smooth_inout(t,d,.012,.024))
def sparkle(m=88,d=.28):
 t=tsec(d);f=midi(m)
 y=(np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*1.59*f*t)*np.exp(-t/.06)+.18*np.sin(2*np.pi*2.21*f*t)*np.exp(-t/.04))*exp_env(t,.09,.004)
 return peak(y*smooth_inout(t,d,.003,.024))
def low_reveal():
 t=tsec(.24);f=240;ph=2*np.pi*(f*t-45*t*t)
 y=(np.sin(ph)+.35*np.sin(2*ph))*exp_env(t,.095,.005)
 return peak(y*smooth_inout(t,.24,.005,.02))
def liquid(d=.34):
 t=tsec(d);y=.12*nband(len(t),450,3500,rfx)*exp_env(t,.11,.004)
 for i,k in enumerate([0,.034,.071,.118,.181]):
  s=round(k*SR);nn=min(len(t)-s,round(.10*SR));tt=np.arange(nn)/SR
  if nn<=0:continue
  f=450+rfx.uniform(-140,200);ph=2*np.pi*(f*tt-800*tt*tt)
  y[s:s+nn]+=(.47*nband(nn,720,5200,rfx)+.27*np.sin(ph))*exp_env(tt,.028,.0015)*(.94-i*.13)
 return peak(y*smooth_inout(t,d,.003,.03))
def pa_crackle(d=.40):
 t=tsec(d);y=np.zeros(len(t))
 for k in [0,.033,.069,.112,.166,.222,.29,.345]:
  s=int(k*SR);nn=min(len(t)-s,round(.046*SR));tt=np.arange(max(0,nn))/SR
  if nn<=0:continue
  y[s:s+nn]+=nband(nn,590,4300,rfx)*exp_env(tt,.013,.0015)*rfx.uniform(.55,1.)
 y+=.075*np.sin(2*np.pi*460*t)*exp_env(t,.18,.005)
 return peak(y*smooth_inout(t,d,.001,.03))
def phone_floor():
 d=.17;t=tsec(d);y=.55*nband(len(t),700,5000,rfx)*exp_env(t,.009,.0007)
 y+=(.47*np.sin(2*np.pi*390*t)+.25*np.sin(2*np.pi*970*t))*exp_env(t,.027,.0014)
 y+=.30*np.sin(2*np.pi*145*t)*exp_env(t,.028,.0012)
 return peak(y*smooth_inout(t,d,.001,.02))
def comic_puff():
 # Harmless abstract stage flourish: softly brushed drum, air, tuned glass
 # partial, not a weapon blast or real event recording.
 d=.205;t=tsec(d);y=.44*nband(len(t),240,3800,rfx)*exp_env(t,.065,.007)+.33*np.sin(2*np.pi*(355*t-460*t*t))*exp_env(t,.07,.004)
 y+=.17*np.sin(2*np.pi*1250*t)*exp_env(t,.055,.006)
 return peak(y*smooth_inout(t,d,.004,.024))
cues=[]
def cue(f,typ,y,gain,pan,why,kind='diegetic original procedural Foley'):
 sample=f*800;shown=2*((f+1)//2);add(fx,f/60,y,gain,pan)
 cues.append({'id':f'TCH-{len(cues)+1:03d}','native_frame':f,'native_time_s':round(f/60,9),'onset_sample':sample,'first_generated_audible_local_sample':int(np.flatnonzero(np.abs(y)*gain>=1e-4)[0]),'generated_wave_peak':float(np.max(np.abs(y))*gain),'first_visible_even_native_frame':shown,'final_video_frame':shown//2,'onset_offset_before_first_visible_s':round((shown-f)/60,9),'sound':typ,'category':kind,'duration_samples':min(len(y),N-sample),'peak_gain_linear':gain,'pan':pan,'visible_cause':why})
# Sparse event-only effects, exact original display actions.
cue(0,'gentle fire fizz',fire_pop(.25),.125,-.08,'Opening animated flame/smoke above class desk; synthetic stylized crackle.')
cue(38,'soft reaction punctuation',low_reveal(),.060,0,'Lead frown/reaction changes while teacher roasts.','non-diegetic original comic punctuation')
cue(109,'campfire crackle 1',fire_pop(.33),.152,.04,'New outdoor stylized flame/log gag.')
cue(143,'campfire short pop',fire_pop(.22),.124,-.05,'Visible campfire and teacher bug-eyed comic reaction.')
cue(179,'campfire short crackle',fire_pop(.24),.115,.12,'Wide outdoor fire, watching students; no continuous ambience.')
cue(343,'tactile red-console switch',tap('switch'),.215,-.10,'Actual stock palm presses red console; ON AIR dims.')
cue(364,'wearable LED reveal',low_reveal(),.085,0,'Shot reveals already-lit wearable; not a switch/beep from prop.','non-diegetic original comic punctuation')
cue(415,'notes/hearts stylized accent',sparkle(84,.23),.083,-.05,'First animated original colored bathroom music notes/hearts.','non-diegetic original comic punctuation')
cue(512,'speaker note highlight',sparkle(83,.20),.070,.06,'Visible original PA waves and music symbols.','non-diegetic original comic punctuation')
cue(538,'actual camera whip',airy(.225,'whoosh'),.112,.12,'Continuous visual whip across whiteboard, window, classroom.','non-diegetic original camera punctuation')
for k,f in enumerate((578,596,614)):cue(f,'original two-tone incoming ring',ring(k),.166,.18,'Actual incoming phone visible; original nonstandard electronic pulse.')
cue(629,'phone connect click',tap('soft'),.183,.18,'Actual incoming call connects and phone subsequently turns to ear.')
cue(743,'class reaction hit',low_reveal(),.069,0,'Class visibly raises hands/recoils; no invented scream or laugh.','non-diegetic original comic punctuation')
cue(901,'paper stack rustle',airy(.19,'paper'),.103,-.08,'Teacher visibly moves real sheet stack before throw.')
for i,f in enumerate([981,984,987,990,993,996,999,1002,1005]):
 cue(f,f'paper {i+1} release flutter',airy(.13+(.015*(i%4)),'paper'),.096+(i%3)*.009,-.12+(i%4)*.08,'Unique real sheet release from approved R5 trajectory.')
# Original sheet IDs are indexed by original guard, not a fabricated landing.
for i,f in [(0,1038),(3,1048),(2,1052),(4,1055),(5,1061),(6,1069),(7,1078),(1,1080),(8,1089)]:
 cue(f,f'paper {i+1} actual floor contact',paper_land(),.123 if i==0 else .089+(i%3)*.011,-.17+(i%5)*.085,'First true support from current R5 physical guard; light paper tap.')
cue(1065,'first A grade glint',sparkle(86,.29),.128,.02,'Actual first red A appears after blank paper has landed.','non-diegetic original grade punctuation')
cue(1193,'optical emphasis',airy(.135,'whoosh'),.050,0,'Actual close optical push to student reaction, not a footstep.','non-diegetic original camera punctuation')
cue(1322,'bald-head glint',sparkle(87,.25),.091,.10,'Visible Principal eyewear/scalp light glint.','non-diegetic original glint punctuation')
cue(1392,'memory scalp star',sparkle(91,.27),.100,-.10,'Visible original star on scalp in warm flashback.','non-diegetic original glint punctuation')
cue(1463,'coffee recoil and liquid spray',liquid(.34),.223,.06,'Actual first authored visible mouth-to-air coffee droplets and recoil; no voice.')
cue(1481,'coffee droplet continuation',liquid(.11),.055,-.12,'Visible source-like authored residual coffee drips/stain beat.')
cue(1560,'red mic recognition',low_reveal(),.139,0,'Actual red wearable still lit when close insert reveals mistake.','non-diegetic original comic punctuation')
cue(1617,'pallor recognition sting',sparkle(76,.17),.061,0,'Actual expression/palette alarm begins; no breath/voice imitation.','non-diegetic original comic punctuation')
cue(1773,'raised sleeve fabric',airy(.20,'cloth'),.098,-.09,'Actual Lead stock shoulder and hand lift.')
cue(1903,'worried reaction accent',low_reveal(),.060,0,'Visual hard cut to fearful teacher; no voice.','non-diegetic original comic punctuation')
cue(2059,'class callback accent',low_reveal(),.070,0,'Class raises/expresses callback; no invented chorus voices.','non-diegetic original comic punctuation')
for k,f in enumerate((2109,2113,2118,2122,2126,2131,2135,2138)):
 cue(f,'new unique grade mark',sparkle((79,82,81,84,83,86,84,88)[k],.105),.071+(k==7)*.025,-.12+(k%4)*.08,'One additional actual grade visible; existing first A not retriggered.','non-diegetic original grade punctuation')
cue(2158,'PA electrical crackle',pa_crackle(.41),.186,.04,'Actual yellow original PA crackle begins and rings; no recorded speech.')
cue(2184,'continuous speaker-to-class whip',airy(.20,'whoosh'),.111,-.14,'Actual whip across built classroom toward surprised pupils.','non-diegetic original camera punctuation')
cue(2259,'Principal scalp glint payoff',sparkle(88,.23),.093,.06,'Same Principal in booth with actual scalp glint; callback.','non-diegetic original glint punctuation')
cue(2314,'phone leaves palm',airy(.16,'cloth'),.105,.16,'Original single phone first free, rotating as it falls.')
cue(2324,'phone true floor landing',phone_floor(),.235,.15,'Original single phone first stable landed floor contact.')
cue(2346,'harmless theatrical light-haze flourish',comic_puff(),.163,0,'Original warm flash and rising haze transition; abstract stage percussion only, no weapon sound.','non-diegetic original comic punctuation')
# Music and Foley retain score and action separation, no ambient noise layer.
# Prevent abrupt end or denormalized residue; preserve exact 1180/30 sample clock.
fade=np.ones(N,np.float32);tail=round(.012*SR);fade[-tail:]=np.linspace(1,0,tail,dtype=np.float32)
fx*=fade[:,None];music*=fade[:,None]
mix=music+fx
# Check source stems and conservative pre-master mixture peak.
def pcm16(name,x):
 assert x.shape==(N,2) and np.isfinite(x).all()
 assert np.max(np.abs(x))<1.,(name,float(np.max(np.abs(x))))
 wavfile.write(D/name,SR,np.rint(np.clip(x,-.999999,.999999)*32767).astype('<i2'))
pcm16('Teacher_original_phonk_score_stem.wav',music)
pcm16('Teacher_original_action_Foley_stem.wav',fx)
pcm16('Teacher_original_picture_sync_mix.wav',mix)
def hashp(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def st(x):return dict(peak=float(np.max(np.abs(x))),peak_dBFS=20*math.log10(max(1e-12,float(np.max(np.abs(x))))),rms=float(np.sqrt(np.mean(x*x))))
out={'source_native_count':SOURCE_NATIVE,'source_native_rate':60,'native_ordinal_range':[0,2358],'final_even_ordinal_policy':'0,2,...2358; output frame n shows native ordinal 2*n; exact continuous audio native cue f*800 samples, odd cue precedes first represented even by <=1/60 second','final_fps':30,'final_video_frames':OUTPUT_FRAMES,'sample_rate':SR,'stereo_channels':2,'exact_samples_per_channel':N,'duration_seconds':N/SR,'original_music':{'tempo_BPM':BPM,'tonal_center':'D minor with original chromatic color','generic_style':'phonk-inspired dry original metallic/FM plucks, saturated sine bass with controlled phone-audible harmonics, rhythm/noise, playful original instrumental bathroom phrase','composer':'Original procedural composition and synthesis for this project; no external songs, artist models, samples or voice','seed_score':539814,'seed_foley':812061,'sections':[dict(native_start=lo,native_end_exclusive=hi,label=name,score_level=g)for lo,hi,name,g in sections],'duck_windows_source_frames':[(0,17),(105,129),(140,158),(176,195),(335,366),(574,641),(625,640),(897,920),(976,1101),(1058,1079),(1456,1498),(1549,1629),(1770,1794),(2106,2144),(2154,2210),(2309,2345),(2346,2359)]},'foley_policy':'Original synthesized action-only sound events; no external recording or original soundtrack, no vocals/narration/laughter, no random footsteps, no ambient bed; stylized non-diegetic cues labeled separately; all contact timing from accepted actual picture/guard.', 'event_cues':cues,'pre_master_signal':{'music':st(music),'foley':st(fx),'mix':st(mix)},'files':{},'perceptual_listening':'not verified; no available audio playback perception in current environment'}
for nm in ('Teacher_original_phonk_score_stem.wav','Teacher_original_action_Foley_stem.wav','Teacher_original_picture_sync_mix.wav'):
 p=D/nm;out['files'][nm]=dict(sha256=hashp(p),bytes=p.stat().st_size)
(D/'audio_original_manifest.json').write_text(json.dumps(out,indent=2)+'\n')
print('Original score/foley cues',len(cues),'samples',N,'duration',N/SR,'pre-master',out['pre_master_signal'],flush=True)
