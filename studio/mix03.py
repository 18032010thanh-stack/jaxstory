from library.audio import *
import sys
out=Path('out');out.mkdir(exist_ok=True)
music,lib=stems()
N=1134*1470
cues=[]
fx,voice=np.zeros((2,N,2))
music=music[4*1470:4*1470+N].copy()
assert len(music)==N
time=np.arange(N)/S
music*=np.interp(time,[0,.08,2.63,3.24,37.21,1134/30],[0,.73,1.055,1.,1.,0])[:,None]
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
say(97,'laugh_teasing',-15);say(116,'giggle',-16)
for f in (133,160):sound(f,'raise_phone',-19)
say(151,'laugh_confident',-18);say(172,'laugh_mocking',-16)
sound(186,'flip',-21);sound(201,'tap_1',-15)
sound(214,'thump',-16);say(217,'disappointed');say(240,'wail')
sound(258,'wind',-20);chime(263,1175,-20);chime(267,1568,-21)
for f in [264,272,280,288,296,304,312,320,328,382,389,396,403,410,419,426,433,440,447]:
 sound(f,'push_up',-25)
sound(301,'swipe',-25)
say(317,'whimper',-19,.38);say(338,'oh',-17,-.32)
say(350,'sob',-17);say(370,'sniff',-18)
sound(380,'wind',-22);chime(394,1175,-22);chime(400,880,-23);sound(406,'brush',-21)
say(419,'surprise',-17);sound(425,'grow',-24)
say(449,'gasp',-16);say(462,'laugh_loud',-18)
sound(470,'phone',-22);sound(479,'hit',-18);say(484,'startle')
sound(495,'fall',-19);say(504,'inhale');sound(518,'swipe',-15)
sound(528,'thump',-16);say(533,'grunt',-19);say(548,'relieved',-16)
sound(568,'brush',-22);chime(590,1175,-20);chime(594,1568,-21)
say(602,'chuckle',-18)
sound(616,'raise_phone',-18)
for f,key,hz in [(651,'tap_1',1319),(677,'tap_2',1568)]:
 sound(f,key,-16);chime(f,hz,-19)
say(688,'laugh_joy',-15);sound(735,'raise_phone',-19)
sound(776,'tap_1',-16);sound(779,'wind',-20);say(803,'gasp')
for f,hz in [(810,880),(820,1046),(827,1175),(832,1319),(836,1568)]:chime(f,hz,-23)
sound(844,'count_up',-20)
assert abs(len(lib['click_run'])/S-1.423)<.002
sound(881,'click_run',-14)
sound(924,'reveal',-13);chime(924,2093,-20);say(929,'laugh_party',-15)
say(962,'shock',-14);say(977,'gasp',-16)
for f in (990,1000,1010,1020,1030):sound(f,'bow',-22)
sound(1045,'swipe',-19);sound(1068,'boom',-16);sound(1068,'pop',-14)
say(1073,'final_laugh',-14)
mix=voice+fx+music
x=np.abs(mix);mix=np.sign(mix)*np.where(x<.66,x,.66+.13*np.tanh((x-.66)/.13))
for name,data in [('mix',mix),('music',music),('reactions',voice),('effects',fx)]:
 sf.write(out/(name+'.flac'),data,S,subtype='PCM_24')
json.dump(dict(clip_count=len(lib),music_start_frame=4,music_speed=.82,original_pitch=False,cues=sorted(cues,key=lambda x:x['frame'])),open(out/'audio.json','w'),indent=2)
