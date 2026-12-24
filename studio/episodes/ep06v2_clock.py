CUTS=[0, 44, 80, 117, 162, 207, 247, 282, 325, 377, 425, 472, 533, 582, 627, 660, 682, 737, 766, 836, 882, 912, 962, 1003, 1075, 1128, 1170]
END=1170
LOAD=1003
CLICK=1046
REVEAL=1075

def screens(f):
    if f < REVEAL:
        x=max(0,min(1,(f-LOAD)/40))
        return 0,int(99*x*x*(3-2*x))
    n=f-REVEAL
    return 17891+n*(39152+n*42),None
