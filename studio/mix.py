from library.audio import *
import sys
out=Path('out');out.mkdir(exist_ok=True)
music,lib=stems()
N=743*1470
cues=[]
fx,voice=np.zeros((2,N,2))
music=music[268*1470:268*1470+N].copy()
assert len(music)==N
time=np.arange(N)/S
music*=np.interp(time,[0,.08,2.63,3.24,24.27,743/30],[0,.73,1.055,1.,1.,0])[:,None]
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
for i,(f,hz) in enumerate(zip([5,14,23,30,38,45,51,57,63],[523,587,659,698,784,880,988,1046,1175])):chime(f,hz,-24+i*.42)
say(35,'laugh_light',-20)
sound(86,'swipe',-18);sound(94,'hit',-12);say(96,'startle',-15)
sound(113,'fall',-16);sound(121,'drop',-19);say(130,'oh');say(145,'whimper')
say(162,'laugh_teasing',-15);say(191,'laugh_mocking',-15,-.11);sound(191,'raise_phone',-21)
say(218,'giggle',-15,.11);sound(218,'raise_phone',-21)
sound(243,'flip',-20);sound(257,'tap_1',-16);say(261,'laugh_confident',-16)
sound(279,'thump',-17);say(281,'disappointed')
say(297,'wail',-15);say(321,'sniff',-18)
sound(327,'wind',-21)
for f in range(332,364,7):sound(f,'push_up',-24)
say(362,'surprise');say(375,'laugh_loud',-16);sound(377,'raise_phone',-17)
say(402,'laugh_short');sound(418,'brush',-22);say(432,'relieved',-16)
for f in [453,486]:sound(f,'raise_phone',-18);sound(f+6,'puff',-19)
say(462,'chuckle',-18);say(496,'laugh_joy',-17);say(518,'panic',-15)
for f,key,hz in [(551,'tap_1',1319),(571,'tap_2',1568)]:
 sound(f,key,-18);chime(f,hz,-21)
sound(580,'count_up',-21);say(584,'laugh_group',-18)
assert len(lib['click_run'])==round(1.423*S) or abs(len(lib['click_run'])/S-1.423)<.002
sound(617,'click_run',-14)
sound(660,'reveal',-13);chime(660,2093,-20);say(666,'laugh_party',-15)
say(686,'shock',-14);say(698,'gasp',-15)
for f in (710,720,730):sound(f,'bow',-22)
say(724,'final_laugh',-15)
mix=voice+fx+music
x=np.abs(mix);mix=np.sign(mix)*np.where(x<.66,x,.66+.13*np.tanh((x-.66)/.13))
for name,data in [('mix',mix),('music',music),('reactions',voice),('effects',fx)]:
 sf.write(out/(name+'.flac'),data,S,subtype='PCM_24')
json.dump(dict(clip_count=len(lib),music_start_frame=268,music_speed=.82,original_pitch=False,cues=sorted(cues,key=lambda x:x['frame'])),open(out/'audio.json','w'),indent=2)
