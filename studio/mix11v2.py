"""The school bell becomes a long gate resonance, then recedes into the aisle."""
from pathlib import Path
import numpy as np
import soundfile as sf
from episodes import ep11v2_clock as clock
from mix_pass import mix

def build():
    for k in ['Jax-Audio-Royalty-Funk.zip','Royalty-3-Mixes.zip']:
        if not (Path('.inputs')/k).is_file():raise FileNotFoundError(k)
    folder=Path('studio/foley/ep11v2')
    folder.mkdir(exist_ok=True,parents=True)
    rng=np.random.default_rng(611)
    x=np.arange(88200)/44100
    def transient(hz,d,a=.001,s=0):
        return np.sin(2*np.pi*(hz*x+s*x*x))*np.exp(-x/d)*np.minimum(x/a,1)
    def air(w,d,a):
        k=np.hanning(w)
        return np.convolve(rng.standard_normal(len(x)),k/np.linalg.norm(k),'same')*np.exp(-x/d)*np.minimum(x/a,1)
    def metal(hz):
        return sum(transient(hz*f,.63/f,.002)/f for f in (1,1.67,2.36,3.27,4.13))
    def put(n,y):sf.write(folder/(n+'.wav'),.86*y/max(abs(y)),44100,subtype='PCM_24')
    put('shoulder',air(17,.071,.001)+transient(104,.094,s=-118))
    put('landing',.76*air(36,.058,.004)+transient(76,.125,s=-46))
    put('card',air(9,.025,.001)+.73*transient(382,.037)+transient(773,.018))
    put('flags',air(15,.134,.072)+air(26,.27,.126)*.29)
    put('heel',.47*air(11,.04,.002)+transient(173,.044))
    put('sunrise',transient(75,.31,.008,-44)+.56*metal(291)+.44*air(72,.32,.025))
    put('spear',metal(597)+.47*air(6,.062,.002))
    put('tap_glass',transient(1435,.026)+.6*air(9,.023,.001))
    put('vast',air(83,.39,.01)+transient(68,.44,s=-18)+.44*metal(182))
    put('spark',metal(1520)+.44*air(7,.11,.03))

if __name__=='__main__':
    build()
    cues=[(0,'shoulder',-13,.18,12),(3,'startle',-20,-.18,11),(12,'flags',-27,-.2,9),(23,'landing',-14,-.17,10),
          (34,'flags',-22,.2,10),(43,'card',-16,.17,7),(44,'laugh_short',-20,.32,12),(56,'card',-18,.1,7),
          (60,'oh',-20,-.1,11),(69,'spark',-24,0,12),(76,'heel',-17,-.3,9),(85,'heel',-16,.03,8),
          (86,'flags',-17,.05,19),(93,'sunrise',-11,0,44),(111,'spear',-21,-.24,29),(127,'flags',-25,.14,14),
          (144,'flags',-19,-.33,18),(152,'flags',-20,.34,14),(166,'flags',-23,-.15,18),(184,'vast',-18,0,31),
          (212,'spark',-21,.17,19),(227,'flags',-16,0,19),(247,'spear',-19,-.38,16),(255,'spear',-19,.37,14),
          (279,'tap_glass',-17,.21,6),(328,'spark',-18,0,20),(344,'flags',-20,-.14,17),(351,'vast',-12,.03,39)]
    mix('ep11v2',clock,[(f,n,g,p,d,0,1+.025*(f%5)) for f,n,g,p,d in cues],
        [(0,.38),(43,.34),(70,.47),(90,.19),(93,.51),(141,.38),(179,.47),(203,.44),(226,.32),(234,.53),(270,.32),(299,.22),(328,.43),(350,.32),(353,.51),(380,.39),(389,0)])
