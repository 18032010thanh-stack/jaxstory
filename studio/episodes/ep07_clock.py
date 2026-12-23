CUTS=[0, 24, 47, 89, 127, 158, 194, 244, 320, 383, 447, 491, 553, 611, 654, 693, 750]
END=750
LOAD=491
CLICK=524
REVEAL=553

def screens(f):
    if f>=REVEAL:
        t=f-REVEAL
        return 775+t*37050+69*t*t,None
    if f>=LOAD:
        t=min(1,(f-LOAD)/(CLICK-LOAD-2))
        return 0,int(99*t*t*(3-2*t))
    return 0,None

# The same event drives the palm, cap, amplitude, pitch and lights.
KICKS=[137,168,195,210,225,240,247,255,262,270,285,292,300,307,315,330,337,345,352,360,375,390,397,405,412,420,427,435,442,705,720,735]
NOTES=[(f,-1 if i%2==0 else 1) for i,f in enumerate(KICKS)]
