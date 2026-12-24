CUTS=[0, 49, 94, 139, 181, 227, 283, 343, 387, 495, 534, 565, 605, 663, 715, 774, 838, 921, 960, 1014, 1052, 1110]
END=1110
LOAD=715
CLICK=745
REVEAL=774

def screens(f):
    if f>=REVEAL:
        t=f-REVEAL
        return 100000+30000*t,None
    if f>=LOAD:
        x=min(1,(f-LOAD)/(CLICK-LOAD-3))
        return 0,int(99*x*x*(3-2*x))
    return 0,None
