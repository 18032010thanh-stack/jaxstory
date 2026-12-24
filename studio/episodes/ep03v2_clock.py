"""Frame numbers are zero-based. The music begins with the first picture."""
from bisect import bisect_right
END=1160
LOAD=848
CLICK=885
REVEAL=928
BELLS=[0,14,27,181,722,752]
COUNTS=[97,98,99,98,99,100]
CUTS=[0,53,87,120,142,165,196,214,245,267,283,310,352,377,404,429,479,510,543,578,611,654,686,708,738,768,797,831,848,928,975,1013,1080,END]
def screens(f):
 if f>=REVEAL:
  x=f-REVEAL
  # Count through a million without looping or capping at the milestone.
  return 1000+int(2380*x+37.76*x*x),None
 n=COUNTS[bisect_right(BELLS,f)-1]
 if LOAD<=f<REVEAL:
  u=min(1,(f-LOAD)/34)
  return n,int(99*u*u*(3-2*u))
 return n,None
