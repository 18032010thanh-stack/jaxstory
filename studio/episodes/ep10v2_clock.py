CUTS=[0, 45, 67, 90, 135, 160, 181, 232, 270, 292, 334, 356, 379, 420]
END=420
LOAD=292
CLICK=305
REVEAL=334

def screens(f):
    if f<REVEAL:
        q=max(0,min(1,(f-LOAD)/(CLICK-LOAD-1)))
        return 26,round(99*q*q*(3-2*q))
    k=f-REVEAL
    return 3280+k*62547+1574*k*k,None
