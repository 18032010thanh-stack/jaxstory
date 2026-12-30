"""Shoe and cloth timing for the school POV. The school bell cuts through the fantasy."""
from pathlib import Path
import numpy as np
import soundfile as sf
from episodes import ep11v3_clock as clock
from mix_pass import mix

def build():
    for k in ['Jax-Audio-Royalty-Funk.zip','Royalty-3-Mixes.zip']:
        if not (Path('.inputs')/k).is_file():raise FileNotFoundError(k)
    p=Path('studio/foley/ep11v3')
    p.mkdir(exist_ok=True,parents=True)
    rng=np.random.default_rng(1103)
    t=np.arange(88200)/44100
    def tone(hz,decay,s=0):
        return np.sin(2*np.pi*(hz*t+s*t*t))*np.exp(-t/decay)
    def noise(size,fall,rise=.002):
        a=np.hanning(size)
        return np.convolve(rng.standard_normal(len(t)),a/np.linalg.norm(a),'same')*np.exp(-t/fall)*np.minimum(1,t/rise)
    def save(key,v):sf.write(p/(key+'.wav'),v*.78/max(abs(v)),44100,subtype='PCM_24')
    save('heel',tone(132,.047)+.49*noise(18,.035))
    save('cloth',noise(17,.072,.061))
    save('fold',noise(28,.145,.112)+.34*noise(14,.12,.074))
    save('arch',tone(81,.32,-51)+.57*noise(85,.17,.035)+.37*tone(174,.53))
    save('glint',tone(1512,.32)+.62*tone(2454,.14)+.4*tone(3275,.032))
    save('metal',tone(642,.221)+.38*tone(1050,.154)+.63*noise(8,.038))
    save('schoolbell',sum(tone(812*k,.56/k**.5)/k for k in (1,1.034,1.76,2.13,2.81))*(.38+.62*np.maximum(0,np.cos(2*np.pi*t*15))))
    save('foot',noise(18,.043)+tone(116,.049,-78))
if __name__=='__main__':
    build()
    events=[(0,'heel',-21,-.24,7),(11,'heel',-19,-.12,8),(24,'foot',-22,.33,8),(31,'cloth',-23,.31,11),
        (48,'cloth',-28,-.21,8),(54,'oh',-21,-.15,10),(70,'laugh_light',-25,.3,10),(84,'foot',-20,-.19,9),
        (94,'fold',-19,.06,12),(103,'arch',-12,0,36),(114,'metal',-24,.35,15),(136,'glint',-26,-.12,18),
        (154,'fold',-24,.34,17),(161,'fold',-24,-.19,15),(173,'fold',-25,.17,14),(207,'inhale',-25,0,13),
        (223,'glint',-22,0,21),(249,'metal',-21,-.3,18),(259,'metal',-22,.33,17),(276,'schoolbell',-14,.09,32),
        (284,'startle',-20,-.1,8),(301,'cloth',-20,0,12),(306,'foot',-18,-.12,7),(316,'foot',-17,.14,8),(325,'foot',-18,-.15,7),
        (326,'chuckle',-20,.3,13),(334,'heel',-22,.06,6)]
    mix('ep11v3',clock,[(f,k,db,p,d,0,1 if k=='schoolbell' else .96+.031*(f%4)) for f,k,db,p,d in events],
        [(0,.29),(29,.37),(47,.21),(70,.31),(97,.17),(103,.5),(141,.46),(164,.33),(193,.46),(232,.4),(267,.49),(275,.44),(279,.067),(301,.091),(308,.32),(328,.38),(339,0)],pov=True)
