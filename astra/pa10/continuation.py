import bpy as b, math, os
from mathutils import Vector as V,Quaternion as Q
from pathlib import Path
def smooth(x):
    x=min(1.,max(0.,x));return x*x*(3-2*x)
def mat(col):
    m=b.data.materials.new(col);m.use_nodes=True
    nt=m.node_tree
    e=nt.nodes.new('ShaderNodeEmission')
    e.inputs[0].default_value=tuple((int(col[j:j+2],16)/255)**2.2 for j in (0,2,4))+(1,)
    nt.links.new(e.outputs[0],nt.nodes['Material Output'].inputs[0])
    return m
def group(name,pos,parent=None):
    obj=b.data.objects.new(name,None);b.context.scene.collection.objects.link(obj)
    obj.parent=parent;obj.location=pos
    return obj
def box(parent,pos,size,col,name='binding',rounding=.005):
    b.ops.mesh.primitive_cube_add(size=1)
    o=b.context.object;o.name=name;o.parent=parent;o.location=pos
    for vert in o.data.vertices:vert.co=V(tuple(v*w for v,w in zip(vert.co,size)))
    o.data.materials.append(mat(col))
    if rounding:
        mod=o.modifiers.new('Edge','BEVEL');mod.width=rounding;mod.segments=3
    return o
def panel(parent,pos,w,h,image):
    b.ops.mesh.primitive_plane_add(size=1)
    p=b.context.object;p.parent=parent;p.location=pos;p.scale=(w,h,1)
    m=mat('ffffff');nt=m.node_tree
    tx=nt.nodes.new('ShaderNodeTexImage')
    tx.image=b.data.images.load(str(Path(os.environ['RUNNER_TEMP'])/'astra'/(image+'.png')))
    e=next(x for x in nt.nodes if x.type=='EMISSION')
    nt.links.new(tx.outputs[0],e.inputs[0]);p.data.materials.append(m)
    return p
def pencil(parent):
    p=group('Westview pencil',(0,0,0),parent)
    for z,r,length,c in [(.041,.013,.082,'242434'),(.104,.035,.06,'e6b285'),(.44,.035,.62,'f2a426'),(.78,.037,.067,'95a9b0'),(.841,.036,.055,'df695c')]:
        b.ops.mesh.primitive_cylinder_add(vertices=8,radius=r,depth=length)
        o=b.context.object;o.parent=p;o.location=(0,0,z);o.data.materials.append(mat(c))
    p.rotation_euler=(.52,.68,0)
    return p
def new_pa(S,ctr):
    q=ctr(b.data.objects['Black speaker dust cap'])
    for ob in list(S.objects):
        if ob.name.startswith(('Actual black speaker surround','Gray paper speaker cone','Black speaker dust cap','PA speaker ivory','Speaker visible screw')):ob.hide_render=True
    g=group('PA 2',q)
    delta=S.camera.location-q
    g.rotation_euler.z=math.atan2(-delta.x,delta.y)
    box(g,(0,-.08,0),(1.63,.30,1.48),'344252',rounding=.080)
    box(g,(0,.06,0),(1.51,.08,1.37),'e7e4d6',rounding=.04)
    for radius,y,c in [(.585,.11,'132638'),(.527,.125,'8296a0'),(.49,.14,'273e54'),(.36,.15,'1c2a37'),(.205,.16,'415569'),(.16,.175,'142336')]:
        b.ops.mesh.primitive_cylinder_add(vertices=64,radius=radius,depth=.025)
        o=b.context.object;o.parent=g;o.location=(0,y,.045);o.rotation_euler.x=math.pi/2;o.data.materials.append(mat(c))
    box(g,(0,.114,-.585),(.55,.02,.044),'13dd9e')
    return o
