"""Animate the approved native poses in scene space at the original 30 Hz."""
import bpy as b, math, os
from mathutils import Quaternion as Q, Vector as V
from pathlib import Path
def smooth(u):
    u=min(1,max(0,u))
    return u*u*(3-2*u)
def animate(S,C,start,end,k,tag):
    out=Path(os.environ['RUNNER_TEMP'])/'frames'
    out.mkdir(exist_ok=True)
    loc=C.location.copy()
    rot=C.matrix_world.to_quaternion()
    lens=C.data.lens
    orig={}
    def pose(o,x=0,y=0,z=0):
        if not o:return
        if o.name not in orig:
            orig[o.name]=o.matrix_basis.to_quaternion()
        o.rotation_mode='QUATERNION'
        o.rotation_quaternion=orig[o.name]@Q((0,0,1),math.radians(z))@Q((0,1,0),math.radians(y))@Q((1,0,0),math.radians(x))
    def joint(role,part='Head'):
        ob=S.objects.get(role+' | '+part)
        return ob.parent if ob else None
    def delta(f):return f(n)-f(k)
    students=['Redhead','Lead','Orange','Brunette','LeftStudent','Sport','BlondDark','BlondWhite','Nerd','CatBlack','AuburnPlaid','SkyBlue']
    dome=S.objects.get('Console red dome button')
    if dome: home=dome.location.copy()
    if tag=='press':
        lamps=[]
        for name in ['ON AIR red lens','ON AIR lettering','Console red dome button']:
            ob=S.objects.get(name)
            if not ob:continue
            old=ob.active_material
            m=b.data.materials.new('Broadcast on '+name)
            m.use_nodes=True
            nt=m.node_tree
            emission=nt.nodes.new('ShaderNodeEmission')
            emission.inputs[0].default_value=(1,.96,.85,1) if 'lettering' in name else (1,.006,.001,1)
            nt.links.new(emission.outputs[0],nt.nodes['Material Output'].inputs[0])
            lamps.append((ob,old,m))
    r=S.render
    r.image_settings.color_depth='8'
    r.image_settings.compression=8
    r.use_persistent_data=True
    for n in range(start,end):
        S.frame_set(n+1)
        t=(n-start)/(end-start)
        a=(k-start)/(end-start)
        u=smooth(t)-smooth(a)
        C.rotation_mode='QUATERNION'
        C.rotation_quaternion=rot
        C.data.lens=lens*(1+u*(.135 if tag in ('caught','listen','live') else .058))
        C.location=loc+rot@V((u*(.055 if tag=='live' else .20),.07*u,0))
        beat=delta(lambda f:math.sin((f-start)*.47))
        if tag=='caught':
            pose(joint('Davis'),3*beat,-3*u,delta(lambda f: -13*(1-smooth((f-start)/10))+5*math.sin(f*.27)))
            pose(joint('Davis','Left Arm'),delta(lambda f:58*(1-smooth((f-start)/9))+6*math.sin(f*.35)))
        elif tag=='westview':
            C.location=loc+rot@V((.75*u,.35*u,0))
            for i,ob in enumerate(o for o in S.objects if 'wing' in o.name.lower()):
                pose(ob,0,10*math.sin(i)*beat,0)
        elif tag in ('question','smile'):
            pose(joint('Davis'),3.8*beat,2*beat,12*u)
            pose(joint('Davis','Left Arm'),delta(lambda f: (53 if tag=='question' else 14)*(1-smooth((f-start)/11))+8*math.sin(f*.28)))
            pose(joint('Davis','Right Arm'),-6*u)
        elif tag=='press':
            lift=1-smooth((n-153)/9)
            release=smooth((n-164)/12)
            pose(joint('Davis','Left Arm'),-29*lift+79*release)
            pose(joint('Davis'),-4*lift-14*release,0,22*release)
            if dome:dome.location=home+V((0,.041*lift,.009*lift))
            for ob,old,on in lamps:ob.active_material=on if n<162 else old
        elif tag=='live':
            pose(joint('Davis'),0,0,6*u)
            pose(joint('Davis','Left Arm'),-12*(1-smooth(t*2)))
        elif tag=='speaker':
            cap=S.objects.get('Black speaker dust cap')
            if cap:
                if n==start:rest=cap.location.copy()
                cap.location=rest+V((0,.015*math.sin((n-k)*2.31),0))
        elif tag=='call':
            pose(joint('Davis'),2.2*beat,1.6*beat,7*u)
            pose(joint('Davis','Left Arm'),-6*u)
        elif tag in ('chorus','listen'):
            for i,role in enumerate(students):
                if tag=='chorus':
                    for side in ['Left Arm','Right Arm']:
                        arm=joint(role,side)
                        if arm:
                            if arm.name not in orig:orig[arm.name]=arm.matrix_basis.to_quaternion()
                            arm.rotation_mode='QUATERNION'
                            arm.rotation_quaternion=Q((1,0,0),-.28).slerp(orig[arm.name],smooth((n-start-i%4)/(9-i%4)))@Q((1,0,0),.042*math.sin((n-k)*.47)*(1+i%2))
                    pose(joint(role),3.6*beat,0,(-1)**i*6*u)
                else:
                    pose(joint(role),delta(lambda f:(12 if not i else 6)*(1-smooth((f-start-i%4)/9))),-3*u,delta(lambda f: (9 if not i else (-1)**i*12)*smooth((f-start)/12)))
        b.context.view_layer.update()
        r.filepath=str(out/f'{n:04d}.png')
        b.ops.render.render(write_still=True)
        assert Path(r.filepath).is_file()
