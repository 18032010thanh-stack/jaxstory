from episodes import ep06v2_clock as clock
from mix_pass import mix

# Footfall cadence breaks at the tape. Leave room for the scrape behind Jax.
events=[]
def put(frame,key,level,pan=0,duration=18,source=0,rate=1):
    events.append((frame,key,level,pan,duration,source,rate))
def step(frame,side=0,level=-17,speed=1):
    put(frame,'steps6',level,side,8,.32 if frame%2 else 0,speed)

put(0,'steps6',-14,-.12,26,0,1.28)
put(21,'cloth6',-13,.48,20,.51,1.09)
put(30,'gasp',-16)
put(46,'laugh_mocking',-21,.55,30)
put(54,'cloth6',-20,.33,15,1.11,1.29)
put(67,'rim6',-15,.4,23,.1,.96)
put(89,'steps6',-22,.65,33,1.92,1.24)
put(121,'sigh',-18,-.08,27)
put(153,'sniff',-17,0,19)
put(160,'cloth6',-27,.14,15,.89,.95)
step(195,-.6,-21,.69)
step(215,-.42,-18,.8)
put(221,'inhale',-21,0,15)
for f in (240,255,271,288):step(f,-.18,-17,.86)
put(309,'oh',-23)
put(332,'rim6',-21,.46,12,.12,1.45)
put(336,'cloth6',-19,.42,22,.86,.88)
put(382,'rim6',-18,-.4,14,.1,1.75)
for i,f in enumerate((397,406,415,425,435)):step(f,-.49+i*.23,-21,1.04)
put(435,'cloth6',-20,.22,22,.51,1.18)
for i,f in enumerate((449,460,471,480,490,500,511,522)):step(f,-.11,-24+min(i,5)*1.45,.91)
put(491,'cloth6',-16,-.07,29,.44,.85)
put(503,'relieved',-21,-.32,23)
put(545,'sigh',-22,-.46,24)
put(568,'cloth6',-25,-.31,17,1.69,.78)
put(591,'cloth6',-20,.57,18,.95,.87)
put(609,'cloth6',-17,.34,18,.56,1.13)
put(636,'inhale',-21,-.42,23)
put(696,'sniff',-22,.01)
put(713,'relieved',-18,0,26)
for f in (742,755,766,776,787):step(f,0,-17,1.13)
put(763,'cloth6',-16,0,26,.47,.92)
put(776,'laugh_joy',-19,.04,27)
put(810,'surprise',-19,-.44)
put(837,'inhale',-22,.31)
put(904,'gasp',-18,.12)
put(937,'laugh_group',-20,-.13,28)
put(966,'cloth6',-25,-.66,34,1.35,.84)
put(995,'sigh',-25,-.34,22)
put(1030,'chuckle',-22,.52,24)
put(1040,'relieved',-21,-.36,31)
mix('ep06v2',clock,events,[(0,.91),(18,.82),(25,.48),(66,.7),(122,.59),(165,.47),(193,.31),(240,.55),
    (290,.72),(353,.95),(425,1),(485,.82),(512,1),(539,.58),(585,.39),(613,.36),(655,.68),(687,.5),
    (710,.62),(761,1.07),(786,.94),(834,.81),(872,.57),(899,.52),(907,.95),(951,1.03),(972,.58),(1037,.68),(1060,.56),(1080,0)])
