"""Zero Budget. Original cue sheet and practical miniature sound design at 30 fps."""
from episodes.ep05_clock import END,CLICK,REVEAL
from library.audio import stems,S
from pathlib import Path
import numpy as np,soundfile as sf,json

music,bank=stems()
hop=S//30
n=END*hop
out=Path('out')
out.mkdir(exist_ok=True)
cues=[]
channels={name:np.zeros((n,2)) for name in ('effects','reactions')}
rng=np.random.default_rng(205)
def write(frame,name,signal,db,pan,track='effects',speed=1):
    i=frame*hop
    x=signal[:(CLICK-frame if frame<CLICK else END-frame)*hop].copy()
    if name!='click_run':
        k=min(1186,len(x)//4)
        x[:64]*=np.linspace(0,1,64)
        x[-k:]*=np.linspace(1,0,k)
    rms=np.sqrt(np.max(np.convolve(x[::15]**2,np.ones(172)/172,'same')))
    gain=min(10**(db/20)/max(rms,1e-7),.63/np.max(np.abs(x)))
    channels[track][i:i+len(x)]+=x[:,None]*gain*np.sqrt([1-pan,1+pan])
    cues.append(dict(frame=frame,clip=name,pan=pan,track=track,target_db=db,speed=speed,samples=len(x)))
def fx(f,key,db=-19,pan=0,length=19,rate=1.,track='effects'):
    x=bank[key]
    if x.ndim==2:x=x.mean(axis=1)
    if rate!=1:x=np.interp(np.arange(0,len(x),rate),np.arange(len(x)),x)
    write(f,key,x[:hop*length],db,pan,track,rate)
def react(f,key,pan=0,db=-17,length=23,rate=1.):
    fx(f,key,db,pan,length,rate,'reactions')
def foley(f,name,frames,db,pan=0):
    t=np.arange(hop*frames)/S
    v=t/t[-1]
    white=rng.normal(size=len(v))
    def tone(hz):return np.sin(2*np.pi*np.cumsum(np.broadcast_to(hz,v.shape))/S)
    if name=='horn':
        x=(tone(384-42*v)+.62*tone(485-52*v)+.29*tone(791-83*v))*np.minimum(1,np.sin(np.pi*v)*4)
    elif name=='motor':
        x=(tone(105+68*np.sin(np.pi*v))+.77*tone(215+144*np.sin(np.pi*v))+.73*np.convolve(white,np.ones(21)/5,'same'))*np.sin(np.pi*v)**1.8
    elif name=='titan':
        x=tone(44+87*np.exp(-t*20))*np.exp(-6*t)+.32*np.convolve(white,np.ones(53)/8,'same')*np.exp(-5*t)
    elif name=='box':
        x=(.73*white+.26*tone(128)+.22*tone(228))*(np.sin(97*t+17*np.sin(70*t))**8+.14)*np.exp(-2*v)
    elif name=='squeak':
        x=(tone(594+356*np.sin(8*v))+.51*tone(1188+712*np.sin(8*v)))*np.sin(np.pi*v)**.65
    elif name=='launch':
        x=(tone(342+970*v**2)+.15*tone(670+1910*v**2)+.62*white)*np.sin(np.pi*v)**.61
    elif name=='snap':
        x=(white+.43*tone(1617)+.82*tone(733))*np.exp(-82*t)+.33*white*np.exp(-161*abs(t-.058))
    elif name=='treads':
        x=(np.convolve(white,np.ones(23)/5,'same')+.7*tone(91+22*v))*(.2+np.sin(45*t)**12)*np.sin(np.pi*v)
    elif name=='chirp':x=tone(1090+210*(v>.55))*np.sin(np.pi*v)**.4
    else:raise KeyError(name)
    write(f,name,x,db,pan)

# An oncoming cab, a descending sole and a short cardboard crunch at the cut in scale.
foley(0,'motor',45,-23,.33)
foley(4,'horn',8,-23,.29)
foley(13,'horn',5,-24,.49)
foley(9,'motor',49,-26,-.61)
fx(26,'wind',-27,.61,19,1.18)
foley(37,'titan',31,-25,.07)
fx(41,'wind',-20,.15,23,.79)
foley(58,'titan',27,-18,.25)
foley(61,'box',18,-18,.3)
fx(69,'boom',-14,.13,19,.83)
foley(70,'titan',17,-19)
fx(76,'swipe',-19,0,15,1.03)
react(84,'gasp',-.55,-18,13)
react(92,'laugh_mocking',.2,-16,19)
fx(108,'brush',-21,-.36,12)
fx(115,'raise_phone',-23,-.33,8,.8)
foley(121,'box',18,-16,-.32)
foley(126,'box',13,-20,.32)
fx(134,'drop',-22,.21,12)
react(133,'chuckle',.39,-18,13)
fx(146,'phone',-22,0,12)
react(158,'sniff',0,-17,17)
react(181,'laugh_deep',-.43,-17,26)
react(193,'laugh_loud',.42,-17,22)
foley(218,'box',14,-22,.25)
react(224,'whimper',-.11,-18,16)
react(240,'sigh',-.07,-19,18)
foley(256,'chirp',4,-23,.16)
foley(268,'chirp',4,-23,.16)
react(272,'oh',-.08,-16,14)
fx(292,'tap_1',-19,0,6)
foley(297,'motor',18,-25)
fx(318,'hit',-21,0,10,.84)
react(322,'giggle',0,-19,18,.91)
fx(348,'grow',-24,0,14,1.21)
fx(357,'bell_7',-16,0,21)
react(363,'relieved',0,-20,15)

# The same paper sound now means making things. Accents land as Jax fits each part.
foley(380,'box',19,-21,.31)
fx(406,'thump',-16,.18,9,1.21)
fx(410,'bell_2',-21,.16,12)
foley(423,'box',13,-20,-.18)
fx(445,'tap_2',-16,0,8)
fx(448,'bell_4',-20,0,16)
foley(458,'treads',36,-19,.23)
foley(485,'snap',5,-18,-.5)
fx(496,'flip',-20,0,13)
fx(506,'tap_1',-23,-.31,5)
fx(513,'tap_1',-23,.1,5,1.21)
fx(521,'tap_2',-17,.37,7)
fx(524,'bell_6',-20,.31,11)

# Trailer. A short callback to the horn, followed by the oversized laugh.
fx(535,'giant',-19,0,28)
foley(537,'horn',6,-24,.24)
foley(552,'titan',35,-17,.25)
foley(563,'box',12,-18,.36)
fx(569,'boom',-14,0,24,.74)
react(587,'laugh_bass',0,-16,33,.78)
foley(622,'treads',42,-17,-.18)
fx(647,'grow',-23,.25,17,1.47)
foley(665,'snap',7,-18)
fx(667,'puff',-15,0,14)
foley(668,'launch',25,-20)
fx(693,'pop',-15,0,9)
foley(696,'squeak',14,-16)
react(712,'panic',0,-18,17)
react(727,'laugh_joy',0,-17,24)
react(736,'giggle',-.48,-19,19)
react(745,'laugh_group',.27,-19,26)
fx(808,'phone',-21,0,9)
for i in range(3):fx(810+i*6,'bell_'+str(3+2*i),-19,(-.35,.35,-.35)[i],14)

# The click recording runs once, followed by the payoff and an on-set slate.
react(830,'inhale',0,-18,20)
fx(847,'grow',-21,0,28)
fx(802,'tap_1',-16,0,5)
fx(805,'swipe',-19,.26,13)
fx(CLICK,'click_run',-14,0,29,1.5)
fx(REVEAL,'reveal',-14,0,35)
fx(REVEAL,'bell_9',-19,0,23)
react(924,'laugh_light',0,-18,24)
for i in range(6):fx(953+i*5,'thump',-24,(-1)**i*.4,6,1.68)
react(962,'surprise',-.36,-17,16)
react(984,'oh',.38,-18,15)
fx(1006,'swipe',-21,0,14)
foley(1013,'box',14,-18,-.24)
foley(1017,'box',15,-18,.24)
react(1026,'chuckle',0,-19,17)
react(1046,'shock',.32,-17,15)
react(1061,'grunt',-.38,-19,19)
foley(1070,'squeak',9,-23,.3)
react(1087,'final_laugh',0,-17,28)
foley(1104,'snap',9,-13)

levels=np.interp(np.arange(n)/hop,
 [0,49,69,82,205,223,297,341,358,514,540,670,691,707,750,831,861,900,908,1081,1102,1116],
 [.74,.87,.65,1.,1.,.67,.69,.87,1.05,1.02,.86,.95,.61,.72,1.,1.,.72,.72,1.06,1.,.76,0.])
bed=music[:n]*levels[:,None]
raw=bed+channels['effects']+channels['reactions']
mix=np.sign(raw)*np.where(abs(raw)<.69,abs(raw),.69+.175*np.tanh((abs(raw)-.69)/.175))
def dbfs(x):return round(10*np.log10(np.mean(x*x)+1e-12),2)
for key,x in dict(channels,music=bed,mix=mix).items():sf.write(out/(key+'.flac'),x,S,subtype='PCM_24')
report=dict(clip_count=len(bank),music_start_frame=0,music_in=0,first_frame_dbfs=dbfs(bed[:hop]),
            music_speed=.82,original_pitch=False,cues=sorted(cues,key=lambda c:c['frame']),peak=float(np.max(abs(mix))),
            sections=[(i,dbfs(mix[i*hop:(i+30)*hop])) for i in range(0,END,30)])
(out/'audio.json').write_text(json.dumps(report,indent=2))
