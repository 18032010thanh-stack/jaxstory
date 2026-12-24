CUTS=[0, 45, 86, 124, 186, 240, 301, 363, 396, 452, 502, 544, 585, 625, 685, 738, 795, 836, 902, 960, 1080]
END=1080
LOAD=836
CLICK=873
REVEAL=902

def screens(f):
    if f>=REVEAL:
        t=f-REVEAL
        return 1437+28410*t+76*t*t,None
    if f>=LOAD:
        x=min(1,(f-LOAD)/(CLICK-LOAD-3))
        return 0,int(99*x*x*(3-2*x))
    return 0,None
