"""Episode-only object sounds. The double chest knock is a call and response."""
from pathlib import Path
import numpy as np
import soundfile as sf
from episodes import ep09v2_clock as clock
from mix_pass import mix

def build(path):
    sr=44100
    rng=np.random.default_rng(912)
    t=np.arange(sr)/sr
    def body(hz,decay,offset=0,slope=0):
        age=np.maximum(t-offset,0)
        return np.sin(2*np.pi*(hz*age+slope*age*age))*np.exp(-age/decay)
    def rustle(attack,tail,width,offset=0):
        x=rng.normal(size=len(t))
        window=np.hanning(width)
        x=np.convolve(x,window/np.linalg.norm(window),'same')
        age=np.maximum(t-offset,0)
        return x*np.minimum(age/attack,1)*np.exp(-age/tail)
    def put(key,w):
        sf.write(path/(key+'.wav'),w*.83/max(abs(w)),sr,subtype='PCM_24')
    put('shove',rustle(.001,.064,19)+body(114,.067,.013,-95)+.85*body(72,.11))
    put('skid',rustle(.035,.08,5)+.25*body(711,.048,.046,670))
    put('seat',body(77,.147,0,-49)+.51*body(139,.09,.027)+.45*rustle(.003,.066,28))
    put('slap',.84*rustle(.002,.041,9)+body(227,.031))
    put('foam',body(174,.108,.0,-240)+.46*body(312,.07,.013,-233)+.23*rustle(.002,.065,38))
    put('fold',sum(rustle(.003,.026,5+i,.014*i) for i in range(7)))
    put('swish',rustle(.097,.068,14))
    put('snatch',rustle(.04,.045,8)+.33*body(348,.052,.024,925)+.43*rustle(.001,.027,12,.105))
    put('step',rustle(.002,.029,23)+.85*body(103,.034)+.39*rustle(.001,.021,9,.039))
    put('hinge',body(967,.047,.01,-2190)*.29+rustle(.002,.06,15)+body(192,.08,.119))
    put('knock',body(169,.081,0,-52)+.61*body(279,.05,.002)+rustle(.001,.047,22)*.56)
    put('bump',body(301,.067,0,-172)+body(181,.1,.012,-125)+.43*rustle(.002,.037,12))
    put('click',body(732,.013)+.63*rustle(.0006,.012,7)+body(448,.015,.009))
    put('selfie',rustle(.001,.022,10)+body(343,.033)+rustle(.001,.024,6,.086)+body(221,.034,.094))
    put('flick',body(286,.055,0,845)+.39*rustle(.001,.02,6)+body(497,.026,.058,1280))
    put('cap',body(121,.11)+.59*body(614,.031)+rustle(.003,.043,19)*.55)
    put('brush',rustle(.13,.09,8)-.22*rustle(.052,.126,38,.058))

