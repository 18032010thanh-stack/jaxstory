"""Zero Budget. 30 fps. End frames are exclusive."""
from bisect import bisect_right
LOAD,CLICK,REVEAL,END=828,865,908,1116
BEATS=[
 (0,'downtown'),(58,'scale_reveal'),(101,'tower_grab'),(145,'no_subs'),
 (181,'two_hecklers'),(216,'the_ruins'),(253,'still_rolling'),(292,'playback'),
 (340,'an_idea'),(376,'rebuild'),(420,'paper_tank'),(458,'set_the_shot'),
 (496,'edit'),(535,'premiere'),(582,'the_giant'),(624,'defender'),(666,'rocket'),
 (693,'paper_hit'),(731,'audience'),(782,'the_buzz'),(LOAD,'subscribe_loading'),
 (REVEAL,'breakout'),(953,'can_we_join'),(1004,'casting'),(1044,'monsters'),(1086,'director')]
NAMES=[n for f,n in BEATS]
CUTS=[f for f,n in BEATS]+[END]
def screens(f):
    if f>=REVEAL:
        k=f-REVEAL
        return 8317+31331*k+53*k*k,None
    if f>=LOAD:
        u=min(1,(f-LOAD)/34)
        return 0,int(99*u*u*(3-2*u))
    return 0,None
