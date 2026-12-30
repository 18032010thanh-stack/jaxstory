"""Two music stops, two releases, a ring of cracks and an unsteady landing."""
from pathlib import Path
import numpy as np
import soundfile as sf
from episodes import ep10v3_clock as clock
from mix_pass import mix

def build():
    for k in ['Jax-Audio-Royalty-Funk.zip','Royalty-3-Mixes.zip']:
        if not (Path('.inputs')/k).is_file():raise FileNotFoundError(k)
    p=Path('studio/foley/ep10v3')
    p.mkdir(exist_ok=True,parents=True)
    rng=np.random.default_rng(1003)
    t=np.arange(88200)/44100
    def tone(hz,decay,s=0):
        return np.sin(2*np.pi*(hz*t+s*t*t))*np.exp(-t/decay)
    def noise(size,fall,rise=.002):
        a=np.hanning(size)
        return np.convolve(rng.standard_normal(len(t)),a/np.linalg.norm(a),'same')*np.exp(-t/fall)*np.minimum(1,t/rise)
    def save(key,v):sf.write(p/(key+'.wav'),v*.78/max(abs(v)),44100,subtype='PCM_24')
    save('heel',tone(132,.047)+.49*noise(18,.035))
    save('cloth',noise(17,.072,.061))
    save('scuff',noise(28,.076,.033)+.72*tone(321,.064,-406))
    save('freeze',tone(1319,.15,-3162)+.36*noise(5,.045)+tone(192,.092,-281))
    save('zip',noise(13,.076,.069)+tone(280,.09,1356))
    save('wave',noise(80,.36,.11)+1.48*tone(97,.38,-62)+.22*noise(11,.29,.089))
    save('ice',noise(7,.036)+.25*tone(1424,.14)+.18*tone(2117,.24))
    save('brake',tone(295,.19,-278)+noise(114,.23,.07)+tone(66,.4))
    save('squeak',tone(792,.062,492)*np.sin(t*77)+.17*noise(18,.06))
    save('land',tone(103,.085,-98)+noise(36,.046)+.37*noise(9,.023))
if __name__=='__main__':
    build()
    events=[(1,'heel',-18,-.2,8),(11,'scuff',-22,.3,10),(20,'heel',-21,-.2,8),(31,'scuff',-23,.23,9),
        (39,'heel',-20,-.24,8),(49,'cloth',-20,-.3,9),(58,'zip',-20,-.1,6),(64,'freeze',-14,.2,15),
        (73,'inhale',-24,.29,11),(86,'zip',-19,-.04,9),(97,'land',-19,.2,11),(109,'scuff',-17,.2,9),
        (119,'inhale',-21,-.13,12),(130,'zip',-18,0,9),(137,'freeze',-14,.23,12),(147,'wave',-13,0,37),
        (156,'ice',-20,-.37,12),(166,'ice',-19,.3,16),(177,'ice',-16,0,21),(190,'brake',-15,0,29),
        (207,'ice',-19,0,13),(217,'inhale',-23,.14,12),(235,'squeak',-22,.25,8),(247,'squeak',-19,.23,9),
        (253,'laugh_light',-24,.21,12),(265,'chuckle',-22,-.22,10),(276,'laugh_light',-16,-.25,23),
        (280,'zip',-19,.1,12),(295,'land',-15,.3,10),(303,'scuff',-19,-.13,9),(308,'chuckle',-20,.23,20),
        (318,'heel',-19,.12,8),(326,'land',-18,0,4)]
    mix('ep10v3',clock,[(f,k,db,p,d,0,.93+.045*(f%4)) for f,k,db,p,d in events],
        [(0,.49),(49,.45),(62,.38),(64,0),(87,0),(90,.51),(121,.43),(136,.25),(137,0),
         (277,0),(281,.55),(312,.53),(326,.44),(329,0)],pov=True)
