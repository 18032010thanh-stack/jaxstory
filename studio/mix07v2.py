"""Build a new performance from the shoulder hit to a roomful of replies."""
from pathlib import Path
from mix_pass import mix
from episodes import ep07v2_clock as clock

edits=[]
def at(f,key,db,pan=0,duration=26,start=0,rate=1):
    edits.append((f,key,db,pan,duration,start,rate))

# Impact, two distinct saves and the seat scrape
at(0,'bump',-11,.11,13,.34)
at(3,'gasp',-14,-.36,21)
at(4,'rattle',-14,-.22,29,.235,1.06)
at(27,'inhale',-18,-.1,17)
at(36,'clink',-20,.03,9,.27,.7)
at(49,'scrape',-14,.32,28,.46,.78)
at(65,'laugh_teasing',-17,.31,23)
at(76,'desk',-20,.3,9,.289,1.32)
at(83,'laugh_deep',-16,.26,26)
at(97,'note',-21,.18,7,.075,1.26)
at(111,'giggle',-16,-.31,22)
at(124,'note',-21,-.29,10,.07,1.43)
at(145,'disappointed',-17,0,27)
at(173,'sniff',-15,.06,19)
at(191,'whimper',-19,0,19)
at(204,'scrape',-23,-.18,15,.6,1.41)
# From typing to the first invitation
at(237,'sigh',-19,.23,22)
for i in range(5):at(267+4*i,'clink',-25,-.15,3,.287,1.39+i*.09)
at(293,'note',-18,.18,9,.084,1.37)
at(300,'note',-13,-.28,18,.06,.83)
at(312,'oh',-17,-.1,13)
at(332,'note',-21,.21,14,.07,1.14)
at(380,'inhale',-18,.04,17)
at(401,'relieved',-17,.16,24)
at(449,'scrape',-22,.14,20,.47,1.21)
at(468,'rattle',-20,.23,9,.59,1.43)
at(488,'clink',-18,-.19,11,.26,.78)
at(503,'chuckle',-16,-.18,19)
at(524,'surprise',-15,.33,14)
at(540,'laugh_joy',-15,.28,24)
at(572,'clink',-10,.02,17,.248)
at(580,'giggle',-18,.14,19)
at(621,'note',-15,.09,12,.078,1.21)
at(650,'note',-18,-.28,10,.047,1.4)
at(682,'note',-15,.24,11,.073,1.11)
at(700,'note',-18,-.25,10,.05,1.5)
at(717,'laugh_short',-18,.11,18)
at(734,'note',-16,.24,9,.08,1.27)
at(750,'clink',-17,0,20,.226,.57)
# Silence on the effects bus until the rapid mouse take, then crowd and furniture
at(820,'laugh_light',-17,0,28)
at(866,'gasp',-18,-.27,17)
at(891,'oh',-16,.3,20)
at(910,'scrape',-17,.33,20,.53,.96)
at(926,'rattle',-19,.31,13,.31,1.18)
at(946,'scrape',-16,-.24,32,.41,.69)
at(953,'scrape',-19,.32,33,.42,.6)
at(984,'desk',-13,.36,17,.285)
at(990,'desk',-15,-.34,15,.273,1.12)
at(1001,'scrape',-17,-.13,34,.46,.68)
at(1017,'laugh_short',-21,.24,17)
at(1034,'desk',-14,-.31,18,.28,.88)
at(1040,'desk',-13,.33,19,.29,1.26)
at(1052,'laugh_joy',-18,.21,29)
for i in range(4):at(1070+4*i,'clink',-16,(-1)**i*.4,14,.25,.82+.18*i)
at(1086,'laugh_group',-16,0,52)
at(1113,'laugh_light',-19,-.3,27,.03,1.18)

if __name__=='__main__':
    for name in ('Jax-Audio-Royalty-Funk.zip','Royalty-3-Mixes.zip'):
        if not (Path('.inputs')/name).is_file():
            raise FileNotFoundError('Restore the authorized project audio library: '+name)
    mix('ep07v2',clock,edits,[(0,.32),(32,.48),(74,.35),(139,.46),(174,.28),(227,.43),
        (296,.28),(333,.41),(420,.49),(520,.31),(574,.41),(656,.49),(747,.36),
        (791,.22),(820,.51),(905,.33),(1040,.39),(1070,.48),(1129,.45),(1140,0)])
