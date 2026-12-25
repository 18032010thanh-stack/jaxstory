CUTS=[0, 23, 44, 80, 110, 140, 171, 202, 234, 266, 300, 325, 384, 418, 483, 524, 556, 600, 644, 697, 750, 820, 885, 945, 996, 1050, 1140]
END=1140
LOAD=750
CLICK=791
REVEAL=820

def screens(f):
    if f<REVEAL:
        t=max(0,min(1,(f-LOAD)/(CLICK-LOAD-1)))
        return 0,round(99*t*t*(3-2*t))
    n=f-REVEAL
    return 16284+n*(20515+9*n),None
