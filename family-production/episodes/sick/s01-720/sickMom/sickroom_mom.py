"""Add fresh story PJs, removable ice pack and nose to authentic original family Mom. No generated face or altered rest geometry."""
import bpy as b,math,pathlib,json,hashlib,sys
from mathutils import Vector
P=pathlib.Path(sys.argv[sys.argv.index('--')+1]).resolve();S=b.context.scene;S.name='Canonical Mom - original rainbow sick pajamas'
def mat(n,hex):
 m=b.data.materials.new(n);m.use_nodes=True;rgb=tuple((int(hex[x:x+2],16)/255)**2.2 for x in [0,2,4])+(1.,);m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=rgb;m.diffuse_color=rgb;return m
for part,tag in [('Torso','torso'),('Left Arm','arm'),('Right Arm','arm'),('Left Leg','leg'),('Right Leg','leg')]:
 o=S.objects['Mom | '+part];im=b.data.images.load(str(P/('mom-rainbow-'+tag+'.png')),check_existing=True);im.pack();im.filepath='//'+('mom-rainbow-'+tag+'.png')
 m=o.active_material.copy();m.name='PJs / '+tag;node=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE');node.image=im;o.material_slots[o.active_material_index].material=m
# Ice pack is a separate acting prop, secured on original head pivot; do not recompute the genuine face UV or hair.
def mesh(n,verts,faces,m,par,offset):
 md=b.data.meshes.new(n+' mesh');md.from_pydata(verts,[],faces);md.update();o=b.data.objects.new(n,md);S.collection.objects.link(o);o.parent=par;o.location=offset;md.materials.append(m);return o
par=S.objects['Mom Head'];origin=b.data.objects.new('SICK ice collar',None);S.collection.objects.link(origin);origin.parent=par;origin.location=(0,.08,.97)
blue=mat('ice pack ridged canvas','6494bd');light=mat('ice pack pale stopper','bfdbec');rings=[(.56,.00),(.64,.08),(.62,.17),(.51,.29),(.34,.44),(.21,.51),(.15,.52)];vs=[];fs=[];N=42
for rr,z in rings:
 for i in range(N):
  a=2*math.pi*i/N;r=rr*(1+.045*math.cos(7*a));vs.append((r*math.cos(a),r*math.sin(a),z+.014*math.sin(7*a)))
for j in range(len(rings)-1):
 for i in range(N):fs.append((j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i))
fs.append(tuple((len(rings)-1)*N+i for i in range(N)));ice=mesh('SICK real fabric ice bag',vs,fs,blue,origin,(0,0,0))
for p in ice.data.polygons:p.use_smooth=True
b.ops.mesh.primitive_cylinder_add(vertices=28,radius=.155,depth=.072);stop=b.context.object;stop.name='SICK twist stopper';stop.parent=origin;stop.location=(0,0,.545);stop.data.materials.append(light)
b.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=1);nose=b.context.object;nose.name='SICK flushed nose';nose.parent=par;nose.location=(0,-.547,.47);nose.scale=(.090,.065,.089);nose.data.materials.append(mat('warm nose','e66267'))
S.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(P/'Family-Mom-Sick-PJs.blend'),compress=True)
