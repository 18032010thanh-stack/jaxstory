from library.audio import *
import sys
out=Path('out');out.mkdir(exist_ok=True)
music,lib=stems()
from episodes.ep03v2_clock import END,CLICK,REVEAL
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
for j,hz in enumerate([880,1046,1319]):chime([0,14,27][j],hz,-21+j)
say(11,'laugh_light',-20)
sound(51,'swipe',-22);sound(59,'puff',-17);sound(65,'wobble',-21);say(79,'oh')
say(88,'laugh_teasing',-15,-.16);say(104,'giggle',-16,.18)
for f in [120,142]:sound(f,'raise_phone',-19)
say(124,'laugh_confident',-17);say(148,'laugh_mocking',-17)
sound(165,'flip',-21);sound(181,'tap_1',-15)
sound(183,'thump',-17);say(197,'disappointed');say(215,'wail')
sound(245,'wind',-20);say(248,'laugh_party',-20);say(259,'laugh_group',-21,.16)
# A short double shutter. Separate from the unedited audience click run.
rng=np.random.default_rng(1783)
u=np.arange(round(.119*S))/S
click=rng.normal(0,1,len(u))
click=np.diff(click,prepend=0)*(.62*np.exp(-130*u)+np.exp(-138*np.abs(u-.056)))
for i,f in enumerate([249,257,271,279,291,302]):
 sound(f,'camera_shutter',-21 if f<268 else -19,.24*(-1)**i,source=click)
chime(295,2093,-20)
sound(310,'wind',-23)
for f in [313,321,329,337,345,353,361,370,380,427,433,439,445,451,457,463,469,475,481,582,590,598,606,614,622,630,638,646]:
 sound(f,'push_up',-26)
say(336,'whimper',-17,.37);say(356,'sob',-16);say(370,'sniff',-17)
sound(379,'raise_phone',-18);chime(389,1175,-22)
say(405,'surprise',-15);say(418,'gasp',-17)
sound(430,'swipe',-19);say(453,'giggle',-19)
sound(475,'raise_phone',-18);say(483,'laugh_loud',-19)
sound(502,'phone',-22);sound(512,'wobble',-21)
sound(531,'swipe',-18);sound(539,'hit',-16);say(543,'startle',-16)
sound(549,'fall',-20);sound(565,'drop',-18,-.3);sound(568,'drop',-18,.3)
say(575,'oh',-17);sound(587,'wind',-21)
say(618,'sniff',-19);sound(643,'brush',-21);say(651,'relieved',-16)
chime(663,1175,-21);say(675,'chuckle',-18)
sound(686,'raise_phone',-19)
for f,key,hz in [(722,'tap_1',1319),(752,'tap_2',1568)]:
 sound(f,key,-16);chime(f,hz,-19)
say(768,'laugh_joy',-16);sound(796,'raise_phone',-19)
sound(816,'tap_1',-16);sound(819,'wind',-20);say(830,'gasp')
for f,hz in [(823,880),(830,1046),(836,1175),(841,1319),(845,1568)]:chime(f,hz,-23)
sound(848,'count_up',-20)
assert abs(len(lib['click_run'])/S-1.423)<.002
sound(CLICK,'click_run',-14)
sound(REVEAL,'reveal',-13);chime(REVEAL,2093,-20);say(934,'laugh_party',-15)
say(975,'shock',-14);say(994,'gasp',-16)
for f in range(1014,1079,10):sound(f,'bow',-22)
for i,f in enumerate([948,967,1013,1040,1052,1062,1070,1077,1083,1088]):
 chime(f,1175+88*i,-24)
sound(1086,'swipe',-19);sound(1104,'boom',-16);sound(1104,'pop',-15)
say(1108,'final_laugh',-14)
mix=voice+fx+music
x=np.abs(mix);mix=np.sign(mix)*np.where(x<.66,x,.66+.13*np.tanh((x-.66)/.13))
for name,data in [('mix',mix),('music',music),('reactions',voice),('effects',fx)]:
 sf.write(out/(name+'.flac'),data,S,subtype='PCM_24')
json.dump(dict(clip_count=len(lib),music_start_frame=0,music_in=0,first_frame_dbfs=opening_db,music_speed=.82,original_pitch=False,cues=sorted(cues,key=lambda x:x['frame'])),open(out/'audio.json','w'),indent=2)
