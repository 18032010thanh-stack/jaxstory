import os
import bpy as B,math
from pathlib import Path
from mathutils import Vector as V
P=Path(os.environ['DAD_ART_ROOT']);s=B.context.scene;T=B.data.objects['DS.banana truck full assembly'];o=B.data.objects['R14 approved weak pants waist display'];s.frame_set(322)
# Scope cargo material: Q4 revealed source porcelain is also used by gate caps and indoor fridge. Restore common porcelain EXACT
# base from original source art, create one independent cargo material copy (never recolor raw approved map or indoor assets).
def srgb(c):return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
orig=B.data.materials.get('DS.porcelain');orig.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=tuple(srgb(x/255) for x in (242,245,244))+(1,)
for b in T.children_recursive:
 if b.type=='MESH' and 'delivery box' in b.name.lower():
  m=orig.copy();m.name='R14 source cargo neutral pale panel isolated';m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.45,.50,.47,1);b.data.materials[0]=m;b.scale.z*=.90;b.location.z-=.21
 if 'roof crescent' in b.name.lower() or 'upright roof banana' in b.name.lower():b.location.z-=.28;b.scale.z*=1.12
 if b.name.startswith('R14.radiator stripe'):
  b.location.z=1.50+(b.location.z-1.50)*1.65;b.scale.x*=.88;b.scale.z*=1.4
 elif b.name=='R14.radiator':b.scale.x*=.87;b.scale.z*=1.57
# Replace only the new weak display waist mesh, a smooth contiguous trouser pelvis with two upper-thigh sleeves, raw R6 mesh
# and original rig fingerprints untouched. Same parent/bone and same strong/weak visibility keys. Voxel union removes belt seam.
old=o.data;z0=min(v.co.z for v in old.vertices)+.22;rx=max(abs(v.co.x) for v in old.vertices);ry=max(abs(v.co.y) for v in old.vertices);mat=old.materials[0];vs=[];fs=[];N=40
def body(cx,cy,rings):
 i0=len(vs)
 for z,x,y in rings:
  for k in range(N):
   t=k*2*math.pi/N;cc=math.cos(t);ss=math.sin(t);vs.append((cx+x*math.copysign(abs(cc)**.78,cc),cy+y*math.copysign(abs(ss)**.78,ss),z))
 for i in range(len(rings)-1):
  for j in range(N):fs.append((i0+i*N+j,i0+i*N+(j+1)%N,i0+(i+1)*N+(j+1)%N,i0+(i+1)*N+j))
 fs.append(tuple(i0+j for j in range(N-1,-1,-1)));fs.append(tuple(i0+(len(rings)-1)*N+j for j in range(N)))
body(0,0,[(z0-.31,rx*.94,ry*.93),(z0+.03,rx,ry),(z0+.36,rx*.9,ry*.86),(z0+.63,rx*.71,ry*.69)])
for sg in [-1,1]:body(sg*rx*.57,0,[(z0-.78,rx*.43,ry*.68),(z0-.43,rx*.48,ry*.80),(z0+.01,rx*.49,ry*.87),(z0+.29,rx*.37,ry*.65)])
me=B.data.meshes.new('R14 source contiguous weak trousers upper display');me.from_pydata(vs,[],fs);me.update();me.materials.append(mat);o.data=me
for z in B.context.selected_objects:z.select_set(False)
o.select_set(True);B.context.view_layer.objects.active=o;mod=o.modifiers.new('R14 original waist–thigh surface union','REMESH');mod.mode='VOXEL';mod.voxel_size=.075;mod.use_smooth_shade=True;B.ops.object.modifier_apply(modifier=mod.name)
mod=o.modifiers.new('R14 cloth seam smoothing','SMOOTH');mod.factor=.55;mod.iterations=3;B.ops.object.modifier_apply(modifier=mod.name)
s.frame_set(322);B.context.preferences.filepaths.save_version=0;B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R14Q5.blend'),compress=True,relative_remap=False)
