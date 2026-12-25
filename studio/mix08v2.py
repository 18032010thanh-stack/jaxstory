"""Photo Day. Episode-local foley generated on the Actions runner."""
from pathlib import Path
import numpy as np
import soundfile as sf
from episodes import ep08v2_clock as clock
from mix_pass import mix

def make_foley(folder):
    sr=44100
    rng=np.random.default_rng(8052)
    t=np.arange(sr*2)/sr
    def hit(begin,hz,decay,body,texture,grain=3,slide=0):
        age=np.maximum(t-begin,0)
        env=(1-np.exp(-age*1800))*np.exp(-age/decay)
        r=rng.standard_normal(len(t))
        noise=np.convolve(r,np.ones(grain)/np.sqrt(grain),'same')
        phase=2*np.pi*(hz*age+slide*age**2)
        return env*(body*(np.sin(phase)+.28*np.sin(1.89*phase))+texture*noise)
    def write(key,v):
        out=folder/(key+'.wav')
        if out.exists():raise FileExistsError(out)
        sf.write(out,.85*v/max(abs(v)),sr,subtype='PCM_24')
    write('shoulder',hit(0,128,.065,.68,.85,13,-84)+hit(.016,58,.091,.94,.28,47))
    write('floor',hit(0,75,.13,.8,.48,23,-47)+hit(.043,132,.057,.53,.6,36))
    write('sole',hit(.01,791,.055,.18,.54,5,843)+hit(.048,124,.062,.53,.27,27))
    write('paper',sum(hit(i*.022,610,.023,.02,.15+i*.09,2+i%5) for i in range(8)))
    # A light, aperiodic brush across cloth. Keep it behind the actor's breath.
    cloth=rng.standard_normal(len(t))
    soft=np.convolve(cloth,np.hanning(12)/5.5,'same')
    grain=soft-np.convolve(soft,np.hanning(54)/26.5,'same')
    write('cotton',grain*(np.exp(-((t-.09)/.056)**2)+.41*np.exp(-((t-.165)/.042)**2)))
    write('caster',sum(hit(.123*i,146,.045,.45,.27,14)+hit(.125*i+.04,958,.031,.16,.07,7,-1612) for i in range(9)))
    write('broom',hit(0,435,.041,.74,.19,6)+hit(.024,746,.048,.47,.32,8)+hit(.093,189,.12,.35,.26,15))
    write('shutter',sum(hit(a,b,c,.31,.74,g) for a,b,c,g in [(0,806,.021,2),(.018,187,.031,7),(.094,554,.018,2),(.116,210,.05,9)]))
    write('glass',hit(0,1120,.018,.36,.53,4)+hit(.009,326,.029,.44,.1,6))
    write('timer',hit(0,1350,.034,.32,.018,4))
    write('wheelstop',hit(0,410,.071,.3,.28,9,854)+hit(.068,99,.079,.52,.21,36))
    write('rush',hit(0,290,.19,.035,.54,23,-207)*np.minimum(1,t*8))
    write('print',sum(hit(i*.048,570,.044,.12,.5,5+i) for i in range(8)))

