"""The loudest hit blocks the chair. Its answer is a soft clink across two rooms."""
from pathlib import Path
from mix_pass import mix
from episodes import ep07_clock as clock

edits=[]
def at(f,key,db,pan=0,duration=26,start=0,rate=1):
    edits.append((f,key,db,pan,duration,start,rate))

# The seat, insult, exit
at(0,'scoot',-21,.29,10,.91,1.21)
at(12,'slam',-10,.04,23,.292)
at(14,'gasp',-15,-.48,19)
at(24,'laugh_deep',-17,.41,28)
at(48,'tap',-16,-.15,4,.739)
at(62,'laugh_teasing',-18,.12,27)
at(94,'tap',-13,.09,12,.74,.67)
at(95,'tray',-20,.06,15,.09,1.42)
at(99,'laugh_mocking',-16,.4,32)
at(106,'giggle',-17,-.32,29)
at(131,'sniff',-14,-.22,22)
at(151,'whimper',-18,-.12,24)
at(161,'tray',-23,-.3,17,.088,.71)
at(183,'sigh',-18,-.11,25)
at(202,'scoot',-18,-.28,29,.83)
at(218,'disappointed',-20,0,24)
# Two different lunches
at(237,'tap',-16,.05,11,.74,.85)
at(275,'sigh',-17,.21,25,.04,1.08)
at(295,'oh',-17,.18,18)
at(313,'tap',-20,.2,5,.735)
at(320,'tap',-14,.07,11,.74,1.34)
at(365,'inhale',-17,-.21,21)
at(389,'surprise',-17,-.12,24)
at(419,'scoot',-22,.27,23,.96,1.56)
at(443,'relieved',-16,0,28)
at(476,'tray',-15,.3,27,.088,.78)
at(496,'tap',-19,.3,5,.74,.65)
at(508,'chuckle',-19,-.16,23)
at(536,'fizz',-13,-.3,18,.186)
at(568,'laugh_light',-17,.27,27)
at(580,'fizz',-14,.29,18,.19,1.24)
# One tap, then the returning guests
at(602,'tap',-21,.22,4,.735,.88)
at(636,'tap',-13,.12,11,.74,1.05)
at(654,'tray',-18,.14,19,.085,1.28)
at(669,'laugh_joy',-17,-.05,29)
at(702,'tap',-15,-.25,5,.74,1.32)
at(714,'tap',-16,.28,6,.74,1.52)
at(727,'giggle',-19,.17,21)
at(751,'inhale',-17,0,23)
# Leave the whole run to the mouse
at(815,'gasp',-14,.11,27)
at(839,'laugh_joy',-17,-.15,24,.05,.93)
at(863,'oh',-17,.31,21,.03,1.11)
at(888,'scoot',-16,.27,25,.936,.92)
at(906,'tray',-17,.37,21,.09,.82)
at(927,'fizz',-14,-.32,16,.19,.83)
at(932,'fizz',-14,.32,17,.19,1.29)
at(935,'laugh_light',-14,-.19,24)
at(939,'chuckle',-18,.36,21)

if __name__=='__main__':
    for name in ('Jax-Audio-Royalty-Funk.zip','Royalty-3-Mixes.zip'):
        if not (Path('.inputs')/name).is_file():
            raise FileNotFoundError('Restore the authorized project audio library: '+name)
    mix('ep07',clock,edits,[(0,.46),(12,.31),(69,.48),(121,.29),(167,.44),(301,.39),
        (320,.27),(411,.41),(461,.5),(533,.35),(650,.46),(750,.42),(785,.24),
        (815,.5),(856,.32),(916,.48),(949,.44),(960,0)])
