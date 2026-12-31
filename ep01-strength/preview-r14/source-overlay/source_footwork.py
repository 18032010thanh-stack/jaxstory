"""Native-only stance/weight-transfer solver for Jax's short door recoil.

Original Redhead only: no skeletal/new bones, pose scaling, saved child shifts,
or changing scene geometry. Reach is physical native rigid leg with stance
at the same original material sole corner; the opposite shoe is in swing.
"""
from math import sqrt,sin,pi
from strength_core import *

def door_feet(R):
    side=('Left','Right')
    A={n:b.data.objects[R.name+' '+n+' Leg'] for n in side}
    SH={n:b.data.objects[R.name+' | '+n+' Leg'] for n in side}
    S.frame_set(123);b.context.view_layer.update()
    def geom(n):
        d=b.context.evaluated_depsgraph_get();e=SH[n].evaluated_get(d);m=e.to_mesh()
        try:
            W=A[n].matrix_world.inverted()@e.matrix_world
            return [W@v.co for v in m.vertices]
        finally:e.to_mesh_clear()
    geom0={n:geom(n) for n in side}
    def current(n):
        a=A[n];return (a.matrix_world.translation.copy(),a.matrix_world.to_quaternion(),float(a.matrix_world.to_scale().x))
    baseline={}
    for i in range(122,149):
        S.frame_set(i+1);b.context.view_layer.update()
        baseline[i]={'root':R.location.copy(),'actor_q':R.matrix_world.to_quaternion(),'native':{n:current(n) for n in side}}
    def corners(n,pivot_row):
        c,w,s=pivot_row
        unique={tuple(round(q,5) for q in x):x for x in geom0[n] if x.z<-1.999}
        return [(v,c+w@(v*s)) for v in unique.values()]
    def orient(n,row,p,desired,goalq):
        c,w,s=row;d=desired-c
        q=(goalq@(p*s)).rotation_difference(d)@goalq
        axis=d.normalized()
        choices=[]
        for ang in (0,-4,4,-8,8,-13,13,-19,19,-27,27,-39,39):
            a=Q(axis,rad(ang))@q
            lo=min((c+a@(v*s)).z for v in geom0[n])
            if lo>=desired.z-.0035:
                choices.append((abs(ang),a,lo))
        return min(choices,key=lambda z:z[0]) if choices else None
    def stance(n,first,last,at,source_anchor=None):
        choices=[]
        # Actual old held toe vertices from the real before-state, not constructed
        # fake floor points or local arrays masquerading as ground contact.
        for p,t in corners(n,baseline[at]['native'][n]):
            t.z=.003
            if source_anchor is not None:t.x,t.y=source_anchor
            out={}
            total=0.0
            for i in range(first,last+1):
                g,q,s=baseline[i]['native'][n]
                radius=p.length*s;Delta=(g-t).xy.length
                if Delta>=radius:break
                goalz=t.z+sqrt(radius*radius-Delta*Delta)
                new_root_z=baseline[i]['root'].z+goalz-g.z
                if abs(new_root_z-baseline[i]['root'].z)>.22:break
                c=V((g.x,g.y,goalz))
                hit=orient(n,(c,q,s),p,t,q)
                if not hit:break
                spin,pq,lo=hit
                e=(pq.rotation_difference(q)).angle
                total+=abs(new_root_z-baseline[i]['root'].z)*2 + e*.2 + spin*.002
                if out:
                    jump=pq.rotation_difference(out[i-1]['w']).angle
                    total+=min(jump,abs(tau-jump))
                out[i]={'w':pq,'target':t.copy(),'p':p.copy(),'root':new_root_z,'minz':lo}
            if len(out)==last-first+1:choices.append((total,out))
        if not choices:raise ValueError(('real native stance unreachable',n,first,last,at))
        return min(choices,key=lambda zz:zz[0])[1]
    left0=baseline[136]['native']['Left'][0]
    toe_ref=min(corners('Left',baseline[136]['native']['Left']),key=lambda st:(st[0].x,st[0].y))[1]
    slide=V((toe_ref.x-left0.x,toe_ref.y-left0.y,0)).normalized()
    late_shift={137:.04,138:.09,139:.14,140:.15,141:.125,142:.075,143:.026}
    for i,step in late_shift.items():
        sh=slide*step
        baseline[i]['root']+=sh
        for n in side:
            c,o,v=baseline[i]['native'][n]
            baseline[i]['native'][n]=(c+sh,o,v)
    # Move the nearer right foot away first while the left toe holds; let the
    # right side take the weight briefly and return to the left pivot.
    cases=(('Left',123,124,122),('Right',125,128,125),('Left',129,130,129),('Left',137,143,136))
    phase={}
    for n,a0,z0,t0 in cases:
        for i,x in stance(n,a0,z0,t0).items():phase[i]=(n,x)
    # Endpoint-aware continuous swing. The whole source microstep is solved
    # together so near-equal toe vertices never select a different rotation
    # branch independently at each rasterized frame.
    def ang(a,b):
        d=a.rotation_difference(b).angle
        return min(d,abs(tau-d))
    rootdz={i:0. for i in baseline}
    known={n:{122:baseline[122]['native'][n][1]} for n in side}
    for i,(n,q) in phase.items():
        known[n][i]=q['w'];rootdz[i]=q['root']-baseline[i]['root'].z
    for i in (*range(131,137),*range(144,149)):
        known['Left'][i]=baseline[i]['actor_q']
    for i in range(144,149):
        known['Right'][i]=baseline[i]['actor_q']
    limits={
        'Left':{125:.028,126:.075,127:.078,128:.028},
        'Right':{123:.038,124:.065,129:.027,130:.040,131:.060,132:.080,133:.100,
                 134:.085,135:.067,136:.049,137:.032,138:.021,139:.010,140:.007,141:.005,142:.0035,143:.002}}
    def wrow(n,i):
        b0,q,s=baseline[i]['native'][n]
        return b0+V((0,0,rootdz[i])),q,s
    def points_below(pts,pol,zcut):
        from mathutils.bvhtree import BVHTree
        out,faces=[],[]
        for poly in pol:
            arr=[pts[x] for x in poly]
            keep=[]
            for a,b0 in zip(arr[-1:]+arr[:-1],arr):
                insideA=a.z<=zcut;insideB=b0.z<=zcut
                if insideA!=insideB:
                    vv=a.lerp(b0,(zcut-a.z)/(b0.z-a.z))
                    keep.append(vv)
                if insideB:keep.append(b0)
            if len(keep)>=3:
                faces.append(list(range(len(out),len(out)+len(keep))))
                out.extend(keep)
        return BVHTree.FromPolygons(out,faces) if faces else None
    S.frame_set(123);b.context.view_layer.update()
    pol={}
    for n in side:
        d=b.context.evaluated_depsgraph_get(); e=SH[n].evaluated_get(d);m=e.to_mesh()
        try:pol[n]=[p.vertices[:] for p in m.polygons]
        finally:e.to_mesh_clear()
    def swing(n,a0,z0):
        seq=list(range(a0,z0+1));other='Left' if n=='Right' else 'Right'
        start=known[n][a0-1];end=known[n][z0+1]
        qs=[];cost=[];parents=[]
        for i in seq:
            c,w,s=wrow(n,i);bq=baseline[i]['actor_q']
            # Work in actual keyed torso-local coordinates so the whole body
            # yaw may change quickly without inducing a fake ankle kick.
            l0=baseline[a0-1]['actor_q'].inverted()@start
            l1=baseline[z0+1]['actor_q'].inverted()@end
            local_ref=l0.slerp(l1,(i-a0+1)/(z0-a0+2))
            op,_,ss=wrow(other,i);oq=known[other][i]
            stance_tree=points_below([op+oq@(v*ss) for v in geom0[other]],pol[other],1.09)
            lo_mode=limits[n][i]; candidates=[]
            x0,y0=bq@V((1,0,0)),bq@V((0,1,0))
            signed=1 if n=='Right' else -1
            for ar in range(-45,46,3):
                for rr in range(-39,40,3):
                    if abs(ar)+abs(rr)>71:continue
                    q=bq@Q((1,0,0),rad(ar))@Q((0,1,0),rad(rr))
                    points=[c+q@(v*s) for v in geom0[n]]
                    lo=min(v.z for v in points)
                    if not lo_mode<=lo<=min(.26,lo_mode+.142):continue
                    toe=c+q@V((0,0,-2*s))
                    t0=op+oq@V((0,0,-2*ss))
                    lat=(toe-t0).dot(x0)*signed
                    if lat<.47:continue
                    trial=points_below(points,pol[n],1.09)
                    if stance_tree and trial and trial.overlap(stance_tree):continue
                    local=bq.inverted()@q
                    pose=ang(local,local_ref)
                    cost0=(lo-lo_mode)*2.1+pose*.08+max(0,.82-lat)*.1
                    candidates.append((q,local,cost0,lo))
            if not candidates:
                raise ValueError(('no safe continuation in original leg',n,i,lo_mode))
            # Keep all angular neighborhoods rather than newest greedy solution.
            candidates.sort(key=lambda x:x[2]);candidates=candidates[:115]
            if not qs:
                r=[];p=[]
                for _q,lc,w0,_lo in candidates:
                    r.append(w0+ang(l0,lc)**2*3.1);p.append(None)
            else:
                r=[];p=[]
                for _q,lc,w0,_lo in candidates:
                    v,k0=min((cost[-1][j]+ang(prev[1],lc)**2*3.1,j)for j,prev in enumerate(qs[-1]))
                    r.append(w0+v);p.append(k0)
            qs.append(candidates);cost.append(r);parents.append(p)
        j=min(range(len(qs[-1])),key=lambda k0:cost[-1][k0]+ang(qs[-1][k0][1],l1)**2*3.1)
        for k0 in range(len(seq)-1,-1,-1):
            known[n][seq[k0]]=qs[k0][j][0];j=parents[k0][j]
    swing('Left',125,128);swing('Right',123,124);swing('Right',129,143)
    proof=[]
    # The upper body's resolved XY, door and hands stay exact; a measured tiny
    # hip Z compensation during true weight transfer is physically necessary.
    for i in range(123,149):
        S.frame_set(i+1)
        if i in phase:
            R.location=baseline[i]['root']+V((0,0,rootdz[i]));k(R,i+1,'location')
        b.context.view_layer.update()
        for n in side:
            a=A[n];q=known[n][i]
            if a.parent!=R:raise ValueError('unexpected genuine native leg hierarchy')
            setq(a,i+1,R.matrix_world.to_quaternion().inverted()@q)
        if i in phase:
            n,x=phase[i];b.context.view_layer.update()
            actual=A[n].matrix_world@x['p']
            proof.append({'ordinal':i,'planted':n,'actual_world_material_vertex':list(actual),
                          'native_vertex_local':list(x['p']),'expected_true_anchor':list(x['target']),
                          'residual':(actual-x['target']).length,'support_nominal':x['minz'],'hip_delta':rootdz[i]})
    S['native_source_step_physical_stance_vertex']=__import__('json').dumps(proof)
    return proof
