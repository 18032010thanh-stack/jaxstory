"""The last take. All boundaries in frames at 30 Hz."""
from bisect import bisect_right
LOAD, CLICK, REVEAL, END = 848, 885, 928, 1140
CUTS = [0,30,54,76,92,118,142,169,198,
        228,264,311,346,385,423,452,514,556,608,647,681,722,752,
        787,819,848,928,951,984,1010,1045,1091,END]
NAMES = """zero_club zero_insert double_boast swipe tumble towering_laughter
pick_up resolve game_night slurp dragon_breath late_shift juggling unbox
beat_the_clock seesaw try_47 chef splash playback upload uploaded
next_day closing_in hidden_phone subscribe_loading reveal past_one_million
disbelief butterfingers retreat still_climbing""".split()
assert len(NAMES)+1 == len(CUTS)
def screens(f):
    if f>=REVEAL:
        x=f-REVEAL
        return 61820+23141*x+29*x*x,None
    if f>=LOAD:
        u=min(1,(f-LOAD)/34)
        return 0,int(99*u*u*(3-2*u))
    return 0,None