def timeline():
    events=[]
    def cue(f,name,level=-20,pan=0,length=12,speed=1):
        events.append((f,name,level,pan,length,0,speed))
    cue(0,'shove',-12,.17)
    cue(3,'startle',-18,-.17,12)
    cue(8,'skid',-22,-.24)
    cue(12,'swish',-26,.03)
    cue(21,'slap',-22,-.38)
    cue(23,'seat',-12,-.2)
    cue(34,'whimper',-21,-.24,15)
    for i,f in enumerate((40,62,76)):cue(f,'foam',-15-3*i,.12+i*.08,14,1+i*.08)
    cue(58,'chuckle',-21,.32,15,.95)
    cue(87,'brush',-32,.23)
    cue(98,'fold',-29,.22,8,.82)
    cue(105,'swish',-25,.19,11,.83)
    cue(129,'inhale',-21,-.23,14)
    cue(150,'brush',-31,-.07)
    cue(153,'oh',-22,-.27,10)
    cue(164,'snatch',-17,.13)
    cue(172,'gasp',-19,-.32,16)
    cue(180,'giggle',-19,.21,16)
    cue(194,'cap',-16,.25)
    cue(204,'laugh_teasing',-18,.32,21,.96)
    cue(218,'seat',-18,.34,13,1.37)
    cue(221,'laugh_mocking',-19,.15,19)
    for i,f in enumerate((240,260,280)):cue(f,'swish',-23+i*.5,0,12,1.4-i*.28)
    cue(245,'laugh_short',-21,.19,14)
    cue(265,'giggle',-20,.24,12,1.09)
    cue(294,'sniff',-18,-.22,17)
    cue(310,'hinge',-27,-.21,14,.77)
    cue(321,'slap',-18,-.11,10,.79)
    cue(326,'sigh',-21,-.18,18)
    for a,b in [(57,82),(339,362),(439,459),(591,621),(1070,1106)]:
        for i,f in enumerate(range(a,b,7)):
            cue(f,'step',-27 if a!=591 else -24,.24*(-1)**i,6,.89+.06*(i%3))
    cue(355,'brush',-31)
    for f,db,p in [(373,-22,0),(427,-20,.06),(458,-17,.27),(507,-19,.25),
                   (568,-15,-.28),(772,-17,-.19),(969,-24,.09)]:
        cue(f,'knock',db,p,10,.97)
        cue(f+(10 if f==772 else 12 if f==427 else 15 if f==969 else 11),'knock',db-1,p,10,1.04)
    cue(405,'bump',-19)
    cue(413,'laugh_light',-23,0,10)
    cue(450,'fold',-29,.27,9,1.27)
    cue(477,'brush',-31,.23)
    cue(494,'selfie',-18,-.27)
    cue(499,'oh',-22,.31,8)
    cue(522,'brush',-28,.22)
    cue(535,'selfie',-19,-.27,11,1.18)
    cue(541,'disappointed',-21,.26,16)
    cue(584,'gasp',-20,.21,13,1.04)
    cue(602,'swish',-24,.05)
    cue(626,'brush',-31,.19)
    cue(641,'sigh',-22,-.21,17,.89)
    cue(666,'fold',-29,.25,11)
    cue(685,'brush',-28,.26)
    cue(695,'cap',-23,.19,12,1.25)
    cue(709,'swish',-27,.25)
    cue(716,'seat',-22,.19,9,1.27)
    cue(718,'fold',-28,.39)
    cue(728,'brush',-32,.14)
    cue(747,'inhale',-22,-.21,13)
    cue(761,'sniff',-21,-.19,10,1.15)
    cue(795,'bump',-14)
    cue(799,'laugh_joy',-18,.15,19)
    cue(812,'fold',-26,.26,9,1.22)
    cue(825,'swish',-29,-.14)
    cue(837,'cap',-21,-.21,10,.93)
    cue(854,'fold',-23,-.15,10)
    cue(861,'surprise',-22,.2,9)
    cue(871,'flick',-19,-.07)
    cue(875,'giggle',-18,.17,16)
    cue(891,'click',-16,.11,6)
    cue(910,'oh',-19,-.19,12)
    cue(926,'brush',-27,-.12)
    cue(933,'laugh_joy',-17,-.15,18,1.08)
    cue(952,'click',-17,.26,6,1.2)
    cue(958,'swish',-24,0,10,1.4)
    cue(978,'laugh_light',-22,.15,12,1.07)
    cue(994,'brush',-28,0,11)
    cue(1035,'swish',-18,0,15,.83)
    cue(1041,'laugh_group',-21,0,27,.93)
    cue(1075,'brush',-25,.22,15)
    cue(1089,'cap',-24,.22,12,1.35)
    cue(1097,'disappointed',-20,.3,17)
    for i,f in enumerate((1124,1140,1150)):cue(f,'flick',-22-i,.18*(-1)**i,9,.88+.11*i)
    cue(1130,'laugh_light',-21,-.14,14)
    cue(1148,'laugh_group',-18,0,22,1.07)
    return events

if __name__=='__main__':
    for key in ['Jax-Audio-Royalty-Funk.zip','Royalty-3-Mixes.zip']:
        if not (Path('.inputs')/key).is_file():raise FileNotFoundError('Missing authorized library: '+key)
    path=Path('studio/foley/ep09v2')
    path.mkdir(parents=True,exist_ok=True)
    build(path)
    mix('ep09v2',clock,timeline(),[(0,.33),(37,.43),(115,.46),(148,.24),(180,.46),(240,.42),
        (293,.26),(354,.38),(371,.24),(456,.37),(527,.32),(558,.18),(589,.34),(634,.26),(688,.31),
        (724,.19),(770,.21),(796,.4),(852,.34),(891,.28),(921,.46),(990,.34),(1006,.25),(1035,.5),
        (1090,.39),(1121,.43),(1155,.31),(1169,0)])
