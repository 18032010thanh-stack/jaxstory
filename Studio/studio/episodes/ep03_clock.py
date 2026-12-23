"""Single 30 fps timeline for EP03 picture and sound."""
from bisect import bisect_right
END=1234
LOAD=944
REVEAL=1024
CLICK=REVEAL-43
BELLS=[0,14,27,201,751,777,REVEAL]
COUNTS=[97,98,99,98,99,100,1000000]
CUTS=[0,55,96,133,160,187,214,238,258,294,339,379,431,591,617,653,683,716,737,763,788,836,904,LOAD,REVEAL,1062,1090,1144,END]
SHOT_STARTS=sorted(CUTS[:-1]+[462,510,540])
def screens(f):
 n=COUNTS[bisect_right(BELLS,f)-1]
 if LOAD<=f<REVEAL:
  u=min(1,(f-LOAD)/34)
  return n,int(99*u*u*(3-2*u))
 return n,None
