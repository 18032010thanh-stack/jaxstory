"""Private candidate R14 source-causal replacements on the unchanged native rig.

No render and no current provider-state modification. All ordinals below are 30fps
mapped to actual source video even ordinals, not a new script/retime length.
"""
from strength_core import *

def s01_reveal(R, F, handle, K, CPOSE):
    # The visible actual handle moves only after Jax leans in and grasps.
    # At 123 the wrist lets go and Jax steps away from the swept door before it continues under momentum.
    angles={118:0,119:0,120:0,121:0,122:-5,123:-11,124:-23,
            125:-40,126:-59,127:-73,128:-79,129:-79}
    for i,d in angles.items():
        setq(F,i+1,Q((0,0,1),rad(d)))
    setq(F,149,Q((0,0,1),rad(-79)))
    reach=[]
    rarm=b.data.objects[R.name+' Right Arm']
    foot=b.data.objects[R.name+' | Left Leg']
    trial=[
        (118,44,-26,0,26,135),(119,44,-34,1,30,135),(120,44,-42,2,20,135),
        (121,44,-48,3,11,135),(122,43,-53,4,10,135),(123,42,-59,8,9,135),
        (124,17,-43,9,4,135),(125,31,-31,7,1,135),(126,39,-20,4,-3,135),(128,44,-13,5,-6,135),
        (129,44,-13,5,-8,135),(130,39,-21,4,-10,135),
        (131,29,-37,8,-8,135),(132,9,-63,13,-5,135),
        (133,-17,-91,15,-2,135),(134,-48,-113,23,1,135),
        (135,-66,-126,26,1,135),(136,-72,-130,26,0,135),
        (137,-74,-127,25,0,135),(139,-76,-125,24,2,135),
        (144,-75,-125,24,1,135),(148,-74,-125,24,0,135),
    ]
    active_step={123:(-.015,-.025,-4,4),124:(0,-.45,0,0),
                 125:(0,-.32,-7,7),126:(0,-.15,-4,2)}
    for i,yaw,ra,roll,head_turn,misc in trial:
        dx,dy,lstep,rstep=active_step.get(i,(0,0,0,0))
        CPOSE(R,i+1,K,(-3.22+dx,-1.84+dy),yaw,la=-11,ra=ra,fl=roll,hy=head_turn,
              ll=lstep,rl=rstep,hx=(7 if i>=135 else 0),ex=misc)
        k(R,i+1,'rotation_quaternion')
    # One grounded half-step backward creates clearance from the free edge
    # without a sleeve-through-door interpolation. Actual path sampled 16x/frame.
    for i,x,y,yaw,arm,swivel in [(123,-3.61,-2.18,31,-47,-11),
        (124,-3.80,-2.33,22,-43,-9),(125,-3.74,-2.38,30,-31,-7),
        (126,-3.65,-2.39,37,-20,-4),(127,-3.53,-2.25,41,-15,-5),
        (128,-3.43,-2.03,43,-13,-5),(129,-3.26,-1.87,44,-13,-5)]:
        S.frame_set(i+1)
        R.location.x=x;R.location.y=y;k(R,i+1,'location')
        setq(R,i+1,uq_local(0,0,yaw))
        setq(rarm,i+1,uq_local(arm,swivel,0))
    S.frame_set(130);b.context.view_layer.update()
    # Keep the real projected mesh sole contact from the pre-turn. The root
    # pivots around that point instead of sliding two rigid soles along the floor.
    local_floor=V((0,0,-1))
    floor_pivot=foot.matrix_world@local_floor
    for i in range(130,149):
        S.frame_set(i+1);b.context.view_layer.update()
        drift=(foot.matrix_world@local_floor)-floor_pivot
        R.location.x-=drift.x; R.location.y-=drift.y
        k(R,i+1,'location')
    # A real Minkowski-visible native palm surface point. Only the existing one
    # rigid R6 arm control rotates. The point comes from its existing beveled mesh's
    # broad y=-0.5 front face; z remains at the distal end. No bone/mesh/reach scale.
    for i in (121,122):
        S.frame_set(i+1);b.context.view_layer.update()
        desired=handle.matrix_world@V((-.232,-.091,-.225))
        shoulder=rarm.matrix_world.translation.copy()
        q=desired-shoulder
        native_radius=q.length/float(rarm.matrix_world.to_scale().x)
        local=V((.46,-.499,-max(0,native_radius*native_radius-.46*.46-.499*.499)**.5))
        if not -1.444<local.z<-1.025:
            raise ValueError(f'Ordinal {i}: handle beyond distal native palm band: {local.z}')
        basis=rarm.matrix_world.to_quaternion()
        delta=(basis@local).rotation_difference(q)
        rarm.rotation_mode='QUATERNION'
        rarm.rotation_quaternion=rarm.rotation_quaternion@(basis.inverted()@delta@basis)
        k(rarm,i+1,'rotation_quaternion')
        b.context.view_layer.update()
        gap=(rarm.matrix_world@local-desired).length
        if gap>1e-4:raise ValueError((i,gap))
        reach.append([i,list(local),list(desired),gap])
    temple=b.data.objects[R.name+' | Head']
    for i in range(135,149):
        S.frame_set(i+1);b.context.view_layer.update()
        wanted=temple.matrix_world@V((.86,-.08,.35))
        shoulder=rarm.matrix_world.translation.copy()
        v=wanted-shoulder
        radius=v.length/float(rarm.matrix_world.to_scale().x)
        palm=V((.46,-.499,-max(0,radius*radius-.46*.46-.499*.499)**.5))
        if not -1.444<palm.z<-1.02:raise ValueError(('reachable near temple pose',i,palm.z))
        basis=rarm.matrix_world.to_quaternion()
        change=(basis@palm).rotation_difference(v)
        rarm.rotation_quaternion=rarm.rotation_quaternion@(basis.inverted()@change@basis)
        k(rarm,i+1,'rotation_quaternion')
    # Source holds both eyes and mouth open/readable from f135 to exit.
    # The genuine approved forelock formerly grazed one eye ray at f136.
    # Two degrees of tuck release its line of sight, without touching hair,
    # body, camera, wardrobe or the already solved arm-to-temple track.
    S.frame_set(137)
    nod=b.data.objects[R.name+' Head']
    setq(nod,137,nod.rotation_quaternion.copy()@Q((1,0,0),rad(-2)))
    return reach

