CUTS=[0, 48, 79, 120, 171, 232, 270, 338, 389, 450, 520, 619, 690, 738, 806, 870, 930, 982, 1020]
END=1020
LOAD=738
CLICK=777
REVEAL=806

def screens(f):
    if f>=REVEAL:
        t=f-REVEAL
        return 1437+28410*t+76*t*t,None
    if f>=LOAD:
        x=min(1,(f-LOAD)/(CLICK-LOAD-3))
        return 0,int(99*x*x*(3-2*x))
    return 0,None
