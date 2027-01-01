"""Ground locomotion invariants. Units are world-space R6 stud lengths, not pixels."""
from math import dist, isfinite
from collections import defaultdict

# Timing limits refer to the original 60 Hz scene, not to screen displacement.
# Only the rejected contestant falls, the next entrant still needs foot contact.
ENTRANCES={'Applicant 1':(227,461),'Applicant 2':(437,763),
           'Applicant 3':(764,1179),'Applicant 4':(1164,1486),
           'Applicant 5':(1180,1789),'Applicant 6':(1487,2176)}
EXCEPTIONS=[
    ('Applicant 1',437,461,'trapdoor'),('Applicant 2',738,763,'trapdoor'),
    ('Applicant 3',1134,1179,'trapdoor'),('Applicant 4',1455,1486,'trapdoor'),
    ('Applicant 5',1770,1789,'trapdoor')]
def exempt(actor,f,events):
    for who,a,z,reason in events:
        assert a<=z and reason in ('flight','teleport','trapdoor','knockback','carried','vehicle','jump')
        if actor==who and a<=f<=z:return True
    return False

# The football fantasy changes to a posed team lineup on this edit.
# Split just the transition. Both sides, including frame 1688, stay checked.
CUTS={'S06_FIELD_G':(1688,)}

def validate(actor,track,events=(),cuts=()):
    """Rows are (native frame, root xyz, left sole samples, right sole samples).
    Keep the same sole vertex across two evaluations. Heel/toe rollover is legal.
    """
    moving=0
    run=[]
    last=None
    def gate(t):
        if not t:return
        travel=sum(row[0] for row in t)
        if travel<.32:return
        # Moving the root and both feet by the same vector is never a step.
        if max(row[2] for row in t)<.026 and min(row[1] for row in t)>.62:
            raise ValueError(('ROOT_SLIDE',actor,t[0][3],t[-1][3],travel))
        if travel>1.2 and sum(row[4] for row in t)<.05:
            raise ValueError(('FROZEN_LEGS',actor,t[0][3],t[-1][3]))
        if len(t)>=4 and travel>.58 and all(row[1]>.67 for row in t):
            raise ValueError(('NO_STANCE',actor,t[0][3],t[-1][3],t[-5:]))
    for row in track:
        f,root,*feet=row
        assert len(feet)==2 and all(feet) and all(isfinite(x) for x in root)
        if f in cuts or exempt(actor,f,events) or not last or f-last[0]!=2:
            gate(run)
            run=[]
            last=None if exempt(actor,f,events) else row
            continue
        step=dist(last[1][:2],root[:2])
        if step>1.6:raise ValueError(('UNDECLARED_TELEPORT',actor,f,step))
        if step>.012:
            moving+=1
            slips=[]
            change=[]
            for a,b in zip(last[2:],feet):
                assert len(a)==len(b)
                # During contact, the lowest heel or toe remains planted.
                h=min(p[2] for p in a)
                h2=min(p[2] for p in b)
                candidates=[dist(p[:2],q[:2]) for p,q in zip(a,b) if p[2]<h+.10 or q[2]<h2+.10]
                slips.append(min(candidates))
                change.append(max(dist(tuple(x-y for x,y in zip(p,last[1])),
                                       tuple(x-y for x,y in zip(q,root))) for p,q in zip(a,b)))
            run.append((step,min(slips)/step,max(change),f,max(slips)))
            if len(run)>=5:gate(run[-5:])
        else:
            gate(run)
            run=[]
        last=row
    gate(run)
    return moving

class GroundQA:
    def __init__(self,s,tag):
        self.cuts=CUTS.get(tag,())
        self.actors=[]
        self.samples=defaultdict(list)
        for root in s.objects:
            if root.type!='EMPTY':continue
            legs=[s.objects.get(root.name+' | '+side+' Leg') for side in ('Left','Right')]
            if not all(legs):continue
            vertices=[]
            for mesh in legs:
                low=min(v.co.z for v in mesh.data.vertices)
                pts=[v.co.copy() for v in mesh.data.vertices if v.co.z<=low+.025]
                vertices.append(pts)
            self.actors.append((root,legs,vertices))
    def sample(self,f):
        for root,legs,vertices in self.actors:
            # An applicant parked for a later scene is not crossing the set.
            # Check the complete authored entrance, including the previous cut.
            if root.name in ENTRANCES:
                a,z=ENTRANCES[root.name]
                if f<a or f>z:continue
            if all(x.hide_render for x in legs):continue
            pos=tuple(root.matrix_world.translation)
            if pos[2]<0:continue  # hidden storage underneath the set, after the fall
            soles=[tuple(tuple(mesh.matrix_world@p) for p in pts) for mesh,pts in zip(legs,vertices)]
            self.samples[root.name].append((f,pos,*soles))
    def verify(self):
        counts={k:validate(k,t,EXCEPTIONS,self.cuts) for k,t in self.samples.items()}
        print('GROUND_QA',counts,flush=True)

