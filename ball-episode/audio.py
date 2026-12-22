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
for i in range(77):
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
bed=np.interp(at,[0,.1,4.33,4.47,5.72,6.47,21.75,23.46,26.76,27.80,29.04,29.20,31.95,33.10,DURATION],
              [.74,.96,.88,.43,.62,.93,.68,.86,.76,.29,.28,1.16,1.06,.94,0.02])
mix+=music*bed[:,None]

cues=[
    (.00,'step_tile_0',.33,-.32),(.17,'step_tile_3',.25,.25),(.55,'cloth_0',.22,-.2),(1.70,'ui_pop_2',.19,0),
    (3.56,'ui_toggle_0',.48,.22),(4.60,'ui_error_0',.55,0),(5.79,'cloth_0',.21,0),
    (6.46,'whoosh_1',.26,0),(7.60,'wood_knock_0',.32,-.35),(7.64,'ui_toggle_0',.23,-.35),
    (9.48,'cloth_0',.27,-.24),(10.32,'wood_knock_0',.60,.46),(10.95,'hit_soft_light_1',.27,.56),
    (12.20,'cloth_0',.44,-.22),(14.47,'cloth_0',.32,-.25),(15.48,'hit_soft_light_1',.41,.45),
    (16.40,'ui_pop_2',.30,.31),(18.9,'whoosh_1',.16,0),(19.55,'cloth_0',.23,-.32),
    (20.37,'wood_knock_0',.40,.32),(20.64,'hit_soft_light_1',.35,.29),(20.77,'ui_confirm_0',.51,.13),
    (22.10,'ui_toggle_0',.49,-.21),(22.54,'ui_confirm_0',.46,-.21),(23.49,'whoosh_1',.26,0),
    (24.0,'step_tile_0',.22,-.35),(24.3,'step_tile_3',.19,.34),
    (26.73,'whoosh_1',.39,0),(27.38,'ui_pop_2',.19,0),(27.89,'ui_toggle_0',.44,0),(28.36,'ui_pop_2',.27,.20),
    (29.20,'ui_confirm_0',.60,0),(31.00,'cloth_0',.31,0),(32.1,'step_tile_3',.28,-.49),
    (32.42,'step_tile_0',.30,.29),(32.66,'step_tile_3',.28,-.21),(33.03,'step_tile_0',.24,.25)]
for cue in cues:
    sfx(*cue)
for start,pan in ((.34,-.36),(1.90,.38),(3.78,-.18)):
    for i in range(3):
        t=times(.12)
        hz=386-27*i
        phase=np.pi*2*(hz*t-430*t*t)
        put(mix,start+.135*i,(np.sin(phase)+.31*np.sin(phase*2))*np.sin(np.pi*np.minimum(t/.12,1))**2,.084,pan)
for i,note in enumerate((69,72,76,81,84)):
    tone(29.20+.072*i,note,.16,.9,(-1)**i*.22,bus=mix)
mix*=np.minimum(1,(DURATION-at)*22)[:,None]
mix=np.tanh(mix*.95)
OUT.mkdir(exist_ok=True)
with wave.open(str(OUT/'audio.wav'),'wb') as w:
    w.setparams((2,2,RATE,N,'NONE','not compressed'))
    w.writeframes((mix*32760).astype('<i2').tobytes())
