"""Single 30 fps timeline for EP03 picture and sound."""
from bisect import bisect_right
END=1134
LOAD=844
REVEAL=924
CLICK=REVEAL-43
BELLS=[0,14,27,201,651,677,REVEAL]
COUNTS=[97,98,99,98,99,100,1000000]
CUTS=[0,55,96,133,160,187,214,238,258,294,339,379,418,454,494,528,564,616,637,663,688,736,804,LOAD,REVEAL,962,990,1044,END]
def screens(f):
 n=COUNTS[bisect_right(BELLS,f)-1]
 if LOAD<=f<REVEAL:
  u=min(1,(f-LOAD)/34)
  return n,int(99*u*u*(3-2*u))
 return n,None
