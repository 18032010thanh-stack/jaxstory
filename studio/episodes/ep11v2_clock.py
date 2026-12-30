CUTS=[0, 32, 48, 75, 93, 141, 184, 231, 270, 289, 328, 351, 390]
END=390
LOAD=289
CLICK=299
REVEAL=328

def screens(f):
    if f<REVEAL:
        q=max(0,min(1,(f-LOAD)/(CLICK-LOAD-1)))
        return 26,round(99*q*q*(3-2*q))
    k=f-REVEAL
    return 600+k*44732+2718*k*k,None