def s01_release_sign(sign, D, hand):
    # F97 is the last actual palm-held frame authored by caller. From 98
    # independent center/quaternion keys, never parent/constraint follow.
    # Camera-facing broad HELP becomes an edge-on plane before Dad comes
    # down; the timber balances/settles on existing coffee table, not an air hold.
    S.frame_set(98);b.context.view_layer.update()
    plate=b.data.objects['Two-sided ivory sign plate']
    q0=sign.rotation_quaternion.copy()
    center=hand(D,'Left')+q0@plate.location
    # Smooth snapped tip away, decelerating onto a real existing surface.
    # Relative to story living set's known original origin x=180.
    poses=[
        (97,center,q0),
        (98,V((177.00,-.44,9.97)),uq_local(31,13,179)),
        (99,V((176.95,.312,9.99)),uq_local(45,10,179)),
        (100,V((176.85,1.01,9.84)),uq_local(57,8,179)),
        (102,V((176.70,2.62,9.41)),uq_local(78,2,179)),
        (104,V((176.54,4.00,8.64)),uq_local(87,0,178)),
        (107,V((176.295,5.79,6.79)),uq_local(90,0,176)),
        (109,V((176.13,6.81,5.40)),uq_local(89.5,0,175)),
        (110,V((176.05,7.30,4.48)),uq_local(90,0,175)),
        (112,V((175.20,7.30,3.04)),uq_local(90,0,174)),
        (113,V((174.88,7.30,2.32)),uq_local(90,0,174)),
        (114,V((174.67,7.30,1.75)),uq_local(90,0,174)),
        (115,V((174.63,7.30,1.632)),uq_local(90,0,174)),
        (117,V((174.62,7.30,1.632)),uq_local(90,0,174)),
    ]
    for i,xyz,rot in poses:
        pos(sign,i+1,xyz-rot@plate.location)
        setq(sign,i+1,rot)
    # Distinct flat parked body: no recoil parent, no cut to invalid sign.
    return [i for i,_,_ in poses]

def uq_local(x,y,z):
    return Q((0,0,1),rad(z))@Q((0,1,0),rad(y))@Q((1,0,0),rad(x))
