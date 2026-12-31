"""EP01 source-specific Blender authoring tools. No render operations."""
from pathlib import Path
from math import radians as rad, pi, sin, cos, tau
import bpy as b
from mathutils import Vector as V, Quaternion as Q, Matrix as M
from bpy_extras.object_utils import world_to_camera_view
S=b.context.scene
V0=V((0,0,0))
MATS={}
ROUND='Edge rounds'
def color(rgb):
    if not isinstance(rgb,str):return rgb
    xs=[int(rgb[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(((v+.055)/1.055)**2.4 if v>.04045 else v/12.92 for v in xs)
def mat(n,m=.0,rough=.58):
    k=(n,m,rough)
    if k in MATS:return MATS[k]
    v=b.data.materials.new("Strength "+str(n));v.use_nodes=True
    c=color(n);v.diffuse_color=(*c,1)
    p=v.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=m;p.inputs['Roughness'].default_value=rough
    MATS[k]=v
    return v
def mesh(n,verts,faces,ma=None,parent=None,loc=(0,0,0)):
    d=b.data.meshes.new(n);d.from_pydata(verts,[],faces);d.update()
    o=b.data.objects.new(n,d);S.collection.objects.link(o);o.parent=parent;o.location=loc
    if ma:d.materials.append(ma if not isinstance(ma,str) else mat(ma))
    return o
def E(n,loc=(0,0,0),parent=None):
    o=b.data.objects.new(n,None);S.collection.objects.link(o);o.parent=parent;o.location=loc;return o
def B(n,loc,d,ma,parent=None,bevel=.07):
    x,y,z=(a/2 for a in d)
    o=mesh(n,[(-x,-y,-z),(-x,-y,z),(-x,y,-z),(-x,y,z),(x,-y,-z),(x,-y,z),(x,y,-z),(x,y,z)],[(0,2,6,4),(1,5,7,3),(0,4,5,1),(2,3,7,6),(0,1,3,2),(4,6,7,5)],ma,parent,loc)
    if bevel:
        f=o.modifiers.new(ROUND,'BEVEL');f.width=min(bevel,min(d)*.45);f.segments=2
        f.harden_normals=True
    return o
def ell(n,loc,scale,ma,parent=None,segments=12,rings=6):
    v=[(0,0,scale[2])]
    for j in range(1,rings):
        oz=cos(pi*j/rings);r=sin(pi*j/rings)
        for i in range(segments):
            a=i*tau/segments;v.append((scale[0]*r*cos(a),scale[1]*r*sin(a),scale[2]*oz))
    v.append((0,0,-scale[2]));f=[]
    for i in range(segments):
        j=(i+1)%segments;f.append((0,1+i,1+j))
        for h in range(rings-2):
            x=1+h*segments;f.append((x+i,x+segments+i,x+segments+j,x+j))
        f.append((len(v)-1,1+(rings-2)*segments+j,1+(rings-2)*segments+i))
    o=mesh(n,v,f,ma,parent,loc)
    for p in o.data.polygons:p.use_smooth=True
    return o
def rod(n,p,q,r,ma,parent=None,nseg=12):
    p,q=V(p),V(q);d=(q-p).length
    v=[(r*cos(tau*i/nseg),r*sin(tau*i/nseg),z) for z in (-d/2,d/2) for i in range(nseg)]
    f=[tuple(reversed(range(nseg))),tuple(range(nseg,nseg*2))]
    for i in range(nseg):
        j=(i+1)%nseg;f.append((i,j,nseg+j,nseg+i))
    o=mesh(n,v,f,ma,parent,(p+q)*.5)
    o.rotation_mode='QUATERNION';o.rotation_quaternion=(q-p).to_track_quat('Z','Y')
    for p in list(o.data.polygons)[2:]:p.use_smooth=True
    return o
def ring(n,loc,rad,minor,ma,parent=None):
    N=32;H=6
    v=[((rad+minor*cos(tau*j/H))*cos(tau*i/N),minor*sin(tau*j/H),(rad+minor*cos(tau*j/H))*sin(tau*i/N)) for i in range(N) for j in range(H)]
    f=[(i*H+j,((i+1)%N)*H+j,((i+1)%N)*H+(j+1)%H,i*H+(j+1)%H) for i in range(N) for j in range(H)]
    return mesh(n,v,f,ma,parent,loc)
def text(n,words,loc,size,ma,parent=None,rot=(pi/2,0,0)):
    d=b.data.curves.new(n,'FONT');d.body=words;d.align_x='CENTER';d.align_y='CENTER';d.size=size
    d.extrude=.008;d.bevel_depth=.003
    o=b.data.objects.new(n,d);S.collection.objects.link(o);o.parent=parent;o.location=loc;o.rotation_euler=rot
    d.materials.append(mat(ma))
    return o
def aim(o,target):
    o.rotation_mode='QUATERNION';o.rotation_quaternion=(V(target)-o.location).to_track_quat('-Z','Y')
def light(n,loc,group,target,energy,size,c):
    l=b.data.lights.new(n,'AREA');l.energy=energy;l.shape='DISK';l.size=size;l.color=c
    o=b.data.objects.new(n,l);S.collection.objects.link(o);o.parent=group;o.location=loc;aim(o,target);return o
def camera(n,g,a,target,lens):
    C=b.data.cameras.new(n);C.lens=lens;C.sensor_fit='VERTICAL';C.sensor_height=32;C.clip_start=.10;C.clip_end=80
    o=b.data.objects.new(n,C);S.collection.objects.link(o);o.parent=g;o.location=a;aim(o,target)
    return o
def k(o,f,*paths):
    for p in paths:o.keyframe_insert(data_path=p,frame=f,group=o.name)
def setq(o,f,a):
    o.rotation_mode='QUATERNION';o.rotation_quaternion=a;k(o,f,'rotation_quaternion')
def pos(o,f,xyz):
    o.location=xyz;k(o,f,'location')
def deg(ax,v):return Q(ax,rad(v))
def fade_at(o,f,hidden):
    for q in (o,*o.children_recursive):
        q.hide_render=hidden;k(q,f,'hide_render')
def setlines(xs):
    for o in xs:
        if o.animation_data and o.animation_data.action:
            for fc in o.animation_data.action.fcurves:
                if 'hide_' in fc.data_path:
                    for p in fc.keyframe_points:p.interpolation='CONSTANT'
                else:
                    for p in fc.keyframe_points:
                        p.interpolation='BEZIER';p.handle_left_type='AUTO_CLAMPED';p.handle_right_type='AUTO_CLAMPED'
def components(o):
    return [q for q in o.children_recursive if q.type=='MESH' and not q.hide_render]
def mesh_min(g,pts=None):
    return min((g.matrix_world@v).z for v in (pts if pts is not None else [V(p) for p in g.bound_box]))
def import_model(file,n,parent,span,material_override=None):
    old=set(b.data.objects)
    b.ops.import_scene.gltf(filepath=str(file))
    new=[o for o in b.data.objects if o not in old]
    assert new
    b.context.view_layer.update()
    parts=[x for x in new if x.type=='MESH']
    assert parts
    xyz=[o.matrix_world@V(p) for o in parts for p in o.bound_box]
    mi=V(tuple(min(v[j] for v in xyz) for j in range(3)))
    ma=V(tuple(max(v[j] for v in xyz) for j in range(3)))
    mid=(mi+ma)*.5
    outer=E(n,parent=parent);inner=E(n+' origin normalization',parent=outer)
    # Native rest direction normalized so the long shape runs on +X.
    axis=max(range(3),key=lambda j:ma[j]-mi[j])
    q=V([float(j==axis) for j in range(3)]).rotation_difference(V((1,0,0)))
    inner.rotation_mode='QUATERNION';inner.rotation_quaternion=q
    sc=span/(ma[axis]-mi[axis]);inner.location=-(q@mid)*sc;inner.scale=(sc,)*3
    for o in new:
        if o.parent in new:continue
        w=o.matrix_world.copy();o.parent=inner;o.matrix_parent_inverse=M.Identity(4);o.matrix_basis=w
    if material_override:
        for o in parts:o.data.materials.clear();o.data.materials.append(mat(material_override))
    return outer
