from library.audio import *
import sys
out=Path('out');out.mkdir(exist_ok=True)
music,lib=stems()
from episodes.ep04_clock import END,CLICK,REVEAL
N=END*1470
cues=[]
fx,voice=np.zeros((2,N,2))
music=music[:N].copy()
assert len(music)==N
time=np.arange(N)/S
music*=np.interp(time,[0,1.28,2.5,END/30-.48,END/30],[.82,1.,1.,1.,0])[:,None]
opening_db=round(20*np.log10(np.sqrt(np.mean(music[:1470]**2))+1e-10),2)
assert opening_db>-60,opening_db
def sound(f,key,db=-18,pan=0,vox=False,source=None):
 x=lib[key] if source is None else source
 if x.ndim==2:x=x.mean(axis=1)
 pos=f*1470;x=x[:N-pos]
 rms=np.sqrt(np.convolve(x[::15]**2,np.ones(220)/220,mode='same').max())
 gain=min(10**(db/20)/max(1e-7,rms),.58/abs(x).max())
 target=voice if vox else fx
 target[pos:pos+len(x)]+=x[:,None]*gain*np.sqrt([1-pan,1+pan])
 cues.append(dict(frame=f,clip=key,seconds=round(f/30,4),target_db=db))
def say(f,key,db=-16,pan=0):sound(f,key,db,pan,True)
def chime(f,hz,db):
 t=np.arange(round(.50*S))/S
 p=t*2*np.pi*hz
 y=(np.sin(p)+.25*np.sin(p*2.01)+.10*np.sin(p*3.99))*np.minimum(1,t*460)*np.exp(-11*t)*np.minimum(1,(.5-t)*100)
 sound(f,'ding_'+str(hz),db,source=y)

# Timed action cues and two original Foley textures.
rng=np.random.default_rng(47)
def burst(f,key,duration,db):
 t=np.arange(int(duration*S))/S
 y=rng.standard_normal(len(t))
 y=np.convolve(y,np.ones(11)/11,'same')
 env=np.minimum(t*70,1)*(1-t/duration)**2
 if key=='splash':
  for i in range(25):
   d=np.maximum(0,t-i*.018)
   y+=np.sin((440+rng.uniform(70,800)+1450*d)*d*2*np.pi)*np.exp(-d*42)
 else:y*=.6+.4*np.sin(t*105)
 sound(f,key,db,source=y*env)
for f,key in [(0,'laugh_teasing'),(20,'whimper'),(45,'giggle'),(65,'laugh_mocking'),(88,'startle'),
              (99,'laugh_group'),(126,'choke_up'),(145,'sniff'),(178,'grunt'),(211,'laugh_light'),
              (258,'inhale'),(274,'panic'),(338,'sigh'),(376,'oh'),(433,'chuckle'),
              (486,'disappointed'),(531,'startle'),(548,'laugh_joy'),(592,'gasp'),(627,'startle'),(660,'laugh_short'),
              (740,'relieved'),(762,'giggle'),(796,'laugh_mocking'),(943,'laugh_confident'),(986,'shock'),
              (1011,'gasp'),(1052,'panic'),(1105,'laugh_joy')]:
 say(f,key,-17 if f!=0 else -15,.12*np.sin(f))
for f,key,db in [(40,'raise_phone',-22),(52,'raise_phone',-22),(91,'swipe',-24),
                 (151,'brush',-23),(183,'boom',-18),(198,'wind',-19),(263,'puff',-15),(271,'grow',-15),
                 (282,'wobble',-18),(321,'flip',-22),(338,'thump',-18),(356,'flip',-22),(375,'pop',-18),(386,'swipe',-22),(450,'wind',-21),
                 (556,'swipe',-21),(605,'wobble',-18),(697,'tap_1',-16),(752,'wind',-19),
                 (758,'raise_phone',-21),(819,'flip',-21),(848,'count_up',-20),(1029,'drop',-16),
                 (1032,'drop',-17),(1045,'swipe',-18),(1091,'pop',-18)]:
 sound(f,key,db)
for f in range(396,427,6):
 sound(f,'tap_1',-20+(f%4)*.5)
for f in (463,510):sound(f,'flip',-20)
sound(484,'thump',-17)
sound(531,'hit',-19)
sound(544,'thump',-18)
for f in [55,67,203,216,375,427,546,722,731,967,1093,1104,1114,1123,1130]:
 chime(f,740+f%7*135,-23 if f!=967 else -16)
for f in [137,145,153,760,769,779,789,1057,1063,1069,1075,1081,1087]:
 sound(f,'push_up',-26)
burst(239,'slurp',.67,-24)
burst(585,'splash',.56,-20)
burst(623,'splash',.76,-16)
assert abs(len(lib['click_run'])/S-1.423)<.002
sound(CLICK,'click_run',-14)
sound(REVEAL,'reveal',-13)
chime(REVEAL,2093,-20)

mix=voice+fx+music
x=np.abs(mix);mix=np.sign(mix)*np.where(x<.66,x,.66+.13*np.tanh((x-.66)/.13))
for name,data in [('mix',mix),('music',music),('reactions',voice),('effects',fx)]:
 sf.write(out/(name+'.flac'),data,S,subtype='PCM_24')
json.dump(dict(clip_count=len(lib),music_start_frame=0,music_in=0,first_frame_dbfs=opening_db,music_speed=.82,original_pitch=False,cues=sorted(cues,key=lambda x:x['frame'])),open(out/'audio.json','w'),indent=2)