def strides(path):
    """Index each plant by distance travelled. Double support at the endpoints."""
    length=[0.]
    for a,b in zip(path,path[1:]):
        length.append(length[-1]+dist(a,b))
    if length[-1]<.32:return
    count=1+max(1,round(length[-1]/1.12))
    for i,d in enumerate(length):
        u=.5+d*(count-1)/length[-1]
        k=min(count-1,int(u))
        t=u-k
        if k==0:t=2*t-1
        elif k==count-1:t*=2
        # Each leg keeps its target throughout its support interval.
        def key(n):
            if n<0:return 0
            if n>=count:return len(path)-1
            return min(range(len(path)),key=lambda j:abs(length[j]-n*length[-1]/(count-1)))
        yield i,k%2,key(k),key(k-1),key(k+1),t

def plan_steps(scene,seq,tag):
    """Replant the two background approaches on the court, never the team photo."""
    names={'S05_H4b':['Applicant 5'],'S06_COURT_F':['Applicant 5','Applicant 6']}.get(tag,[])
    plans=defaultdict(list)
    for name in names:
        root=scene.objects[name]
        joints=[scene.objects[name+' '+side+' Leg'] for side in ('Left','Right')]
        group=[]
        def bake():
            if len(group)<3:return
            for i,stance,plant,a,z,t in strides([r[1] for r in group]):
                for side,joint in enumerate(joints):
                    if side==stance:
                        target=group[plant][2][side]
                        facing=group[plant][3]
                        lift=0.
                    else:
                        target=group[a][2][side].lerp(group[z][2][side],t*t*(3-2*t))
                        lift=.145*16*t*t*(1-t)*(1-t)
                        facing=group[a][3].slerp(group[z][3],t*t*(3-2*t))
                    plans[group[i][0]].append((joint,target,lift,facing))
        for row in seq:
            f=row['source_native_f']
            if exempt(name,f,EXCEPTIONS):continue
            scene.frame_set(row['blender_local_f'])
            xy=tuple(root.matrix_world.translation[:2])
            if group and (f-group[-1][0]!=2 or dist(xy,group[-1][1])<=.012):
                bake()
                group=[]
            group.append((f,xy,[j.matrix_world.translation.copy() for j in joints],root.matrix_world.to_quaternion()))
        bake()
    if tag=='S05_H4b':
        print('PLANT_PLAN',tag,len(plans),flush=True)
        assert all(plans.get(f) for f in range(1216,1228,2)), 'Missing S05 support keys'
    return plans

def pose_steps(entries):
    """Single rigid R6 leg. Rotate at the hip, then seat the actual lowest sole point."""
    from mathutils import Vector, Matrix
    from math import asin
    undo=[]
    down=Vector((0,0,-1))
    for joint,target,lift,facing in entries:
        mesh=next(o for o in joint.children_recursive if o.type=='MESH' and o.name.endswith((' | Left Leg',' | Right Leg')))
        undo.append((joint,joint.matrix_basis.copy()))
        hip=joint.matrix_world.translation.copy()
        local=joint.matrix_world.inverted() @ mesh.matrix_world
        points=[local @ Vector(p) for p in mesh.bound_box]
        reach=-min(v.z for v in points)
        assert 1.6<reach<2.4,(joint.name,reach)
        offset=target-hip
        offset.z=0
        axis=down.cross(offset)
        swing=Matrix.Rotation(asin(min(.60,offset.length/reach)),4,axis) if axis.length>1e-6 else Matrix.Identity(4)
        yaw=facing.to_euler('XYZ').z
        pose=swing @ Matrix.Rotation(yaw,4,'Z')
        # Same standing sole plane as the neutral court rig at z=3.044.
        hip.z=3.044-1.-reach+lift-min((pose @ v).z for v in points)
        pose.translation=hip
        # Solve from the actual sole, including the mesh's local offset. Keep
        # the planted foot facing fixed while the torso changes direction.
        center=sum((v for v in points if v.z < -reach+.025),Vector((0,0,0)))
        center/=sum(v.z < -reach+.025 for v in points)
        residual=target-(pose @ center)
        pose.translation+=Vector((residual.x,residual.y,0))
        joint.matrix_world=pose
        # Read back after depsgraph evaluation. Animated parents may reapply
        # authored keys. Resolve any remaining error on the rigid child.
        import bpy
        bpy.context.view_layer.update()
        goal=pose @ local
        if any(abs(x-y)>1e-5 for a,b in zip(goal,mesh.matrix_world) for x,y in zip(a,b)):
            undo.append((mesh,mesh.matrix_basis.copy()))
            mesh.matrix_world=goal
            bpy.context.view_layer.update()
        assert all(abs(x-y)<.001 for a,b in zip(goal,mesh.matrix_world) for x,y in zip(a,b)), ('PLANT_DRIFT',joint.name)
    return undo
