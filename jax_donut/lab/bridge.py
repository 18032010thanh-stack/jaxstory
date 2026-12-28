"""Copy JAX's original draw mesh, texture, and hierarchy into a private Blender scene."""
import os, sys, time
from pathlib import Path
import engine as e
import numpy as np
from PIL import Image
tmp=Path(os.environ['RUNNER_TEMP'])
geometry={}
def capture(key,pos,nor,uv,ind):
 geometry[key]=(np.asarray(pos).reshape(-1,3),np.asarray(uv).reshape(-1,2),np.asarray(ind).reshape(-1,3))
 previous(key,pos,nor,uv,ind)
previous=e.geo
e.geo=capture
e.cube()
e.lathe('head',[(0,-.65,0,-1),(.48,-.65,0,-1),(.58,-.62,.62,-.78),(.65,-.55,.94,-.38),(.665,-.47,1,0),(.665,.47,1,0),(.65,.55,.94,.38),(.58,.62,.62,.78),(.48,.65,0,1),(0,.65,0,1)],64,True)
from math import sin,cos,pi
e.lathe('ball',[(cos(a)*.5,sin(a)*.5,cos(a),sin(a)) for a in np.linspace(-pi/2,pi/2,15)],24)
import town,stage
town.signs()
from math import radians,degrees
import bpy as b
from mathutils import Matrix,Vector
import bmesh
b.ops.wm.open_mainfile(filepath=str(tmp/'rig.blend'),load_ui=False,use_scripts=False)
sc=b.context.scene
source=b.data.objects['Blocky Rig']
assert len(source.data.bones)==57
for obj in list(sc.objects):
 if obj!=source:b.data.objects.remove(obj,do_unlink=True)
source.animation_data_clear()
source.data.animation_data_clear()
source.hide_render=True
# The test uses FK only. Disable legacy drivers and rig helpers on the evaluation copy.
for p in source.pose.bones:
 for c in p.constraints:c.mute=True
source.hide_set(False)
sc.render.engine='CYCLES'
sc.cycles.device='CPU'
sc.cycles.samples=4
sc.cycles.max_bounces=0
sc.cycles.use_denoising=False
sc.cycles.denoiser='OPENIMAGEDENOISE'
sc.render.use_persistent_data=True
sc.render.resolution_percentage=100
sc.render.fps=30
sc.view_settings.view_transform='Standard'
sc.view_settings.look='None'
sc.view_settings.exposure=0
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.render.image_settings.compression=10
sc.render.film_transparent=False
sc.world=b.data.worlds.new('Sky')
sc.world.color=(.49,.72,.98)
def link(o):
 sc.collection.objects.link(o);return o
