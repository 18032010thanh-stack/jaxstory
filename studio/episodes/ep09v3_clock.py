CUTS=[0, 53, 86, 120, 162, 200, 240, 260, 280, 300, 340, 362, 420, 450, 500, 551, 584, 609, 649, 681, 720, 756, 805, 846, 881, 902, 951, 966, 990, 1035, 1069, 1112, 1170]
END=1170
LOAD=990
CLICK=1006
REVEAL=1035

def screens(f):
    if f<REVEAL:
        v=max(0,min(1,(f-LOAD)/(CLICK-LOAD-1)))
        return 10,round(99*v*v*(3-2*v))
    k=f-REVEAL
    return 1640+k*19845+923*k*k,None