def run(S,C,start,end,tag,aim,ctr,offset,stop,principal_id):
    objects=b.data.objects
    def obj(role,k='Head'):return objects[role+' | '+k]
    def center(role,k='Head'):return ctr(obj(role,k))
    bases={}
    def pose(role,k='Head',pitch=0,yaw=0,tilt=0,absolute=False):
        p=obj(role,k).parent
        if p.name not in bases:bases[p.name]=p.matrix_basis.to_quaternion()
        p.rotation_mode='QUATERNION'
        p.rotation_quaternion=(Q((0,0,1),math.radians(yaw))@Q((0,1,0),math.radians(tilt))@Q((1,0,0),math.radians(pitch)))@(Q((1,0,0),0) if absolute else bases[p.name])
    students='Redhead Lead Orange Brunette LeftStudent Sport BlondDark BlondWhite Nerd CatBlack AuburnPlaid SkyBlue'.split()
    room=tag in ('looks','cover','sheepish','turn','question10','robot','doubletake','nine','buddy','remember','chant')
    last=start>=1227 and tag!='end'
    if room:
        hero=center('Redhead')
        buddy=min(('Sport','Nerd','BlondDark','BlondWhite'),key=lambda s:(center(s)-hero).length)
        friend=center(buddy)
    if tag in ('turn','question10','robot','nine'):
        sheet=objects.get('Opening F worksheet')
        if sheet is not None:
            for ob in sheet.children_recursive:ob.hide_render=True
            pos=sheet.matrix_world.translation.copy()
            pos.z+=.014
        else:pos=V((.5,-1,2.27))
        if tag=='nine':
            desks=[o for o in S.objects if 'desktop' in o.name.lower() and o.type=='MESH']
            if desks:
                desk=min(desks,key=lambda o:(ctr(o)-V((friend.x,friend.y-1.25,2.2))).length)
                for ob in (desk.parent or desk).children_recursive:
                    if any(n in ob.name.lower() for n in ('pencil','notebook','worksheet')):ob.hide_render=True
                pos=ctr(desk);pos.z+=desk.dimensions.z*.5+.02
        g=group('Question ten',pos)
        g.rotation_euler.z=-.04
        box(g,(0,0,0),(.935,1.05,.024),'ddcfb3')
        panel(g,(0,0,.013),.93,1.045,'test')
        hinge=group('Page hinge',(-.465,0,.017),g)
        cover=panel(hinge,(.465,0,0),.93,1.045,'cover')
        cover.hide_render=tag!='turn'
        if tag=='nine':
            pen=pencil(g);marks=[]
            for j in range(9):
                xx=(j%3-1)*.206;yy=.118-(j//3)*.202
                for l in range(9):
                    m=box(g,(xx,yy+(l-4)*.019,.016),(.18,.025,.001),'313544',rounding=0)
                    m.rotation_euler.z=.06*math.sin(l*7+j)
                    marks.append(m)
    if last:
        principal=next(o for o in S.objects if o.get('cast_id')==principal_id)
        principal.rotation_mode='XYZ';principal.rotation_euler=(0,0,-.28)
        principal.location=(-4.35,1,3)
        b.context.view_layer.update()
        foot=min((obj('Principal','Left Leg').matrix_world@V(v)).z for v in obj('Principal','Left Leg').bound_box)
        floor=min((obj('Davis','Left Leg').matrix_world@V(v)).z for v in obj('Davis','Left Leg').bound_box)
        principal.location.z+=floor-foot
        b.context.view_layer.update()
        origin=principal.location.copy()
        pose('Principal','Left Arm',-84,absolute=True)
        b.context.view_layer.update()
        arm=obj('Principal','Left Arm')
        reg=group('Family register',(0,0,0))
        box(reg,(0,0,0),(1.44,1.67,.11),'732439',rounding=.04)
        box(reg,(0,0,.067),(1.32,1.56,.062),'dfd0a3')
        panel(reg,(.025,0,.101),1.22,1.48,'register')
        box(reg,(-.65,0,.10),(.095,1.64,.05),'421c2a')
        for yy in (-.55,-.28,0,.28,.55):box(reg,(-.63,yy,.139),(.14,.04,.04),'ffcd66')
        for x,c in [(.527,'152535'),(.561,'daac50')]:
            box(reg,(x,-.138,.132),(.036,.85,.039),c)
        reg.rotation_euler=(1.24,0,-.14)
    if tag=='end':cone=new_pa(S,ctr)
    b.context.view_layer.update()
    cam=C.location.copy();cr=C.matrix_world.to_quaternion();lens=C.data.lens
    dest=Path(os.environ['RUNNER_TEMP'])/'frames';dest.mkdir(exist_ok=True)
    S.render.use_persistent_data=True
    for n in range(max(offset,start),min(stop,end)):
        S.frame_set(n+1)
        f=(n-start)/max(1,end-start-1);u=smooth(f);t=n/30
        beat=math.sin(13*t)+.42*math.sin(21*t)
        C.location=cam;C.rotation_mode='QUATERNION';C.rotation_quaternion=cr;C.data.lens=lens
        if room:
            for i,r in enumerate(students):
                if i==0:continue
                delta=hero-center(r,'Torso')
                yaw=max(-62,min(62,math.degrees(math.atan2(delta.x,max(.42,-delta.y)))))
                pose(r,pitch=3+1.6*math.sin(i+t*4),yaw=yaw*smooth((n-300-i%5*2)/14),absolute=True)
            if tag=='looks':
                pose('Redhead',pitch=-9+8*u,yaw=22*u,absolute=True)
                aim((1.2+3*u,-7.25-3*u,6.04+1.1*u),hero,35-9*u,.545-.12*u,.40)
            elif tag in ('cover','sheepish','doubletake','remember'):
                sweep=36*math.sin(f*math.tau)
                pose('Redhead',pitch=20*(1-u) if tag=='doubletake' else 4+beat*2,yaw=sweep if tag!='remember' else -10*u,tilt=beat*2,absolute=True)
                pose('Redhead','Left Arm',-23-32*smooth((n-348)/13),yaw=-9,absolute=True)
                if tag=='remember':pose('Redhead','Right Arm',-25-114*u,absolute=True)
                aim((1.55-1.5*u,-7,6.9 if tag=='cover' else 4.8),hero,(31 if tag=='cover' else 43)+4*u,.53,.36 if tag=='cover' else .45)
            elif tag in ('turn','robot','question10','nine'):
                if tag=='turn':hinge.rotation_euler.y=-2.96*smooth((n-607)/37)
                if tag=='nine':
                    count=min(81,int(65+17*u))
                    for j,m in enumerate(marks):m.hide_render=j>=count
                    pen.location=(.205+.084*math.sin(n*.8),-.285+(count%9-4)*.019,.02+.08*smooth((f-.82)/.18))
                    g.location.x=pos.x+.22*smooth((f-.72)/.28)
                shift={'turn':0,'question10':.13-.13*u,'robot':-.18*u,'nine':0}[tag]
                width={'turn':1.43-.29*u,'question10':1.12-.11*u,'robot':1.01-.11*u,'nine':1.16}[tag]
                q=g.location+V((0,shift,.02))
                aim(q+V((.03,-.16,1.84)),q,18*1.84/width,.5,.5)
            elif tag=='buddy':
                pose(buddy,pitch=3*beat,yaw=22 if friend.x<hero.x else -22,tilt=5*beat,absolute=True)
                aim(friend+V((.52,-4.2,1.08)),friend,23+4*u,.5,.42)
            elif tag=='chant':
                for i,r in enumerate(students):
                    pose(r,pitch=-8+4*beat,yaw=(i%3-1)*8,absolute=True)
                    for side in ('Left Arm','Right Arm'):
                        joint=obj(r,side).parent
                        if joint.name not in bases:bases[joint.name]=joint.matrix_basis.to_quaternion()
                        joint.rotation_mode='QUATERNION'
                        joint.rotation_quaternion=Q((1,0,0),-.43).slerp(bases[joint.name],smooth((n-start-i%4)/9))
                aim((6.15-2*u,-10.85,7.65),hero,24.6-3*u,.43,.465)
        elif tag=='echo':
            C.data.lens=lens*(1-.15*u)
            for i,o in enumerate(ob for ob in S.objects if 'wing' in ob.name.lower()):
                o.rotation_euler.x+=.08*math.sin(i+n*.65)
        elif tag=='end':
            cone.location.y=.175+.014*math.sin(n*2)
            C.data.lens=lens*(1+.25*u)
        else:
            h=center('Davis')
            if tag=='lamp':
                # Stay in front of the actor and outside the desk.
                q=ctr(objects['Wearable live light'])
                aim(q+V((.12,-2.6,.11)),q,28+4*u,.52,.46)
            elif tag=='notice':
                pose('Davis',pitch=32*u,absolute=True)
                aim(h+V((.8,-6.8,.3)),h,31+3*u,.5,.36)
            elif tag=='sweat':
                pose('Davis',pitch=4*beat,tilt=beat*2)
                C.data.lens=lens*(.91+.09*u)
            elif last:
                w=smooth((n-1227)/39)
                principal.location=origin+V((.61*(w-1),.34*(1-w),.045*abs(math.sin(w*math.tau*2))))
                pose('Principal','Left Arm',-37-47*w,absolute=True)
                pose('Principal','Right Arm',-7+12*math.sin(w*math.tau),absolute=True)
                for side,sg in [('Left Leg',1),('Right Leg',-1)]:pose('Principal',side,sg*12*math.sin(w*math.tau),absolute=True)
                pose('Principal',pitch=(3*beat if n>=1383 else -3),yaw=31,absolute=True)
                pose('Davis',pitch=3*beat,yaw=-37,absolute=True)
                pose('Davis','Left Arm',-15,absolute=True)
                joint=obj('Davis','Right Arm').parent
                if joint.name not in bases:bases[joint.name]=joint.matrix_basis.to_quaternion()
                joint.rotation_mode='QUATERNION'
                joint.rotation_quaternion=bases[joint.name].slerp(Q((1,0,0),-.39),smooth((n-1296)/23))
                b.context.view_layer.update()
                reg.location=ctr(arm)+V((.04,-1.08,.06))
                p=center('Principal')
                if tag=='signature':
                    aim(reg.location+V((.14,-3,.98)),reg.location,30+3*u,.5,.5)
                elif tag in ('arrival','father'):
                    aim((-2.25,-11.8,5.25),(p+h)*.5,23.2+u,.5,.36)
                elif tag=='ask':
                    aim(h+V((-2.95,-6,.27)),h,31+3*u,.54,.41)
                else:
                    aim(p+V((1.75,-5.68,.26)),p,(28 if tag=='mother' else 32)+4*u,.46,.42)
            else:
                pose('Davis',pitch=2.4*beat,yaw=7*math.sin(t*3),tilt=2*beat)
                pose('Davis','Left Arm',-9-(48 if tag in ('excuse','rules') else 13)*math.sin(math.pi*f),absolute=True)
                if tag=='excuse':pose('Davis',pitch=20*(1-u)+beat*2,absolute=True)
                side={'copy':1,'names':-1,'smug':.55,'excuse':.2,'rules':-.55}[tag]
                aim(h+V((side*(1.9-u),-7.8+1.4*u,.5)),h,28+(5 if tag in ('smug','names') else 0)+3*u,.5,.39)
        b.context.view_layer.update()
        S.render.filepath=str(dest/f'{n:04d}.png')
        b.ops.render.render(write_still=True)
