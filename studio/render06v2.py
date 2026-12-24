"""Save the three optical tests at full resolution for review."""
from episodes.ep06v2 import *

def finish(im,f):
    name={682:'01-illusion',709:'02-side',736:'03-shoe'}[f]
    Image.fromarray(im).save('../out/EP06-V2-'+name+'.jpg',quality=97,subsampling=0)
    return im
