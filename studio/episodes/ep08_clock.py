CUTS=[0, 56, 92, 138, 184, 232, 300, 357, 396, 470, 548, 583, 624, 655, 697, 751, 816, 880, 940, 976, 1021, 1080]
END=1080
LOAD=751
CLICK=787
REVEAL=816

def screens(f):
    if f>=REVEAL:
        t=f-REVEAL
        return 118516+21332*t+31*t*t,None
    if f>=LOAD:
        x=min(1,(f-LOAD)/(CLICK-LOAD-3))
        return 0,int(99*x*x*(3-2*x))
    return 0,None
