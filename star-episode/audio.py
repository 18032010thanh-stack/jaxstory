"""Original instrumental bed with field cues from the Town Story sound library."""
import math
from pathlib import Path
import wave

import numpy as np

from story import CUTS, FPS

ROOT=Path(__file__).parent
OUT=ROOT/'out'
RATE=48000
DURATION=CUTS[-1]/FPS
N=round(DURATION*RATE)
mix=np.zeros((N,2))
music=np.zeros((N,2))
random=np.random.default_rng(83)

def put(bus,at,data,vol,pan=0):
    start=max(0,round(at*RATE))
    data=data[:N-start]
    if not len(data):
        return
    if data.ndim==1:
        bus[start:start+len(data)] += data[:,None]*[math.sqrt((1-pan)/2)*vol,math.sqrt((1+pan)/2)*vol]
    else:
        bus[start:start+len(data)] += data*vol

def times(d):
    return np.arange(round(d*RATE))/RATE

def tone(at,note,vol,d=.63,pan=0,bus=music):
    t=times(d)
    hz=440*2**((note-69)/12)
    env=np.minimum(1,t/.019)*np.exp(-4.6*t/d)*np.minimum(1,(d-t)*35)
    phase=2*np.pi*hz*t
    data=(np.sin(phase)+.24*np.sin(phase*2.004)+.09*np.sin(phase*3.008))*env
    put(bus,at,data,vol,pan)

def kick(at,vol):
    t=times(.2)
    phase=2*np.pi*(48*t+1.37*(1-np.exp(-32*t)))
    put(music,at,np.sin(phase)*np.exp(-t*29)*np.minimum(t*580,1),vol)

def tick(at,vol,pan):
    t=times(.067)
    noise=random.standard_normal(len(t))
    data=(noise-np.roll(noise,1))*.22*np.exp(-t*67)*np.minimum(t*550,1)
    put(music,at,data,vol,pan)

def sfx(at,key,vol,pan=0):
    with wave.open(str(ROOT/'assets'/'sfx'/(key+'.wav')),'rb') as w:
        if w.getsampwidth()!=2:
            raise RuntimeError('Expected PCM16 source '+key)
        x=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(float)/32768
        x=x.reshape(-1,w.getnchannels()).mean(1)
        old=w.getframerate()
    x=np.interp(np.arange(round(len(x)*RATE/old))*old/RATE,np.arange(len(x)),x)
    put(mix,at,x,vol,pan)

beat=.437
chords=((57,60,64,67),(53,57,60,64),(55,59,62,65),(52,55,59,62))
for i in range(60):
    at=i*beat
    notes=chords[(i//8)%len(chords)]
    if i%4 in (0,2):
        tone(at,notes[0]-12,.127 if i%4==0 else .082,.49)
    tone(at+.045,notes[(i//2+i)%4]+(12 if i%8 in (2,6) else 0),.062 if i%2 else .089,.61,(-1 if i%2 else 1)*.43)
    if i%8 in (0,3,5,6):
        kick(at,.204 if i%8==0 else .136)
    if i%4 in (1,3):
        tick(at,.097,.25)
    tick(at+beat*.51,.025,-.31)
at=np.arange(N)/RATE
bed=np.interp(at,[0,.15,7.46,7.67,8.85,9.15,13.50,15.42,18.12,19.70,21.24,22.58,22.73,25.71,DURATION],
               [.81,.89,.70,.39,.52,.74,.90,.91,.76,.66,.31,.26,1.10,.84,.01])
mix+=music*bed[:,None]
cues=[
 (0.0,'cloth_0',.23,-.25),(.45,'ui_pop_2',.31,.04),(.71,'ui_pop_2',.27,.07),
 (2.10,'whoosh_1',.17,0),(3.13,'step_tile_0',.29,-.37),(3.41,'step_tile_3',.24,.38),
 (4.76,'cloth_0',.15,.18),(5.53,'ui_pop_2',.22,0),(7.60,'ui_toggle_0',.49,.23),
 (8.40,'ui_error_0',.55,0),(9.12,'whoosh_1',.20,0),(9.51,'step_tile_0',.31,-.41),
 (9.87,'step_tile_3',.28,-.20),(10.36,'step_tile_0',.24,.45),(10.71,'wood_knock_0',.24,0),
 (11.91,'step_tile_3',.31,.23),(12.41,'step_tile_0',.37,.18),(12.78,'step_tile_3',.33,.24),
 (13.55,'ui_pop_2',.35,0),(14.78,'step_tile_0',.29,-.33),(15.32,'cloth_0',.27,.38),
 (17.95,'hit_soft_light_1',.34,-.27),(18.15,'hit_soft_light_1',.35,.26),
 (18.43,'step_tile_3',.26,-.12),(19.11,'step_tile_0',.30,.23),(19.51,'step_tile_3',.30,.21),
 (20.09,'ui_pop_2',.37,.28),(21.23,'ui_toggle_0',.43,0),(21.89,'ui_toggle_0',.26,0),
 (22.62,'ui_confirm_0',.66,0),(24.45,'step_tile_0',.31,-.30),(24.72,'step_tile_3',.27,.36),
 (25.51,'hit_soft_light_1',.40,-.31),(25.66,'hit_soft_light_1',.45,.37)]
for cue in cues:
    sfx(*cue)
for start,pan in ((3.26,-.38),(4.00,.38),(7.73,.28)):
    for i in range(3):
        t=times(.10)
        phase=np.pi*2*((386-22*i)*t-410*t*t)
        put(mix,start+.128*i,(np.sin(phase)+.31*np.sin(phase*2))*np.sin(np.pi*np.minimum(t/.10,1))**2,.079,pan)
for i,note in enumerate((69,72,76,81,84)):
    tone(22.62+.074*i,note,.151,.87,(-1)**i*.23,bus=mix)
mix*=np.minimum(1,(DURATION-at)*22)[:,None]
mix=np.tanh(mix*.95)
OUT.mkdir(exist_ok=True)
with wave.open(str(OUT/'audio.wav'),'wb') as w:
    w.setparams((2,2,RATE,N,'NONE','not compressed'))
    w.writeframes((mix*32760).astype('<i2').tobytes())
