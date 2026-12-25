CUTS=[0, 52, 96, 132, 166, 206, 240, 261, 282, 305, 360, 408, 472, 522, 568, 606, 668, 703, 762, 807, 835, 864, 887, 930, 954, 992, 1043, 1080, 1114, 1155, 1200]
END=1200
LOAD=992
CLICK=1014
REVEAL=1043

def screens(f):
    if f < REVEAL:
        u = min(1,max(0,(f-LOAD)/(CLICK-1-LOAD)))
        return 101,round(99*u*u*(3-2*u))
    n = f-REVEAL
    return 12486+25423*n+586*n*n,None
