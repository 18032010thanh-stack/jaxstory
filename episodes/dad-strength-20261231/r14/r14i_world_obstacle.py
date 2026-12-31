import os
import bpy as B, math,json
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
P=Path(os.environ['DAD_ART_ROOT']);s=B.context.scene;D=B.data.objects['DAD | R6'];cam=s.camera
def col(h):
 c=lambda v:v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4
 return tuple(c(int(h[i:i+2],16)/255) for i in (0,2,4))+(1,)
def nmat(n,h):
 m=B.data.materials.new('R14.'+n);m.use_nodes=True;m.diffuse_color=col(h);a=m.node_tree.nodes.get('Principled BSDF');a.inputs['Base Color'].default_value=col(h);a.inputs['Roughness'].default_value=.65;return m
def box(n,p,ds,m,parent=None):
 x,y,z=[v/2 for v in ds];me=B.data.meshes.new('R14.'+n);me.from_pydata([(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],[],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);me.materials.append(m);o=B.data.objects.new(me.name,me);s.collection.objects.link(o);o.location=p
 if parent:o.parent=parent
 return o
# The source island occupies right edge, not blocking the final shot. Narrow its physical world shape once.
for n in ['DS.island','DS.island top']:
 o=B.data.objects.get(n)
 if o:o.location.x=8.35;o.scale.x*=.84
# Park bench duplicate should be low/left foreground, not cover faces. Keep exact seated bench unchanged but move decorative bush.
for o in B.data.objects:
 if o.name.startswith('R14 near bench donor'):o.location.z*=.61;o.scale.z*=.61;o.location.x-=.8;o.location.y-=.65
 if o.name.startswith('DS.leaf cushion') and o.location.x>194 and o.location.y<5:o.location.y-=10.3
# The source ground material uses fine real grass texture. Reuse the packed licensed T1 grass map, not a generated photo.
terrain=B.data.objects['DS.park turf'];m=B.data.materials.get('T0 grass | tuned CC0 leafy_grass')
if m:
 m=m.copy();m.name='R14 source-compatible tiled original grass';nt=m.node_tree;bs=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED');nt.links.new(bs.outputs[0],next(q for q in nt.nodes if q.type=='OUTPUT_MATERIAL').inputs[0]);tc=nt.nodes.new('ShaderNodeTexCoord');mul=nt.nodes.new('ShaderNodeVectorMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=(23.0,16.0,1.0);nt.links.new(tc.outputs['UV'],mul.inputs[0])
 for q in nt.nodes:
  if q.type=='TEX_IMAGE' and q.image:nt.links.new(mul.outputs[0],q.inputs[0])
 terrain.data.materials.clear();terrain.data.materials.append(m)
# Source park sign is near square portrait, not stretched long. Keep same pole and actor contact root.
board=B.data.objects['DS.back sign face'];board.scale=(.73,1,1.13);letters=B.data.objects['DS.back sign letters'];letters.data.size=.67
# Wider smooth water cells in source; bubbles still genuine geometry from prior R8.
for q in B.data.materials['DS.pond water'].node_tree.nodes:
 if q.type=='TEX_VORONOI':q.inputs['Scale'].default_value=2.9
# True open cab construction with pole/driver separated. Preserve all truck controller motion and actual original tire/chassis.
T=B.data.objects['DS.banana truck full assembly'];lime=B.data.materials.get('R14.truck lime green') or nmat('truck bright lime','A9E127');cab=B.data.objects.get('R14.cab body');cab.hide_render=True
for x in [-2.16,2.16]:
 box('cab side vertical post',(x,-2.68,2.80),(.30,.36,1.46),lime,T);box('cab rear pillar',(x,-.72,2.80),(.30,.32,1.49),lime,T)
box('cab roof',(0,-1.68,3.64),(4.85,2.13,.30),lime,T);box('cab lower hood',(0,-1.68,1.42),(4.85,2.13,1.5),lime,T);box('cab rear lower',(0,-.72,2.05),(4.6,.28,.62),lime,T)
glass=B.data.objects['R14.front glacis'].data.materials[0];nt=glass.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=col('3A7CAB');bs.inputs['Roughness'].default_value=.12;bs.inputs['Transmission Weight'].default_value=.65;bs.inputs['IOR'].default_value=1.16
# Rotate actual licensed curved source banana roof model into front-facing crescent plane.
roof=B.data.objects.get('DS.roof fruit')
if roof:roof.rotation_euler.x=math.pi/2;roof.scale.x*=.76;roof.scale.y*=1.65;roof.scale.z*=.33;roof.location.z=5.62
Vend=B.data.objects['Student White']
for f in range(1482,1768):
 s.frame_set(f+1);B.context.view_layer.update();Vend.location=T.matrix_world@V((0,-1.52,1.86));Vend.rotation_euler.z=T.rotation_euler.z;Vend.keyframe_insert(data_path='location',frame=f+1);Vend.keyframe_insert(data_path='rotation_euler',frame=f+1)
# Real source pose: family is near entry seen from opposite/outside; yaw front toward camera only for that shot.
for f in range(297,385):
 s.frame_set(f+1);u=(f-297)/87
 for root in [D,B.data.objects['Son'],B.data.objects['Brother'],B.data.objects['Baby']]:
  if f<365:root.rotation_euler.z=math.pi-.10;root.keyframe_insert(data_path='rotation_euler',frame=f+1)
# Source fallen body lies on real grass adjacent to the slide. Use evaluated actual native body lowest support, not bounding root z.
def pts(o):
 dp=B.context.evaluated_depsgraph_get();res=[]
 for a in o.children_recursive:
  if a.type=='MESH' and not a.hide_render:
   e=a.evaluated_get(dp);res.extend(e.matrix_world@x.co for x in e.data.vertices)
 return res
support=[]
for f in range(978,1048):
 s.frame_set(f+1);u=(f-978)/69;e=u*u*(3-2*u);D.location.x=183.2+2.2*e;D.location.y=-.1-3.8*e;B.context.view_layer.update();q=pts(D);low=min(v.z for v in q);top=.10+1.8*math.sin(math.pi*min(1,u/.58));D.location.z+=top-low;D.keyframe_insert(data_path='location',frame=f+1);B.context.view_layer.update();low2=min(v.z for v in pts(D));support.append([f,low2,top])
# At source muscle-burst arms-spread Dad is beside cab, not intersecting it. Same inherited native strong variant/rest.
for f in range(1718,1768):
 s.frame_set(f+1);u=(f-1718)/49;D.location.x=188.92+.20*u;D.location.y=-1.29;D.keyframe_insert(data_path='location',frame=f+1)
# Real source camera positions solved in separate pass with q-ray, source landmarks, and obstacle scores.
s.frame_set(25);B.context.preferences.filepaths.save_version=0;B.ops.file.pack_all();B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R14I.blend'),compress=True,relative_remap=False);(P/'qa/R14I_fall_support.json').write_text(json.dumps(support,indent=2))

