"""Each impact belongs to a physical contact or a cut in the phone editor."""
from episodes import ep07v2_clock as clock
from mix_pass import mix
from math import sin
events=[]
def put(f,key,db=-18,pan=0,dur=17,offset=0,rate=1):
    events.append((f,key,db,pan,dur,offset,rate))
def clack(f,n,pan,db=-18,rate=1):
    source=[('tile7',.153),('tile7',1.324),('dom7',1.728),('dom7',2.642),('dom7',2.313)][n%5]
    put(f,source[0],db,pan,6,source[1],rate)
def slap(f,pan,db=-16):
    put(f,'dom7',db,pan,10,3.108,.97)
def cascade(f,pan,level,speed=1):
    put(f,'dom7',level,pan,17,.08,speed)

for j in range(6):clack(3+5*j,j,-.62+.085*j,-17.5,1.01+.017*j)
put(19,'foot7',-25,.23,10,.69,1.25)
put(21,'oh',-21,-.35,16)
slap(39,-.07,-14)
put(55,'gasp',-18,-.61)
put(82,'foot7',-16,.68,39,.03,1.15)
put(86,'foot7',-20,-.62,34,.35,.92)
put(124,'sniff',-20)
put(155,'disappointed',-18,-.14,24)
clack(174,2,-.16,-22,1.56)
clack(195,3,-.09,-24,1.42)
for j,f in enumerate((203,208,211,214)):clack(f,j+2,-.56+.27*j,-22,.93)
slap(221,.48,-20)
put(241,'inhale',-18)
for j in range(9):clack(282+5*j,j+1,-.66+.15*j,-18,1.17)
slap(333,.54)
clack(355,1,-.46,-21,1.31)
clack(378,3,.44,-21,1.22)
put(397,'oh',-22,.19,16)
clack(421,4,.19,-16,1.46)
put(430,'inhale',-23,0,16)
# A continuous sweep. Owners change at 480, 540 and 640.
for j in range(-6,42):
    f=480+j*5
    owner=0 if j<0 else 1 if j<12 else 2 if j<32 else 3
    speed=(1,1.15,.89,1.12)[owner]+.03*sin(3*j)
    pan=-.14+.38*sin(j*.195)
    if j in (0,12,32):pan=.24
    clack(f,j+owner,pan,(-16 if j in (0,12,32) else -19.4)+.73*sin(j),speed)
put(503,'surprise',-21,.47,19)
put(589,'chuckle',-22,.26,20)
put(662,'laugh_light',-20,-.19,20)
for f,side in [(693,-.44),(706,.19),(721,.55)]:cascade(f,side,-22,1.29+side*.3)
put(749,'gasp',-18,.02,23)
put(810,'inhale',-20,.07,16)
put(840,'laugh_joy',-18,.37,22)
clack(870,2,-.11,-17,.84)
put(891,'sigh',-21,0,25)
for j in range(3):clack(931+j*5,j,-.63+.15*j,-20)
clack(946,1,-.1,-17,.87)
put(951,'tile7',-12,.06,11,2.532,.81)
for j in range(6):clack(956+j*5,j,.14+.092*j,-18-.62*j,1.13)
put(992,'relieved',-19,0,25)
mix('ep07v2',clock,events,[(0,.8),(19,.87),(37,.79),(41,.15),(49,.17),(71,.51),(108,.7),
    (147,.42),(173,.54),(211,.4),(238,.57),(269,.81),(294,.63),(331,.74),(391,.8),(419,.74),(446,.93),
    (480,.8),(541,.73),(592,.91),(636,.71),(680,.94),(733,.8),(769,.69),(779,.53),(805,.5),(814,.95),
    (863,1.04),(875,.42),(908,.44),(931,.47),(946,.31),(951,.23),(969,.87),(989,.71),(1005,.54),(1020,0)])
