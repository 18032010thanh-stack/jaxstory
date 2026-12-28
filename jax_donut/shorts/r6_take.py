"""Direct the original 10-second take using rigid R6 actions."""
from .r6 import Pose, blend, weight, path, run_turn, fall, reach, assist, settle, stride, extent, ground_limit
from .motion import actors
from math import sin, cos, radians

def choreography(f):
    a,b=actors(f)
    run=weight(f,23,34)*(1-weight(f,76,88))
    j,plant=run_turn(f,a,run,-9.3,1.336)
    if f>=81:
        ground=fall(f,[
            (81,-2,2.04,16,-8,0,0),(88,-1.25,1.86,39,-21,-4,8),
            (96,-.52,1.04,75,-54,0,13),(100,-.34,.65,84,-47,4,12),
            (105,-.31,.80,79,-56,-2,6),(111,-.29,.69,83,-66,-4,2),
            (119,-.29,.7,83,-72,-4,1),(129,-.29,.78,77,-72,-5,0),
            (139,-.29,1.06,65,-62,0,0),(145,-.29,1.36,56,-53,0,0)])
        if f<96:
            forward=path(f,[(81,23),(88,62),(92,56),(96,46.8)])[0]
            reach(ground,forward,9*(1-weight(f,88,96)))
        j=ground if f>=88 else j
    if f>=135:
        # Backswing on the way up, then a small step into Dad's hands.
        z,t,leg,swing,arm=path(f,[
          (135,-.29,70,74,74,54),(144,-.29,55,61,71,35),
          (153,-.32,37,37,52,55),(161,-.26,31,27,41,66),
          (178,-.25,25,22,33,63),(199,-.15,2,0,0,76),
          (218,-.15,4,0,0,49),(235,-.15,0,0,0,5)])
        h=max(extent(leg),extent(swing))
        p=Pose(z,h,t,head=(a[5],a[6]+a[4]-t,a[7]),arms=(arm,arm),legs=(-leg,-swing))
        if f>=145:j=p
        if f>=218:
            j=Pose(z,2,a[4],a[3],tuple(a[5:8]),(a[8],a[9]))
            settle(f,j,218)
    dz=b[2]+sin(radians(b[4]))
    w=weight(f,86,99)*(1-weight(f,129,150))
    feet,level,lift,s,_=stride(-dz,-7.7,.96,w,True)
    d=Pose(dz,level,b[4],180,tuple(b[5:8]),tuple(b[8:10]),feet,lift=lift)
    if 126<=f<=226:
        # Keep the incoming arm out of the child's face. Dad takes a step
        # during the lift instead of pivoting both feet as a single piece.
        into=weight(f,126,145)*(1-weight(f,210,226))
        d.z+=.38*into
        d.pitch-=6*into
        reach(d, d.arms[0]*(1-into)+31*into)
    if f>=146:
        grip=weight(f,146,162)*(1-weight(f,205,222))
        assist(j,d,grip)
        if 158<=f<=208:
            step=weight(f,158,168)*(1-weight(f,197,208))
            d.legs,d.height,d.lift,_,_=stride(-d.z,-4.7,.83,step,True)
            if grip==1:assist(j,d,1)
    if f>222:settle(f,d,222)
    m=j.matrices(False)
    if 81<=f<88 or 135<=f<145:
        other=ground if f<88 else p
        t=weight(f,81,88) if f<88 else weight(f,135,145)
        target=other.matrices(False)
        m={k:blend(mat,target[k],t) for k,mat in m.items()}
    return [ground_limit(m),d.matrices(True)],plant
