"""No Reaction • 30 fps, exclusive ends, one continuous music bed."""
from bisect import bisect_right
LOAD,CLICK,REVEAL,END=848,885,928,1110
LIVE,RETURN=153,716
BEATS=[
 (0,'lockout'),(21,'barrier'),(54,'boast'),(87,'double_team'),(118,'resolve'),
 (LIVE,'live_bet'),(188,'found_stream'),(218,'lemon'),(264,'sour_face'),
 (329,'triple_scoop'),(388,'brain_freeze'),(455,'shaken'),(510,'fizz'),
 (568,'foam_beard'),(601,'send_it'),(650,'chain_reaction'),(RETURN,'return'),
 (747,'not_again'),(785,'secret'),(817,'check_channel'),(LOAD,'subscribe_loading'),
 (REVEAL,'proof'),(964,'double_take'),(999,'open_gate'),(1032,'guest_of_honor'),
 (1074,'last_laugh')]
CUTS=[x for x,_ in BEATS]+[END]
NAMES=[n for _,n in BEATS]
def screens(f):
    if f>=REVEAL:
        k=f-REVEAL
        return 100+27680*k+51*k*k,None
    if f>=LOAD:
        u=min(1,(f-LOAD)/34)
        return 0,int(99*u*u*(3-2*u))
    return 0,None
