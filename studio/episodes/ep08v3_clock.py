CUTS = [0, 52, 82, 105, 139, 183, 240, 275, 360, 439, 473, 510, 569, 612, 662, 720, 773, 832, 896, 933, 979, 1021, 1080]
END = 1080
LOAD = 773
CLICK = 803
REVEAL = 832

def screens(f):
    if f < LOAD: return 0, None
    if f < REVEAL:
        u=min(1,(f-LOAD)/(CLICK-LOAD-1))
        return 0,round(99*u*(2-u))
    t=f-REVEAL
    return 250000+24000*t+round(100*t*t/3), None
