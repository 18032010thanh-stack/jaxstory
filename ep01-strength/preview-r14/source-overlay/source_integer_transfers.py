"""Retain genuinely planted material points at full picture frames.
Targeted continuous shoe deployment only where the original heel transfer popped.
"""
from strength_core import *
import math

def nudge_integer_transfers(R,proof):
    # This stage has only the stock Redhead one-piece, rigid block legs.
    A={n:b.data.objects[R.name+' '+n+' Leg']for n in ('Left','Right')}
    leaf={n:b.data.objects[R.name+' | '+n+' Leg']for n in A}
    fixed={row['ordinal']:row for row in proof}
    P={};F={}
    S.frame_set(123);b.context.view_layer.update()
    for n,a in A.items():
        dep=b.context.evaluated_depsgraph_get();e=leaf[n].evaluated_get(dep);m=e.to_mesh()
        try:
            fi=a.matrix_world.inverted()@e.matrix_world
            F[n]=[fi@q.co for q in m.vertices]
        finally:e.to_mesh_clear()
    for i in range(125,149):
        S.frame_set(i+1);b.context.view_layer.update()
        P[i]={'root':R.location.copy(),'worldq':R.matrix_world.to_quaternion(),
              'legs':{n:{'center':a.matrix_world.translation.copy(),'world':a.matrix_world.to_quaternion(),
                       'scale':float(a.matrix_world.to_scale().x),'q':a.rotation_quaternion.normalized()}
                      for n,a in A.items()}}
    def lower(n,q,pos0,s):
        return min((pos0+q@(v*s)).z for v in F[n])
    def encode_midpoints():
        plans=[]
        for i,old,new,alpha in [(128,128,129,.53),(129,128,129,.47),(130,129,131,.60)]:
            n=fixed[i]['planted'];r='Left' if n=='Right' else 'Right'
            p=V(fixed[i]['native_vertex_local']);v=V(fixed[i]['expected_true_anchor'])
            pr=P[i];a=pr['legs'][n];f=pr['legs'][r];Q0=pr['worldq']
            stride=(V((v.x-a['center'].x,v.y-a['center'].y,0))).normalized()
            desired=Q0@(P[old]['legs'][r]['q'].slerp(P[new]['legs'][r]['q'],alpha))
            ball=None
            for sl in (0.,.025,.055,.08,.11,.138,.172,.207):
                drift=stride*sl
                cen=a['center']+drift
                rad0=p.length*a['scale'];xy=(v-cen).xy.length
                if xy>=rad0:continue
                dz=v.z+math.sqrt(rad0*rad0-xy*xy)-cen.z
                if abs(dz)>.1:continue
                d=drift+V((0,0,dz));ccen=a['center']+d;sc=f['center']+d
                diff=v-ccen
                qp=(a['world']@(p*a['scale'])).rotation_difference(diff)@a['world']
                opts=[(abs(k),qq) for k in (0,2,-2,4,-4,7,-7,10,-10,15,-15)
                            if lower(n,(qq:=Q(diff.normalized(),rad(k))@qp),ccen,a['scale'])>-.004]
                if not opts:continue
                qn=min(opts,key=lambda y:y[0])[1]
                for xx in range(-12,13,2):
                  for yy in range(-12,13,2):
                    for zz in (0,-4,4):
                      qv=Q(Q0@V((1,0,0)),rad(xx))@Q(Q0@V((0,1,0)),rad(yy))@Q((0,0,1),rad(zz))@desired
                      z0=lower(r,qv,sc,f['scale'])
                      if not .005<=z0<=.15:continue
                      ang=qv.rotation_difference(desired).angle;ang=min(ang,abs(tau-ang))
                      c=ang*1.6+.38*sl+abs(z0-.014)*.31+abs(dz)*.65
                      if ball is None or ball[0]>c:ball=(c,d,qn,qv,z0)
            if ball is None:raise ValueError(('no genuine support-preserving intermediate',i))
            _,delta,qn,qv,low=ball
            plans.append((i,pr['root']+delta,{n:Q0.inverted()@qn,r:Q0.inverted()@qv},low,n,p,v))
        return plans
    plans=encode_midpoints()
    # Hold an actually planted last picture instead of snapping a lifted
    # cardboard heel to a cosmetic neutral pose at the next frame. Keep the
    # same temporal face/palm payoff; only tiny final body pivot is settled.
    freeze=140
    pr=P[freeze]
    aa=pr['legs']['Right']
    rootfree=pr['root']
    right=aa['world'];best=None
    for xx in range(-10,11):
      for yy in range(-10,11):
        v=Q(pr['worldq']@V((1,0,0)),rad(xx))@Q(pr['worldq']@V((0,1,0)),rad(yy))@right
        lo=lower('Right',v,aa['center'],aa['scale'])
        if -.002<=lo<=.008:
            score=abs(xx)+abs(yy)+abs(lo-.002)*30
            if best is None or best[0]>score:best=(score,v,lo)
    if best is None:raise ValueError('No genuine settled right toe for reaction hold')
    proof[:] = [a for a in proof if a['ordinal']<=freeze]
    for i,root,quats,low,n,p,v in plans:
        S.frame_set(i+1);pos(R,i+1,root)
        for key,q in quats.items():setq(A[key],i+1,q)
        b.context.view_layer.update()
        item=fixed[i];hit=A[n].matrix_world@p
        item.update(actual_world_material_vertex=list(hit),residual=(hit-v).length,hip_delta=item['hip_delta']+root.z-P[i]['root'].z)
    # Ease the moving side slowly into the nearest legal planted world pose,
    # then maintain stable XY/root and both leg rotations through source cut.
    lock_q={'Left':pr['legs']['Left']['world'],'Right':best[1]}
    for i in range(141,149):
        S.frame_set(i+1);pos(R,i+1,rootfree)
        Q0=R.matrix_world.to_quaternion()
        w0=pr['legs']['Right']['world'].slerp(lock_q['Right'],min(1,(i-140)/3))
        # Once fully set, tiny torso-yaw tail remains in the approved upper pose;
        # foot rotation is compensated in original native local controls only.
        setq(A['Left'],i+1,Q0.inverted()@lock_q['Left'])
        setq(A['Right'],i+1,Q0.inverted()@w0)
    S['native_source_step_physical_stance_vertex']=__import__('json').dumps(proof)
    S['native_real_held_ending_soles']=__import__('json').dumps({'start':141,'end':148,'right_calculated_min':best[2],
          'preserved_local_head_arm_door_camera':True})
    return proof
