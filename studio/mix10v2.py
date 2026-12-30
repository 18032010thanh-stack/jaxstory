"""Foley transients locked to the dance challenge. Only use the authorized cached library."""
from pathlib import Path
import numpy as np
import soundfile as sf
from episodes import ep10v2_clock as clock
from mix_pass import mix

def effects():
    for k in ['Jax-Audio-Royalty-Funk.zip','Royalty-3-Mixes.zip']:
        if not (Path('.inputs')/k).is_file(): raise FileNotFoundError(k)
    folder=Path('studio/foley/ep10v2')
    folder.mkdir(exist_ok=True,parents=True)
    x=np.arange(44100)/44100
    rng=np.random.default_rng(1031)
    def make(key,hz,slope,decay,noise,width,attack=.002):
        w=np.hanning(width)
        buff=np.convolve(rng.normal(size=x.size),w/np.linalg.norm(w),'same')
        sig=np.sin(2*np.pi*(hz*x+slope*x*x))+buff*noise
        snd=sig*np.exp(-x/decay)*np.minimum(1,x/attack)
        sf.write(folder/(key+'.wav'),snd*.8/max(abs(snd)),44100,subtype='PCM_24')
    make('hit_mark',152,-283,.071,.86,18)
    make('bench',98,-78,.096,.63,37)
    make('stamp',142,-157,.075,.79,9)
    make('rim',650,-320,.042,.47,8)
    make('whip',283,812,.106,3,17,.088)
    make('squeak',526,1330,.107,.24,6,.057)
    make('gravity',91,-85,.29,.42,57)
    make('ice',1562,-2624,.147,1.6,7)
    make('glass',1242,-619,.024,.86,5)
    make('sole',124,-165,.042,1.25,17)
    make('slip',491,-735,.123,2.4,9,.094)

if __name__=='__main__':
    effects()
    cues=[(0,'hit_mark',-13,.18),(2,'startle',-19,-.24),(9,'slip',-25,-.26),(21,'sole',-21,-.4),(23,'bench',-13,-.16),
          (36,'rim',-15,.21),(44,'rim',-22,.28),(55,'stamp',-12,.11),(60,'chuckle',-18,.18),(73,'laugh_teasing',-22,.22),
          (85,'sigh',-21,-.33),(96,'glass',-21,.15),(104,'sole',-21,.24),(115,'rim',-20,-.18),(128,'sole',-23,.28),
          (139,'sole',-18,-.21),(151,'sole',-19,-.08),(160,'inhale',-22,0),(172,'whip',-19,0),(181,'gravity',-10,0),
          (193,'ice',-21,-.31),(205,'ice',-23,.21),(219,'ice',-21,-.14),(235,'whip',-20,.12),(242,'gravity',-15,0),
          (258,'laugh_confident',-22,0),(281,'glass',-16,.24),(334,'whip',-16,0),(361,'slip',-18,-.21),(373,'rim',-20,.12),
          (380,'stamp',-16,0),(390,'squeak',-16,.27),(399,'laugh_group',-18,0)]
    mix('ep10v2',clock,[(f,k,db,p,21,0,1+.05*(f%3)) for f,k,db,p in cues],
        [(0,.4),(55,.43),(85,.2),(108,.41),(165,.28),(179,.11),(181,.54),(220,.44),(243,.22),(253,.4),(281,.31),(305,.21),(334,.5),(377,.39),(388,.19),(397,.37),(414,.29),(419,0)])