sun=b.data.lights.new('Sun','SUN');sun.energy=2.26;sun.angle=.064;sun.color=(1,.937,.84)
light=link(b.data.objects.new('Daylight',sun))
light.rotation_euler=Vector((-.52,.9,.53)).to_track_quat('Z','Y').to_euler()
cam=link(b.data.objects.new('View',b.data.cameras.new('Lens')))
sc.camera=cam
cam.data.sensor_fit='HORIZONTAL'
cam.data.sensor_width=36
cam.data.clip_end=150
def rgb(c):
 return tuple((int(c[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
from functools import lru_cache
@lru_cache(None)
def material(c,tex,kind):
 mat=b.data.materials.new(str(tex)+c)
 mat.use_nodes=True;tree=mat.node_tree;tree.nodes.clear()
 new=tree.nodes.new;wire=tree.links.new
 out=new('ShaderNodeOutputMaterial')
 diffuse=new('ShaderNodeBsdfDiffuse');ambient=new('ShaderNodeEmission')
 add=new('ShaderNodeAddShader')
 wire(diffuse.outputs[0],add.inputs[0]);wire(ambient.outputs[0],add.inputs[1]);wire(add.outputs[0],out.inputs[0])
 ambient.inputs['Strength'].default_value=.41
 tint=new('ShaderNodeRGB');tint.outputs[0].default_value=rgb(c)
 channel=tint.outputs[0]
 if tex:
  image=new('ShaderNodeTexImage');image.extension='EXTEND'
  if kind==3:path=tmp/tex
  else:
   pic=e.texs[tex];path=tmp/(tex+'.png')
   Image.frombytes('RGBA',pic.size,pic.read()).save(path)
  image.image=b.data.images.load(str(path),check_existing=True)
  mix=new('ShaderNodeMixRGB')
  wire(image.outputs['Alpha'],mix.inputs[0]);wire(channel,mix.inputs[1]);wire(image.outputs[0],mix.inputs[2])
  channel=mix.outputs[0]
 wire(channel,diffuse.inputs[0]);wire(channel,ambient.inputs[0])
 return mat
@lru_cache(None)
def mesh(k):
 v,uv,idx=geometry[k]
 me=b.data.meshes.new(k)
 me.from_pydata(v.tolist(),[],idx.tolist());me.update()
 u=me.uv_layers.new()
 coords=uv[idx.ravel()].copy();coords[:,1]=1-coords[:,1]
 u.data.foreach_set('uv',coords.astype('f').ravel())
 if k in ['ball','head','jax','dad']:
  for p in me.polygons:p.use_smooth=True
 me.materials.append(None)
 return me
def move(obj,m):
 obj.matrix_world=Matrix(m)
def snapshot():
 keys={id(v):k for k,v in e.meshes.items()}
 for va,raw,c,tex,kind,_ in e.queue:
  c=''.join(f'{round(x*255):02x}' for x in c)
  key=keys[id(va)]
  obj=link(b.data.objects.new(key,mesh(key)))
  obj.material_slots[0].link='OBJECT'
  obj.material_slots[0].material=material(c,'0.png' if kind==3 else tex,kind)
  matrix=np.frombuffer(raw,dtype='f').reshape(4,4).T.copy()
  move(obj,matrix)
  yield key,obj,matrix
 e.queue.clear()
town.town()
world=list(snapshot())
# Blender's Blocky file uses Z up, Y forward. Preserve our X and swap Y/Z.
swap=Matrix(((1,0,0,0),(0,0,1,0),(0,1,0,0),(0,0,0,1)))
def T(x,y,z):return Matrix.Translation((x,y,z))
def R(deg,axis='X'):return Matrix.Rotation(radians(deg),4,axis)
def bone(rig,name,rot):
 p=rig.pose.bones[name];basis=p.bone.matrix_local.to_3x3()
 p.rotation_mode='QUATERNION'
 p.rotation_quaternion=(basis.inverted()@(swap@rot@swap).to_3x3()@basis).to_quaternion()
def blocky(d):
 rig=source.copy() if d else source
 if d:link(rig)
 stage.actor('d' if d else 'j',e.I,sit=False)
 objects=[];head=None
 for name,obj,m in snapshot():
  x,y,z=m[:3,3]
  if name=='head':head=obj
  group='Head' if y>1.15 else 'Torso'
  if abs(x)>1.12:group='arm'
  elif y<-1.04:group='leg'
  if group in ['arm','leg']:
   # Bind the original hoodie, pants and Dad's outfit to the uploaded skeleton.
   me=obj.data.copy();obj.data=me
   me.transform(Matrix(m));obj.matrix_world=Matrix.Identity(4)
   bm=bmesh.new();bm.from_mesh(me)
   bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=6,use_grid_fill=True)
   bm.to_mesh(me);bm.free()
   side='.L' if x<0 else '.R'
   names=['Upper'+group,'Lower'+group,'Hand' if group=='arm' else 'Foot']
   groups=[obj.vertex_groups.new(name=s+side) for s in names]
   for v in me.vertices:
    h=v.co.y+(0 if group=='arm' else 2)
    a=max(0,min(1,.5+h/.66));c=max(0,min(1,(-h-.66)/.29))
    for g,w in zip(groups,[a,1-a-c,c]):
     if w>0:g.add([v.index],w,'REPLACE')
   mod=obj.modifiers.new('Blocky FK','ARMATURE');mod.object=rig;mod.use_deform_preserve_volume=True
  objects.append((obj,group,Matrix(m)))
 return rig,objects,head
players=[blocky(False),blocky(True)]
roots={r:link(b.data.objects.new('Root',None)) for r,_,_ in players}
def key(rig,a,f):
 root=roots[rig]
 x,y,z,yaw,t,turn,nod,roll,l,r,bl,br,ll,lr,kl,kr=a
 # Torso pivot is at the hips. Root locations and all FK turns get native F-curves.
 root.location=(x,y-cos(radians(t)),z-sin(radians(t))*cos(radians(yaw)))
 root.rotation_mode='XYZ';root.rotation_euler=(0,radians(yaw),0)
 for prop in ('location','rotation_euler'):root.keyframe_insert(prop,frame=f)
 for suffix,arm,bend,leg,knee in [('.L',l,bl,ll,kl),('.R',r,br,lr,kr)]:
  for part,angle in [('Upperarm',-arm-t),('Lowerarm',-bend),('Upperleg',-leg),('Lowerleg',knee)]:
   p=part+suffix
   bone(rig,p,R(angle));rig.pose.bones[p].keyframe_insert('rotation_quaternion',frame=f)
 for name,mat in [('Uppertorso',R(t)),('Head',R(turn,'Y')@R(nod)@R(roll,'Z'))]:
  bone(rig,name,mat);rig.pose.bones[name].keyframe_insert('rotation_quaternion',frame=f)
def play(f,d,idx,hide=False):
 rig,objects,head=players[d]
 # Origin of FK chains is fitted to the native JAX shoulder and hip positions.
 root=roots[rig]
 base=T(*root.location)@R(degrees(root.rotation_euler.y),'Y')
 t=rig.pose.bones['Uppertorso']
 def delta(p):return swap@p.matrix@p.bone.matrix_local.inverted()@swap
 chest=base@delta(t).to_3x3().to_4x4()@T(0,1,0)
 offset=chest.translation-base.translation-Vector((0,1,0))
 # Root-relative displacement of chest centre, including turn around the hip.
 p=t.bone.matrix_local.to_3x3()
 t.location=p.inverted()@swap.to_3x3()@base.to_3x3().inverted()@offset
 headrot=base@delta(rig.pose.bones['Head']).to_3x3().to_4x4()
 for obj,group,m in objects:
  obj.hide_render=hide
  if group=='Head':obj.matrix_world=T(*(chest@Vector((0,1.5 if not d else 1.60,0))))@headrot.to_3x3().to_4x4()@T(0,-1.5 if not d else -1.60,0)@m
  elif group=='Torso':obj.matrix_world=chest@m
  else:obj.matrix_world=base@T(0,1,0)
 rig.matrix_world=base@T(0,-1.993,0)@swap
 head.material_slots[0].material=material('ffd1ac',str(idx)+'.png',3)
def frame(f,faces,view,w,portrait=False):
 sc.frame_set(f)
 for d in range(2):play(f,d,faces[d],portrait and d==1)
 x,y,z,width,yaw,elev,roll,lens=view
 cam.matrix_world=T(x,y,z)@R(yaw,'Y')@R(-elev)@T(0,0,width/lens)@R(-roll,'Z')
 cam.data.lens=36/lens
 sc.render.resolution_x=w;sc.render.resolution_y=w if portrait else w*16//9
 sc.render.filepath=str(tmp/'image.png')
 b.ops.render.render(write_still=True)
 return Image.open(tmp/'image.png').convert('RGB')
