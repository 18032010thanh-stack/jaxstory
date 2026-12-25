CUTS=[0, 45, 78, 120, 155, 200, 235, 270, 320, 365, 420, 465, 519, 560, 600, 655, 702, 750, 815, 856, 910, 960]
END=960
LOAD=750
CLICK=786
REVEAL=815

def screens(f):
    if f<REVEAL:
        u=max(0,min(1,(f-LOAD)/(CLICK-LOAD-1)))
        return 0,round(99*u*u*(3-2*u))
    n=f-REVEAL
    return 75841+n*(29378+14*n),None
