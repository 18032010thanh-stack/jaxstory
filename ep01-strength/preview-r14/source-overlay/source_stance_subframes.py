"""Keep real planted material toe during interpolation, not only at rasters."""
from strength_core import *
import json,math

def keep_doorstance_between_frames(R, proof):
    leg={n:b.data.objects[R.name+' '+n+' Leg'] for n in ('Left','Right')}
    fs={}
    S.frame_set(123);b.context.view_layer.update()
    for n,a in leg.items():
        o=b.data.objects[R.name+' | '+n+' Leg'];dep=b.context.evaluated_depsgraph_get()
        ed=o.evaluated_get(dep);m=ed.to_mesh()
        try:
            w=a.matrix_world.inverted()@ed.matrix_world
            fs[n]=[w@v.co for v in m.vertices]
        finally:ed.to_mesh_clear()
    known={e['ordinal']:e for e in proof}
    todo=[];transfer=(124,127,128,129,130,140,141,142)
    # Keep published integer stance poses. Whole handoffs are one short
    # hemisphere-aligned geodesic per original leg, never seven individually
    # solved pose branches near the same full-frame transition.
    ends={}
    for i in transfer:
        pool={}
        for n in leg:
            S.frame_set(i+1);q0=leg[n].rotation_quaternion.normalized()
            S.frame_set(i+2);q1=leg[n].rotation_quaternion.normalized()
            if q0.dot(q1)<0.:q1.negate()
            pool[n]=(q0,q1)
        ends[i]=pool
    
    for i in (*range(122,131),*range(137,143)):

        p=known[123 if i==122 else (140 if i>140 else i)];n=p['planted'];r='Right' if n=='Left' else 'Left'
        a=leg[n];sw=leg[r];a0=V(p['native_vertex_local']);want=V(p['expected_true_anchor'])
        for j in range(1,8):
            f=j/8;S.frame_set(i+1,subframe=f);b.context.view_layer.update()
            if i in transfer:
                base=R.matrix_world.to_quaternion()
                qq={key:x0.slerp(x1,f) for key,(x0,x1) in ends[i].items()}
                lows=[]
                for nn,v in qq.items():
                    pit=leg[nn].matrix_world.translation.copy()
                    sc=float(leg[nn].matrix_world.to_scale().x)
                    wq=base@v
                    lows.append(min((pit+wq@(u*sc)).z for u in fs[nn]))
                current=R.location.copy()
                current.z+=.002-min(lows)
                todo.append((i+1+f,current,n,qq[n],r,qq[r],.002))
                continue
            c=a.matrix_world.translation.copy();cw=a.matrix_world.to_quaternion()
            ss=float(a.matrix_world.to_scale().x);s0=sw.matrix_world.translation.copy()
            swq=sw.matrix_world.to_quaternion();sp=float(sw.matrix_world.to_scale().x)
            dz=want.z+(max(0,(a0.length*ss)**2-(want-c).xy.length_squared))**.5-c.z
            newc=c+V((0,0,dz));des=want-newc
            q0=(cw@(a0*ss)).rotation_difference(des)@cw
            # Minimum adjustment of real native rotation that does not sink any
            # corner of the actual stance shoe. Pivots around the original toe.
            cand=[]
            for y in (0,-2,2,-4,4,-7,7,-11,11,-17,17,-23,23,-31,31):
                q=Q(des.normalized(),rad(y))@q0
                low=min((newc+q@(z*ss)).z for z in fs[n])
                cand.append((max(0.,-low)*60+abs(y)*.001,q,low))
            _,qa,stlow=min(cand,key=lambda z:z[0])
            newsc=s0+V((0,0,dz))
            old=min((newsc+swq@(z*sp)).z for z in fs[r])
            old_arm=swq
            if old<-.0025:
                # Recover a few millimetres of clearance during swing. The
                # moving foot is still unconstrained; no artificial floor slide.
                pa=R.matrix_world.to_quaternion()
                opts=[]
                for ax in (V((1,0,0)),V((0,1,0)),V((1,1,0)),V((-1,1,0))):
                    for deg0 in range(-24,25,2):
                        v=Q(pa@ax.normalized(),rad(deg0))@swq
                        zl=min((newsc+v@(g*sp)).z for g in fs[r])
                        if zl>=-.001:
                            opts.append((abs(deg0)+abs(zl-.015)*5,v))
                if opts:old_arm=min(opts,key=lambda q:q[0])[1]
            wide=R.matrix_world.to_quaternion().inverted()
            v=R.location.copy();v.z+=dz
            todo.append((i+1+f,v,n,wide@qa,r,wide@old_arm,stlow))
    for f,v,n,qa,r,qr,low in todo:
        pos(R,f,v);setq(leg[n],f,qa);setq(leg[r],f,qr)
    S['native_exact_stance_interpolation_cues']=json.dumps({'subframe_count':len(todo),'minimum_predicted_stance_clearance':min(q[-1]for q in todo),'continuous_local_transfer_ordinal_intervals':[[i,i+1]for i in transfer]})
    return len(todo)
