CUTS=[0, 44, 80, 117, 162, 207, 247, 282, 325, 377, 425, 472, 533, 582, 637, 678, 758, 827, 882, 927, 999, 1052, 1105, 1140, 1170]
END=1170
LOAD=927
CLICK=970
REVEAL=999

def screens(f):
    if f < REVEAL:
        x=max(0,min(1,(f-LOAD)/40))
        return 0,int(99*x*x*(3-2*x))
    n=f-REVEAL
    return 17891+n*(39152+n*42),None