def score():
    cues=[]
    def cue(f,clip,db=-20,pan=0,length=13,speed=1):
        trim={'cotton':-13,'paper':-7,'print':-11,'shutter':-5,'glass':-7,
              'caster':-6,'sole':-5,'rush':-6,'wheelstop':-4,'timer':-3,'broom':-4}
        cues.append((f,clip,db+trim.get(clip,0),pan,length,0,speed))
    cue(0,'shoulder',-12,.22)
    cue(3,'startle',-17,-.18,16)
    cue(8,'sole',-17,-.22)
    cue(16,'cotton',-21,-.3)
    cue(22,'floor',-12,-.18)
    cue(26,'paper',-18,-.12)
    cue(35,'paper',-23,.09,9,.74)
    cue(43,'whimper',-20,-.21,20)
    cue(57,'gasp',-18,-.34)
    cue(71,'caster',-26,-.29,13,.72)
    cue(80,'chuckle',-18,.29,15)
    cue(96,'rush',-21)
    cue(111,'sole',-13,.16,10,.83)
    cue(117,'oh',-19,-.23)
    cue(135,'paper',-18)
    cue(153,'giggle',-17,.21,17)
    cue(168,'broom',-14,.32)
    cue(180,'paper',-25)
    cue(190,'laugh_teasing',-19,.27,20)
    cue(202,'shutter',-13,.15,7,1.42)
    cue(209,'laugh_mocking',-17,-.16,21)
    cue(221,'broom',-14,.1,14,.78)
    cue(231,'paper',-15)
    for f,s,p in [(240,1.32,.2),(261,1.07,-.24),(282,.73,0)]:cue(f,'cotton',-18,p,13,s)
    cue(246,'laugh_short',-19,.1)
    cue(266,'giggle',-20,-.1)
    cue(291,'sniff',-18)
    cue(308,'sigh',-17,-.2,20)
    cue(321,'cotton',-20,-.16)
    cue(331,'caster',-17,-.21,26)
    cue(344,'gasp',-17,.2)
    cue(361,'shutter',-15)
    for start,end,step in [(350,361,6),(384,414,6),(419,433,6),(448,493,7),(562,596,6),(1083,1106,6)]:
        for i,f in enumerate(range(start,end,step)):cue(f,'sole',-23+i%2,.18*(-1)**i,6,.65+.08*(i%3))
    cue(409,'rush',-21)
    cue(420,'laugh_light',-18,.23,18)
    cue(447,'disappointed',-19,-.21)
    cue(476,'caster',-22,-.32,11)
    cue(488,'wheelstop',-15)
    cue(505,'paper',-18)
    cue(529,'sigh',-20,-.21,22)
    cue(551,'cotton',-20,-.07,11,.8)
    cue(559,'caster',-22,0,19)
    cue(582,'wheelstop',-14,-.24,10,.85)
    cue(589,'oh',-19,-.24)
    cue(616,'cotton',-17,0,15,.79)
    cue(641,'relieved',-18,-.16,21)
    cue(652,'cotton',-21,.1)
    cue(673,'paper',-19)
    cue(691,'surprise',-21,-.15)
    cue(709,'cotton',-19,.16,10,1.5)
    cue(733,'cotton',-20,0,11,1.21)
    cue(744,'laugh_joy',-18,-.18,18)
    cue(761,'shutter',-12,0,10,.85)
    cue(772,'print',-17,0,18)
    for f in (820,851,905,920):cue(f,'glass',-15,.12,6,1.08 if f==920 else .94)
    cue(858,'laugh_light',-20,0,11)
    cue(870,'laugh_joy',-18,.08,18)
    cue(898,'chuckle',-19,-.24,13)
    cue(922,'rush',-20,0,10,1.6)
    cue(933,'shock',-17,-.27,16)
    cue(939,'gasp',-17,.21)
    for f in (956,974):cue(f,'print',-21,.14 if f==956 else -.14,10,1.43)
    cue(995,'rush',-23,0,15,.82)
    for i,f in enumerate((1043,1057,1070)):cue(f,'shutter',-22-i,.21*(-1)**i,7,1+.07*i)
    cue(1082,'panic',-17,.17,15)
    cue(1103,'disappointed',-22,-.21)
    cue(1119,'chuckle',-18,.13)
    cue(1135,'cotton',-20)
    cue(1146,'relieved',-19,-.11,15)
    for f in (1155,1163,1171):cue(f,'timer',-21,0,5)
    cue(1179,'shutter',-10,0,10,.88)
    cue(1183,'laugh_group',-18,0,17)
    return cues

if __name__=='__main__':
    # Use only the project library already restored in the runner's local cache.
    for name in ('Jax-Audio-Royalty-Funk.zip','Royalty-3-Mixes.zip'):
        if not (Path('.inputs')/name).is_file():
            raise FileNotFoundError('Restore the authorized project audio library: '+name)
    local=Path('studio/foley/ep08v2')
    local.mkdir(parents=True,exist_ok=True)
    make_foley(local)
    mix('ep08v2',clock,score(),[(0,.31),(38,.47),(103,.34),(168,.46),(262,.38),(322,.23),
           (380,.49),(459,.43),(512,.29),(582,.33),(611,.19),(638,.23),(675,.41),(747,.45),
           (821,.35),(870,.43),(939,.35),(1005,.29),(1014,.23),(1044,.5),(1115,.38),(1160,.32),(1199,0)])
