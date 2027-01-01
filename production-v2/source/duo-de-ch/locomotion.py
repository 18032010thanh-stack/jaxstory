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

def validate(actor,track,events=()):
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
            raise ValueError(('NO_STANCE',actor,t[0][3],t[-1][3]))
    for row in track:
        f,root,*feet=row
        assert len(feet)==2 and all(feet) and all(isfinite(x) for x in root)
        if exempt(actor,f,events) or not last or f-last[0]!=2:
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
    def __init__(self,s):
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
        counts={k:validate(k,t,EXCEPTIONS) for k,t in self.samples.items()}
        print('GROUND_QA',counts,flush=True)
