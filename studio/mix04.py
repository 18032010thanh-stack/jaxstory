"""No Reaction. Two hecklers listen to Jax from opposite sides of one phone."""
from library.audio import S,stems
from episodes.ep04_clock import END,CLICK,REVEAL
import json,numpy as np,soundfile as sf
from pathlib import Path

music,bank=stems()
hop=S//30
n=END*hop
out=Path('out')
out.mkdir(exist_ok=True)
cues=[]
stems04={'effects':np.zeros((n,2)), 'reactions':np.zeros((n,2))}
L,R=-.38,.38

def cue(frame,name,db,pan=0,span=None,voice=False,speed=1.):
    """Set the perspective per shot. Nothing may ring into the click run."""
    x=bank[name]
    if x.ndim==2:x=x.mean(axis=1)
    if speed!=1.:x=np.interp(np.arange(0,len(x),speed),np.arange(len(x)),x)
    limit=min(frame+span if span else END,CLICK if frame<CLICK else END)
    x=x[:(limit-frame)*hop].copy()
    if name!='click_run':
        k=min(1102,len(x)//4)
        x[-k:]*=np.linspace(1,0,k)
        x[:48]*=np.linspace(0,1,48)
    energy=np.sqrt(max(np.convolve(x[::15]**2,np.ones(204)/204,'same')))
    gain=min(10**(db/20)/max(1e-6,energy),.62/np.max(abs(x)))
    i=frame*hop
    group='reactions' if voice else 'effects'
    stems04[group][i:i+len(x)]+=x[:,None]*gain*np.sqrt([1-pan,1+pan])
    cues.append(dict(frame=frame,clip=name,pan=pan,track=group,target_db=db,speed=speed,samples=len(x)))

def react(f,name,pan=0,db=-17,span=24):
    cue(f,name,db,pan,span,True)

# Lockout. Mimi presses the switch. Ziggy joins her only after Jax flinches.
react(1,'chuckle',R,-16,12)
cue(14,'tap_2',-16,R,6)
cue(18,'swipe',-20,0,11,speed=1.2)
cue(28,'hit',-13,0,13)
cue(31,'thump',-20,0,10)
react(35,'gasp',0,-16,15)
cue(52,'raise_phone',-20,L,12)
react(59,'laugh_mocking',L,-16,21)
react(77,'giggle',R,-16,22)
react(95,'laugh_bass',L,-21,17)
react(116,'sniff',0,-16,16)
react(135,'sigh',0,-20,13)
cue(149,'brush',-20,0,10)
cue(155,'bell_4',-21,0,20)
react(171,'inhale',0,-21,14)
cue(189,'phone',-20,L,12)
react(204,'oh',L,-16,15)
react(226,'laugh_teasing',R,-20,17)

# Leave a gap between bite and pucker. The pals only crack up after he does.
cue(247,'brush',-25,L,6)
cue(253,'bite',-15,0,13)
react(271,'inhale',0,-16,13)
cue(273,'grow',-22,0,12,speed=1.45)
cue(284,'wobble',-20,0,13,speed=1.19)
react(296,'laugh_short',R,-17,21)
react(313,'whimper',0,-19,13)
cue(330,'bell_5',-20,R,16)
react(345,'oh',R,-18,17)
cue(370,'bite',-17,R,8,speed=1.13)
cue(378,'pop',-19,0,7,speed=1.2)
cue(385,'pop',-17,0,7,speed=1.46)
cue(392,'wind',-21,0,34,speed=1.19)
cue(398,'bell_8',-19,0,20)
react(404,'startle',0,-17,15)
react(426,'laugh_light',L,-17,23)

# Shake, pop the tab, fizz, double take. Short airy clips overlap only in the spray.
cue(456,'bell_6',-20,L,14)
for f,rate in [(466,1.28),(475,1.44),(483,1.32),(491,1.5)]:
    cue(f,'brush',-23,L,7,speed=rate)
cue(510,'pop',-14,L,10)
cue(513,'puff',-17,L,22,speed=.86)
react(521,'surprise',R,-18,15)
cue(527,'wind',-20,0,28,speed=1.31)
cue(542,'puff',-22,0,17,speed=1.17)
react(558,'sigh',0,-18,16)
react(576,'laugh_loud',R,-16,26)
react(589,'chuckle',L,-19,18)
cue(600,'thump',-25,L,8,speed=1.5)

# They laugh at the beard. Cut to Jax hearing comments arrive on his own feed.
react(605,'laugh_mocking',L,-17,23)
react(622,'giggle',R,-16,24)
react(650,'disappointed',0,-21,13)
cue(660,'bell_3',-21,L,13)
cue(675,'bell_5',-22,L,13)
react(680,'oh',0,-18,14)
cue(690,'bell_7',-20,L,15)

# They still expect a zero. The bell comes back as the gate turns green.
cue(713,'wind',-22,0,16)
react(747,'laugh_teasing',R,-17,26)
react(766,'laugh_deep',L,-19,17)
cue(790,'brush',-21,R,13)
react(806,'inhale',0,-21,13)
cue(825,'phone',-21,0,14)
cue(851,'grow',-21,0,32)
assert abs(len(bank['click_run'])/S-1.423)<.002
cue(CLICK,'click_run',-14)
cue(REVEAL,'reveal',-14,0,34)
cue(REVEAL,'bell_9',-20,0,22)
react(942,'laugh_joy',0,-19,19)
react(965,'gasp',R,-15,12)
react(977,'panic',L,-17,15)
cue(994,'tap_2',-16,R,6)
cue(998,'bell_4',-17,R,16)
cue(1005,'swipe',-20,R,20,speed=.78)
cue(1027,'thump',-21,R,10)
react(1043,'relieved',0,-19,19)
cue(1050,'bow',-22,0,16)
react(1073,'final_laugh',0,-16,36)
cue(1086,'bell_7',-21,0,19)

# Single uncut master. Ease down under the hold and let the drop breathe.
gain=np.interp(np.arange(n)/hop,[0,26,40,247,254,276,500,510,558,868,884,922,928,1091,1110],
               [.92,.92,1.,1.,.84,1.,1.,.84,1.,1.,.75,.75,1.,1.,0.])
bed=music[:n]*gain[:,None]
raw=bed+stems04['effects']+stems04['reactions']
mix=np.sign(raw)*np.where(abs(raw)<.68,abs(raw),.68+.16*np.tanh((abs(raw)-.68)/.16))
def dbfs(x):return round(10*np.log10(np.mean(x*x)+1e-12),2)
for name,data in dict(stems04,mix=mix,music=bed).items():
    sf.write(out/(name+'.flac'),data,S,subtype='PCM_24')
report=dict(clip_count=len(bank),music_start_frame=0,music_in=0,first_frame_dbfs=dbfs(bed[:hop]),
            music_speed=.82,original_pitch=False,cues=cues,peak=float(np.abs(mix).max()),
            sections=[(i,dbfs(mix[i*hop:(i+30)*hop])) for i in range(0,END,30)])
(out/'audio.json').write_text(json.dumps(report,indent=2))
