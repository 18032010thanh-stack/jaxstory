CUTS=[0, 21, 47, 81, 115, 165, 214, 282, 326, 388, 446, 486, 551, 612]
END=612
LOAD=326
CLICK=359
REVEAL=388

def screens(f):
    if f>=REVEAL:
        t=f-REVEAL
        return 2301+t*32769+69*t*t,None
    if f>=LOAD:
        t=min(1,(f-LOAD)/(CLICK-LOAD-2))
        return 0,int(99*t*t*(3-2*t))
    return 0,None
