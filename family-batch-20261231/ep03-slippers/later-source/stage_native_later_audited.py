"""Integrate cast, authentic Misc expressions and original animated story props into FAM03.
This operation authors Blender scene data only and never calls any renderer.
Args: redhead.blend support.blend dad.blend misc_dir props_dir new_output.blend
"""
from pathlib import Path
import math as m,sys,hashlib,json,random
import bpy as b
from mathutils import Vector as V,Quaternion,Euler
red_file,support_file,dad_file,misc,prop_folder,out=map(Path,sys.argv[sys.argv.index('--')+1:])
S=b.context.scene
assert S['ep03_epoch']=='replacement-v11' and not out.exists()
U=2.60
def u(v):return V(v)*U
def key(o,p,v,f):
 setattr(o,p,v);o.keyframe_insert(p,frame=f)
def append(f):
 with b.data.libraries.load(str(f.resolve()),link=False,relative=True) as (a,z):z.objects=a.objects
 for o in z.objects:
  if o and o.name not in S.objects:S.collection.objects.link(o)
 return z.objects
append(red_file);append(support_file);append(dad_file)
R=b.data.objects['Redhead'];M=b.data.objects['Mom'];B=b.data.objects['Brother'];D=b.data.objects['DAD | R6']
assert R['family_actor_id']=='Redhead' and M['SL_actor_id']=='SL.CH.MOM_REAL' and B['SL_actor_id']=='SL.CH.BROTHER' and D['family_actor_id']=='DadTank'
J=('Head','Left Arm','Left Leg','Right Arm','Right Leg','Torso')
def r6(root):return {j:b.data.objects[root.name+' '+j] for j in J}
def rgb(h):
 s=tuple(int(h[i:i+2],16)/255 for i in (0,2,4));return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in s)+(1,)
def mat(n,c,r=.61):
 mt=b.data.materials.new(n);mt.use_nodes=True;mt.diffuse_color=rgb(c);p=mt.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=mt.diffuse_color;p.inputs['Roughness'].default_value=r
 return mt
def blank(n,parent=None,location=(0,0,0)):
 o=b.data.objects.new(n,None);S.collection.objects.link(o);o.parent=parent;o.location=location;return o
def cube(n,p,d,mt,parent=None,bevel=.012):
 b.ops.mesh.primitive_cube_add(size=1);o=b.context.object;o.name=n;o.parent=parent
 for v in o.data.vertices:
  for k in range(3):v.co[k]*=d[k]
 o.location=p;o.data.materials.append(mt)
 if bevel:
  z=o.modifiers.new('Local craft edges','BEVEL');z.width=bevel;z.segments=3
 return o
def shp(n,p,a,mt,par=None):
 # New self-authored hair detail and ribbon shapes use explicit deterministic sphere topology.
 # The original approved cast geometry is never passed through this generator.
 N=16;RINGS=8
 vertices=[(0,0,1)]
 for j in range(1,RINGS):
  t=m.pi*j/RINGS
  for i in range(N):
   g=m.tau*i/N;vertices.append((m.sin(t)*m.cos(g),m.sin(t)*m.sin(g),m.cos(t)))
 bottom=len(vertices);vertices.append((0,0,-1))
 faces=[(0,1+i,1+(i+1)%N) for i in range(N)]
 for j in range(RINGS-2):
  for i in range(N):
   k=1+j*N+i;l=1+j*N+(i+1)%N
   faces.append((l,k,k+N,l+N))
 base=1+(RINGS-2)*N
 faces.extend((bottom,base+(i+1)%N,base+i) for i in range(N))
 me=b.data.meshes.new(n);me.from_pydata(vertices,[],faces);me.materials.append(mt)
 o=b.data.objects.new(n,me);S.collection.objects.link(o);o.parent=par;o.location=p;o.scale=a
 for f in me.polygons:f.use_smooth=True
 return o
def text(n,val,p,size,mt,par):
 c=b.data.curves.new(n,'FONT');c.body=val;c.size=size;c.align_x='CENTER';c.align_y='CENTER';c.space_line=.86;c.extrude=.00075;c.materials.append(mt)
 o=b.data.objects.new(n,c);S.collection.objects.link(o);o.parent=par;o.location=p;o.rotation_euler.x=m.pi/2
 return o
def clone_neutral(n,scale,skin,shirt,pants):
 a=blank(n);a.scale=(scale,)*3;a['ep03_independent_cast']='native canonical R6 bones/pivots only; newly distinct identity'
 for j,p0 in r6(R).items():
  p=p0.copy();p.name=n+' '+j;p.animation_data_clear();p.parent=a;S.collection.objects.link(p)
  old=b.data.objects['Redhead | '+j];v=old.copy();v.data=v.data.copy();v.name=n+' | '+j;v.animation_data_clear();v.parent=p;S.collection.objects.link(v)
  v.data.materials.clear();v.data.materials.append(skin if j=='Head' else pants if 'Leg' in j else shirt)
 return a
newskin=mat('Warm sandstone supporting matte','EDC295')
darkskin=mat('Neighbor warm tan matte','AE794C')
floral=mat('Grandma hand sewn autumn flower print','DDB8A0',.77)
nt=floral.node_tree;ns=nt.nodes;lk=nt.links;c=ns.new('ShaderNodeTexCoord');vor=ns.new('ShaderNodeTexVoronoi');vor.inputs['Scale'].default_value=13;lk.new(c.outputs['Generated'],vor.inputs['Vector'])
r=ns.new('ShaderNodeValToRGB')
r.color_ramp.elements[0].position=.17;r.color_ramp.elements[0].color=rgb('491E28')
r.color_ramp.elements[1].position=.44;r.color_ramp.elements[1].color=rgb('E8C8AA')
r.color_ramp.elements.new(.32).color=rgb('A45553');lk.new(vor.outputs['Distance'],r.inputs[0]);lk.new(r.outputs[0],ns['Principled BSDF'].inputs['Base Color'])
grand=clone_neutral('Grandma',.88,newskin,floral,mat('Grandma linen cream pants','DED3BB'))
hair=mat('Grandma silver taupe curls','BBB1AF',.50);ink=mat('Black glasses soft frame','29282D',.38)
g=r6(grand)['Head']
for j in range(14):
 a=j/14*m.tau
 z=.89 + (j%3)*.19
 shp('Grandma immutable rolled curl '+str(j),(.49*m.cos(a),.42*m.sin(a)+.10,z),(.275,.259,.281),hair,g)
shp('Grandma silver back cap',(0,.29,.75),(.654,.49,.55),hair,g)
for side in (-1,1):
 b.ops.mesh.primitive_torus_add(major_segments=28,minor_segments=10,location=(0,0,0),major_radius=.227,minor_radius=.037)
 o=b.context.object;o.name='Grandma approved-staging frame '+str(side);o.parent=g;o.location=(side*.233,-.576,.522);o.rotation_euler.x=m.pi/2;o.data.materials.append(ink)
cube('Grandma bridge black trim',(0,-.59,.537),(.094,.058,.052),ink,g)
actors={'red':R,'mom':M,'kid':B,'gm':grand}
for n,h,c,t in [('stranger','302218','28804F','224173'),('neighborA','B68C49','7BABB6','3F5354'),('neighborB','6D3D2D','469388','C6D7CC'),('neighborC','89817E','536A8D','59435E')]:
 a=clone_neutral(n,.89,darkskin if n=='stranger' else newskin,mat(n+' cloth',c,.72),mat(n+' lower',t,.68))
 hh=mat(n+' swept hair',h,.56);p=r6(a)['Head']
 shp(n+' stable swept scalp',(0,.16,.89),(.66,.51,.41),hh,p)
 for i in range(5):shp(n+' distinct neat swept bangs '+str(i),(-.43+i*.21,-.39,.83+i*.045),(.18,.22,.19),hh,p)
 actors[n]=a
# Native identity files use two unit conventions; carrier converts muscular donor dimensions once, never per shot.
world_dad=blank('Dad canonical scale-to-scene convention')
world_dad.scale=(.616,.616,.616)
D.parent=world_dad
D['source_donor_coordinate_units_to_room']=.616
D['normalization_fact']='9.687 donor units foot-to-hair * .616, locked across all frames; canonical rig and 1.39 root scale unchanged.'
for o in [D,R,M,B,*actors.values()]:
 if o.animation_data:o.animation_data_clear()
def activate_redhead_misc_live(ntr,material):
 # Preserve canonical active Emission->Material Output, original HSV and facing/AO path;
 # the approved face texture originally feeds HSV Color, not the disconnected Principled.
 def upstream(node,seen):
  if node.name in seen:return
  seen.add(node.name)
  for sock in node.inputs:
   for link in sock.links:upstream(link.from_node,seen)
 out=[n for n in ntr.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output]
 assert len(out)==1 and len(out[0].inputs['Surface'].links)==1
 shader=out[0].inputs['Surface'].links[0].from_node
 assert shader.type=='EMISSION','Canonical Redhead active surface changed unexpectedly'
 live=set();upstream(shader,live)
 old=[n for n in ntr.nodes if n.type=='TEX_IMAGE' and n.name in live and n.image and n.image.name.startswith('Redhead Misc 18')]
 assert len(old)==1,'No unique original live canonical Redhead Misc texture'
 orig_tex=old[0];im=orig_tex.image;W,H=im.size
 assert W and H and im.colorspace_settings.name=='Linear Rec.709'
 corners=[tuple(im.pixels[(y*W+x)*4:(y*W+x)*4+4]) for x,y in ((0,0),(W-1,0),(0,H-1),(W-1,H-1))]
 assert all(max(abs(k[j]-material.diffuse_color[j]) for j in range(4))<=1e-5 for k in corners),('Original Redhead uniform skin corners differ',corners,tuple(material.diffuse_color))
 oldlinks=[l for l in orig_tex.outputs['Color'].links if l.to_node.name in live]
 assert len(oldlinks)==1 and oldlinks[0].to_node.type=='HUE_SAT' and oldlinks[0].to_socket.name=='Color'
 assert not any(l.to_node.name in live for l in orig_tex.outputs['Alpha'].links)
 dest=oldlinks[0].to_socket
 bs=next(n for n in ntr.nodes if n.type=='BSDF_PRINCIPLED')
 chain=bs.inputs['Base Color'].links
 assert len(chain)==1
 selected=chain[0].from_socket
 # Prior constructed chain uses exact authentic PNG alpha over exact approved uniform skin RGB,
 # with original stepped Misc selection. Keep existing canonical old HSV/emission stylization.
 for tx in [n for n in ntr.nodes if n.name.startswith('Authorized Misc source')]:
  tx.interpolation=orig_tex.interpolation;tx.projection=orig_tex.projection;tx.extension=orig_tex.extension
  for l in orig_tex.inputs['Vector'].links:ntr.links.new(l.from_socket,tx.inputs['Vector'])
 ntr.links.remove(oldlinks[0]);ntr.links.new(selected,dest)
 after=set();upstream(shader,after)
 authored=[n.name for n in ntr.nodes if n.name.startswith('Authorized Misc source')]
 assert authored and all(k in after for k in authored)
 assert all(n.name in after for n in ntr.nodes if n.name.startswith('Active slot Misc'))
 assert out[0].inputs['Surface'].links[0].from_node==shader

def scene_pos(a,coords):
 if a is D:
  for f,x,y,zrot in coords:
   key(world_dad,'location',u((x,y,0)),f);key(world_dad,'rotation_euler',(0,0,m.radians(zrot)),f)
 else:
  for f,x,y,zrot in coords:
   key(a,'location',V((x*U,y*U,3*a.scale.z+.016)),f);key(a,'rotation_euler',(0,0,m.radians(zrot)),f)
def pose(a,rows):
 if a is D:
  for row in rows:
   f,left,right,hop,head,yw,*legs=row
   for nm,rx,ry,rz in [('Left Arm',left,-hop,0),('Right Arm',right,hop,0),('Head',head,0,yw),('Left Leg',legs[0] if legs else 0,0,0),('Right Leg',legs[1] if legs else 0,0,0)]:
    p=D.pose.bones[nm];rest=p.bone.matrix_local.to_quaternion();q=Euler(tuple(m.radians(x) for x in (rx,ry,rz))).to_quaternion()
    p.rotation_quaternion=rest.inverted()@q@rest;p.keyframe_insert('rotation_quaternion',frame=f)
  return
 joints=r6(a)
 for row in rows:
  f,left,right,hop,head,yw,*legs=row
  for nm,offs in [('Left Arm',(left,-hop,0)),('Right Arm',(right,hop,0)),('Head',(head,0,yw)),('Left Leg',(legs[0] if legs else 0,0,0)),('Right Leg',(legs[1] if legs else 0,0,0))]:
   j=joints[nm];j.rotation_mode='XYZ';key(j,'rotation_euler',tuple(m.radians(x) for x in offs),f)
P={
 'red':[(0,-.52,1.70,-8),(16,-1.68,-.38,-108),(36,-1.68,-.39,-108),(37,.03,1.77,-3),(61,.03,1.77,-3),(62,-.17,-2.72,179),(101,-.17,-2.72,179),(102,-.34,-.46,-13),(134,-.34,-.46,-13),(313,-.70,1.65,6),(546,-.33,.24,-10),(547,-.18,.24,8),(579,-.20,.23,12),(580,-2.02,1.40,86),(619,-2.02,1.40,83),(620,-.24,.24,40),(708,-.31,.79,19),(769,-.29,.73,12),(891,-.34,.76,16),(1010,-.58,.69,9),(1125,-.60,.42,7),(1126,-.42,-.52,5),(1140,-.43,-.68,6),(1180,-.50,-.77,6)],
 'mom':[(0,.24,1.74,-2),(133,.33,-.31,16),(163,-.38,1.76,-4),(164,-.38,1.75,-4),(190,-.38,1.75,-4),(333,10.62,.31,178),(334,10.78,.37,171),(350,10.66,.68,172),(363,10.73,.63,163),(371,10.73,.63,163),(374,10.74,.62,147),(376,10.76,.57,5),(377,10.76,.52,-37),(416,10.77,.50,-20),(511,-.46,.26,5),(546,-.48,.26,5),(620,-.61,.72,5),(691,-.45,-.33,12),(726,-.46,-.42,12),(791,-.46,-.42,12),(914,-.42,-2.73,5),(915,-.25,-3.44,0),(938,-.25,-3.48,4),(939,-.45,.08,4),(1011,-.46,.08,5),(1050,-.58,-.12,51),(1083,-.58,-.12,50),(1126,-.71,.15,22),(1150,-.73,.18,9),(1180,-.70,.21,8)],
 'gm':[(0,1.35,.90,139),(190,1.01,1.69,-2),(191,1.01,1.69,-2),(231,1.01,1.69,-2),(334,1.24,1.47,-14),(643,.89,.24,9),(1011,.95,.24,9),(1180,1.02,.34,8)],
 'kid':[(0,.45,1.80,-3),(230,.0,1.70,-5),(231,.0,1.67,-5),(266,.0,1.67,-5),(335,.92,1.71,-2),(643,.47,.44,-5),(1180,1.10,.46,4)],
 'stranger':[(0,-.11,-3.96,5),(62,-.10,-3.72,4),(86,-.10,-3.49,2),(100,-.11,-3.79,15),(790,-14.0,-5.39,94),(816,-14.0,-5.39,94),(855,-14.0,-5.37,98)],
 'neighborA':[(0,-8.45,-5.32,87),(791,-8.43,-5.4,89),(817,-8.44,-5.45,91),(856,-13.73,-5.28,2),(891,-13.73,-5.28,2)],
 'neighborB':[(0,-8.02,-5.40,-88),(791,-8.03,-5.39,-86),(817,-8.02,-5.40,-87),(856,-13.05,-5.31,-3),(891,-13.05,-5.31,-3)],
 'neighborC':[(0,-14.64,-5.41,-107),(817,-14.64,-5.41,-101),(856,-14.43,-5.32,1),(891,-14.43,-5.32,1)],
 'dad':[(0,.85,1.73,-11),(264,.78,1.80,0),(265,.78,1.80,0),(299,.78,1.80,0),(415,11.23,.42,178),(416,11.26,.42,178),(445,11.27,.53,174),(446,-1.43,-5.94,32),(463,-1.44,-5.91,29),(510,.63,.35,0),(511,.64,.35,0),(546,.63,.36,3),(620,.52,.44,-15),(691,.59,.42,-1),(1011,.44,.33,2),(1012,.43,.29,2),(1051,.43,.12,2),(1083,.43,.08,2),(1126,.43,.09,2),(1180,.43,.09,2)]
}
A={**actors,'dad':D}
for n,p in P.items():scene_pos(A[n],p)
Q={
 'red':[(0,-35,-47,12,5,2),(17,-67,-41,6,-7,-19),(36,-69,-39,5,-6,-14),(37,-61,-66,8,10,0),(50,-69,-68,5,9,-6),(61,-30,-41,8,5,0),(62,-14,-25,8,-2,4),(79,-31,-63,9,3,4),(88,-47,-70,7,6,2),(102,-61,-65,7,2,-8),(115,-46,-77,15,-7,-18),(132,-16,-29,8,-4,12),(334,0,0,5,0,-8),(547,-58,-75,26,-5,3),(580,0,-48,6,16,14),(610,0,-58,7,15,12),(620,-78,-68,24,-5,23),(632,-70,-75,32,-4,10),(643,-12,-14,8,5,-6),(692,-7,-6,6,10,-8),(734,-63,-24,13,-7,7),(752,-39,-15,10,-5,8),(939,-2,-2,5,10,-8),(1012,-11,-7,7,-7,13),(1126,0,-14,6,-5,0),(1141,-56,-69,10,-7,4),(1172,-52,-70,19,-3,4),(1180,-47,-71,19,-8,7)],
 'mom':[(0,-38,-47,11,8,-7),(164,-52,-48,12,8,4),(181,-72,-66,15,11,-6),(190,-29,-38,11,7,4),(334,-24,-53,9,2,12),(340,-14,-74,11,3,9),(351,-19,-80,13,8,5),(357,-19,-17,6,9,3),(371,-19,-17,6,9,3),(374,-32,-31,13,4,4),(377,-91,-69,23,0,9),(379,-89,-76,22,-3,11),(393,-32,-28,10,3,5),(408,-72,-66,19,-9,13),(511,-63,-65,19,-5,7),(541,-38,-35,6,-3,8),(643,-20,-17,5,11,-5),(692,-41,-57,5,22,6),(708,-61,-57,9,27,0),(725,-51,-72,11,12,1),(740,-42,-98,22,-6,2),(765,-55,-97,26,-6,3),(775,-64,-65,17,-2,-12),(790,-84,-81,21,-4,5),(915,-45,-45,14,1,1),(939,-73,-75,14,-9,5),(977,-65,-72,19,-6,3),(1051,-63,-82,14,2,15),(1072,-77,-83,14,4,11),(1087,-42,-14,10,-3,13),(1126,-7,-18,7,-4,5),(1180,-16,-12,8,-3,3)],
 'gm':[(0,-24,-38,10,7,5),(191,-40,-46,11,12,9),(203,-67,-53,9,10,4),(229,-61,-66,16,5,-7),(331,-20,-15,9,4,-8),(643,-6,-4,7,5,6),(699,-22,-31,9,10,-6),(740,-40,-45,14,-6,8),(1051,-17,-19,9,1,-7),(1180,-10,-8,8,2,-4)],
 'kid':[(0,-24,-28,13,5,-9),(231,-22,-66,11,0,3),(242,-41,-102,9,-3,13),(252,-54,-71,14,-9,5),(264,-21,-36,7,0,2),(334,0,0,4,0,8),(643,-15,-8,8,6,3),(1012,0,0,5,0,-9),(1180,-13,-6,6,0,9)],
 'dad':[(0,-24,-37,7,3,3),(265,-55,-55,10,8,0),(279,-63,-58,11,7,-2),(298,-47,-56,7,6,4),(416,-31,-44,11,3,9),(428,-49,-59,12,8,5),(446,-52,-44,11,10,3),(459,-70,-43,9,6,5),(463,-59,-33,9,3,7),(511,-60,-78,16,-3,8),(531,-51,-85,19,-7,5),(546,-9,-11,7,-1,4),(620,-2,-4,5,2,-18),(643,-7,-9,7,3,-9),(1012,-43,-43,7,6,-9),(1030,-55,-57,6,13,5),(1051,-18,-21,8,6,13),(1074,-3,-5,7,-8,-13),(1084,0,0,5,5,7),(1126,-7,-8,5,-4,3),(1180,-4,-4,5,-1,1)],
 'stranger':[(0,0,0,5,0,4),(62,-39,-43,11,-3,7),(81,-52,-61,8,5,5),(93,-64,-66,7,3,6),(101,-12,-21,7,2,19),(817,-34,-32,9,0,-7),(851,-6,-7,7,1,15)],
 'neighborA':[(0,0,0,5,0,0),(791,-28,-60,13,-4,8),(815,-68,-71,13,3,5),(856,-71,-69,25,3,-11),(890,-83,-70,23,-7,12)],
 'neighborB':[(0,0,0,5,0,0),(790,-57,-63,12,-5,8),(817,-44,-48,10,-8,-11),(856,-77,-74,25,9,6),(890,-74,-82,23,-5,4)],
 'neighborC':[(0,0,0,5,0,0),(817,-38,-42,12,-4,-7),(855,-27,-36,12,-7,8),(856,-82,-71,28,-2,6),(890,-78,-75,23,-7,1)]
}
for n,rows in Q.items():pose(A[n],rows)
# Hard changes between physical zones only while the actor is off camera on matching source cuts.
# Hide whole groups on narrative gaps to avoid ghost actors and false floor intersections.
visible={'red':[(0,164),(313,333),(547,642),(643,791),(939,1010),(1126,1180)],
 'mom':[(0,16),(102,133),(164,190),(314,415),(511,546),(643,790),(915,1011),(1051,1180)],
 'gm':[(0,16),(191,230),(314,333),(643,790),(939,1011)],
 'kid':[(0,16),(231,264),(314,333),(643,691)],
 'dad':[(0,16),(265,298),(416,463),(511,546),(620,642),(1012,1180)],
 'stranger':[(62,101),(817,855)],'neighborA':[(791,816),(856,890)],'neighborB':[(791,816),(856,890)],'neighborC':[(817,890)]}
def active(o,spans):
 for f in sorted({0,*[i for a,z in spans for i in (a,z+1) if i<=1180]}):
  o.hide_render=not any(a<=f<=z for a,z in spans);o.keyframe_insert('hide_render',frame=f)
for n,a in A.items():
 for o in [a,*a.children_recursive]:active(o,visible[n])
# Original Misc texture selection; actual UVs from canonical meshes remain unaltered.
track={
 'red':[(0,117),(17,98),(37,34),(62,1),(102,24),(126,102),(314,23),(547,32),(580,5),(620,29),(643,1),(726,29),(766,47),(939,59),(1013,18),(1126,34)],
 'mom':[(0,47),(102,1),(164,47),(334,47),(355,23),(377,102),(393,134),(511,134),(643,47),(692,47),(726,29),(740,1),(766,59),(915,59),(939,122),(1051,86),(1083,59)],
 'kid':[(0,47),(231,5),(241,59),(643,47)],
 'gm':[(0,47),(191,47),(214,115),(314,47),(643,1),(766,47)],
 'dad':[(0,47),(265,59),(416,98),(446,95),(511,59),(620,16),(1012,118),(1051,24),(1083,32),(1126,23)],
 'stranger':[(0,47),(62,47),(94,59),(817,47)],'neighborA':[(0,47),(791,47),(856,59)],'neighborB':[(0,47),(791,47),(856,59)],'neighborC':[(0,47),(817,52),(856,59)]}
imgcache={}
for n,a in A.items():
 head=b.data.objects['R6 | Head' if a is D else a.name+' | Head']
 orig=head.active_material;mt=orig.copy();head.active_material=mt;ntr=mt.node_tree
 bs=next(nd for nd in ntr.nodes if nd.type=='BSDF_PRINCIPLED')
 oldcolor=bs.inputs['Base Color']
 for link in tuple(oldcolor.links):ntr.links.remove(link)
 nd=ntr.nodes.new('ShaderNodeRGB');nd.outputs[0].default_value=mt.diffuse_color;prev=nd.outputs[0]
 for mid in sorted(set(i for f,i in track[n])):
  if mid not in imgcache:
   file=misc/f'texture.{mid:04d}.png';assert file.exists()
   tx=b.data.images.load(str(file.resolve()),check_existing=True);tx.pack();tx['authorized_misc_id']=mid;imgcache[mid]=tx
  tex=ntr.nodes.new('ShaderNodeTexImage');tex.name=f'Authorized Misc source {mid}';tex.image=imgcache[mid];tex.extension='EXTEND'
  ctrl=ntr.nodes.new('ShaderNodeValue');ctrl.name=f'Active slot Misc {mid}'
  for f,j in track[n]:
   ctrl.outputs[0].default_value=float(j==mid);ctrl.outputs[0].keyframe_insert('default_value',frame=f)
  multiply=ntr.nodes.new('ShaderNodeMath');multiply.operation='MULTIPLY';ntr.links.new(tex.outputs['Alpha'],multiply.inputs[0]);ntr.links.new(ctrl.outputs[0],multiply.inputs[1])
  mix=ntr.nodes.new('ShaderNodeMixRGB');ntr.links.new(multiply.outputs[0],mix.inputs[0]);ntr.links.new(prev,mix.inputs[1]);ntr.links.new(tex.outputs['Color'],mix.inputs[2]);prev=mix.outputs[0]
 ntr.links.new(prev,oldcolor)
 if n=='red':activate_redhead_misc_live(ntr,mt)
 for f,j in track[n]:head['current_misc_id']=j;head.keyframe_insert('["current_misc_id"]',frame=f)
 for fc in ntr.animation_data.action.fcurves:
  for kp in fc.keyframe_points:kp.interpolation='CONSTANT'
# Licensed props. The toothless straps remain native polygonal meshes; no 2D replacements.
def glb(name,file,destination,width,axis=0):
 f=prop_folder/file;pin=next(x for x in json.loads((Path(__file__).resolve().parent/'asset-pins.json').read_text())['props'] if x['file']==file)
 assert hashlib.sha256(f.read_bytes()).hexdigest()==pin['sha256']
 old=set(b.data.objects);b.ops.import_scene.gltf(filepath=str(f.resolve()));b.context.view_layer.update()
 obs=set(b.data.objects)-old;meshes=[o for o in obs if o.type=='MESH'];assert meshes
 root=blank(name);root['CC0 SHA256']=pin['sha256'];root['source']=pin['page']
 xyz=[o.matrix_world@V(v) for o in meshes for v in o.bound_box];lo=V([min(v[i] for v in xyz) for i in range(3)]);hi=V([max(v[i] for v in xyz) for i in range(3)]);center=(lo+hi)/2;center.z=lo.z
 for o in meshes:
  w=o.matrix_world.copy();w.translation-=center;o.parent=root;o.matrix_world=w
 for o in obs:
  if o not in meshes:b.data.objects.remove(o,do_unlink=True)
 sc=U*width/(hi[axis]-lo[axis]);root.scale=(sc,)*3;root.location=u(destination)
 return root,meshes
mail,mailmesh=glb('Curbside licensed mail envelope housing','mailbox.glb',(-1.04,-6.27,.006),.39,0)
sole,solemesh=glb('Original distinct pink pair on closet shelf','flip-flops.glb',(11.61,1.42,.748),.265)
for ob in solemesh:
 # Preserve authentic imported mesh geometry and use original tonal read; tint dark coral and turquoise toward pink/sand.
 for mt in ob.data.materials:
  if not mt.node_tree:continue
  nt=mt.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');x=bs.inputs['Base Color']
  if x.is_linked:
   prior=x.links[0].from_socket;nt.links.remove(x.links[0])
   gain=nt.nodes.new('ShaderNodeMixRGB');gain.blend_type='MIX';gain.inputs[0].default_value=.50;gain.inputs[2].default_value=rgb('D593AF');nt.links.new(prior,gain.inputs[1]);nt.links.new(gain.outputs[0],x)
def clone_prop(src,name):
 d=blank(name);d.scale=src.scale
 for o in src.children:
  co=o.copy();co.name=name+' '+o.name;S.collection.objects.link(co);co.parent=d;co.matrix_basis=o.matrix_basis.copy()
 return d
hero=clone_prop(sole,'Mom first returned pink pair')
for a,span in [(sole,[(416,446)]),(hero,[(723,788)])]:
 for o in [a,*a.children_recursive]:active(o,span)
def kg(o,rows):
 for f,p,rx,ry,rz in rows:
  key(o,'location',u(p),f);key(o,'rotation_euler',tuple(m.radians(v) for v in (rx,ry,rz)),f)
kg(sole,[(0,(11.61,1.42,.748),0,0,8),(427,(11.61,1.42,.748),0,0,8),(434,(11.34,.92,.99),22,0,18),(445,(11.26,.82,.94),13,0,14)])
kg(hero,[(723,(-.59,-.87,.112),0,0,19),(727,(-.62,-.84,.42),29,9,3),(736,(-.69,-.65,1.20),62,-3,6),(759,(-.70,-.65,1.23),66,-9,3),(788,(-.63,-.67,1.21),59,3,18)])
flags=[('FRA',['283C95','F9F0E8','D42F40']),('DEU',['22252A','CB2D37','F2B739']),('ITA',['268558','F6E9D6','C72B39']),('HUN',['D32C3C','FAE9E3','3D905C']),('NLD',['C93644','F9ECE0','28538E']),('BEL',['282529','F4BE3B','DF3945'])]
for j,(label,colors) in enumerate(flags):
 for k in (0,1,2):
  idx=3*j+k;r=.30+.144*(idx%5);a=idx*1.18
  x=r*m.cos(a)-.24;y=r*m.sin(a)*.68-.71
  xx=clone_prop(sole,'Returned floor slippers %02d'%idx);xx.location=u((x,y,.035));xx.rotation_euler.z=a
  for o in [xx,*xx.children_recursive]:active(o,[(939,1011)])
  if k==0:
   s=blank('World gift note '+label,location=u((x+.034,y,.04)))
   pole=cube(label+' real tiny flag pin',u((0,0,.099)),u((.011,.011,.198)),mat('Bamboo flag skewer '+label,'BE9973'),s,.002)
   active(pole,[(939,1011)])
   for q,col in enumerate(colors):
    loc=(q*.023-.014,-.006,.171) if label in ('FRA','ITA','BEL') else (.021,-.006,.188-q*.021)
    md=(.023,.008,.062) if label in ('FRA','ITA','BEL') else (.067,.007,.021)
    panel=cube(label+' flag colored strip '+str(q),u(loc),u(md),mat(label+' flag ink '+str(q),col),s,.002);active(panel,[(939,1011)])
# Gift box geometry, no photo copy and no animation-generated sounds.
def simple_gift(n,d,col,warm):
 root=blank(n);W,L,H=d
 cube(n+' wrapped carton',u((0,0,H/2)),u(d),col,root,.018*U)
 cube(n+' satin tie front',u((0,-L/2-.008,H/2)),u((W*.16,.013,H+.011)),warm,root,.004*U)
 cube(n+' satin tie on top',u((0,0,H+.012)),u((W*.16,L+.01,.013)),warm,root,.004*U)
 return root
gold=b.data.materials['Satin ribbon Gold'];paper=b.data.materials['Off-white calendar stock'];red=b.data.materials['Gift wrap Carmine'];blue=b.data.materials['Gift wrap Cobalt']
parcel=simple_gift('Causal outgoing blue package',(.29,.24,.30),blue,gold)
kg(parcel,[(265,(.79,1.30,.754),0,0,0),(298,(.79,1.30,.754),0,0,0),(446,(-1.39,-6.20,.90),0,0,7),(452,(-1.27,-6.31,.91),0,0,11),(459,(-1.14,-6.41,.92),0,0,15),(463,(-1.09,-6.43,.92),0,0,17)])
for o in [parcel,*parcel.children_recursive]:active(o,[(265,298),(446,463)])
swap=simple_gift('Blue exchange recipient gift',(.27,.28,.29),blue,gold)
kg(swap,[(62,(-.17,-3.69,1.11),0,0,3),(82,(-.17,-3.43,1.12),0,0,7),(93,(-.18,-3.26,1.14),0,0,7),(101,(-.17,-3.13,1.13),0,0,10),(102,(-.44,-.68,1.13),0,0,9),(130,(-.44,-.73,1.14),0,0,9)])
for o in [swap,*swap.children_recursive]:active(o,[(62,133)])
openroot=blank('Blue box that returns first pink pair',location=u((-.58,-.78,.037)))
base=cube('Known returned gift physical bottom',u((0,0,.127)),u((.36,.33,.254)),blue,openroot,.016)
lid=cube('Physical detached first gift lid',u((0,0,.271)),u((.384,.346,.048)),blue,openroot,.016)
for f,z,dy,rx in [(692,.269,0,0),(711,.271,0,0),(719,.345,.08,-28),(726,.132,.356,-19),(790,.042,.43,0)]:
 key(lid,'location',u((0,dy,z)),f);key(lid,'rotation_euler',(m.radians(rx),0,0),f)
for o in [base,lid]:active(o,[(643,788)])
# Finale: Dad box has 3D sides, a genuine frontal label and independently articulated red ribbon bow.
big=blank('Wrap Dad tall box')
kg(big,[(1051,(.43,.07,-.27),0,0,0),(1060,(.43,.07,-.03),0,0,0),(1075,(.43,.07,.42),0,0,0),(1083,(.43,.07,.535),0,0,0),(1180,(.43,.07,.535),0,0,0)])
for n,loc,sz in [('front',(0,-.49,.412),(1.68,.054,.824)),('back',(0,.49,.412),(1.68,.054,.824)),('left',(-.816,0,.412),(.05,.974,.824)),('right',(.816,0,.412),(.05,.974,.824))]:
 cube('Wrapped Dad '+n,u(loc),u(sz),red,big,.023)
cube('Physical paper tag attached to wrapped Dad',u((.36,-.53,.460)),u((.65,.023,.43)),paper,big,.012)
text('Near-front date typography','OPEN\nDECEMBER\n31ST',u((.36,-.545,.46)),.096*U,red,big)
for o in [big,*big.children_recursive]:active(o,[(1051,1180)])
physical=blank('Dad wearable present-bow prop')
physical.parent=D;physical.parent_type='BONE';physical.parent_bone='Head';physical.location=(0,1.44,0);physical.rotation_euler=(m.pi/2,0,0)
for i in (-1,1):
 o=shp('Dad bow red velvet side '+str(i),(i*.28,0,.09),(.33,.13,.20),red,physical);o.rotation_euler.y=m.radians(i*23)
shp('Dad bow central tightly tied knot',(0,0,.047),(.15,.14,.12),red,physical)
for o in [physical,*physical.children_recursive]:active(o,[(1012,1180)])
for f,z in [(511,2.38),(535,2.39),(546,2.39)]:
 mk=b.data.objects.get('Sign temporary')
 if not mk:
  mk=blank('Sign temporary');cube('Sign pole',u((0,0,-.63)),u((.049,.047,1.28)),b.data.materials['Cabinet medium opened wood'],mk,.002)
  cube('Solid holiday sign board',u((0,0,0)),u((1.23,.055,.58)),paper,mk,.013)
  text('Seasonal red sign paint','MERRY\nCHRISTMAS!',u((0,-.031,0)),.126*U,red,mk)
 key(mk,'location',u((.19,.045,z)),f)
for o in [mk,*mk.children_recursive]:active(o,[(511,546)])
for o in b.data.objects:
 if o.animation_data and o.animation_data.action:
  for fc in o.animation_data.action.fcurves:
   const=fc.data_path=='hide_render' or 'current_misc_id' in fc.data_path
   for p in fc.keyframe_points:
    p.interpolation='CONSTANT' if const else ('LINEAR' if o.type=='CAMERA' else 'BEZIER')
    if p.interpolation=='BEZIER':p.handle_left_type=p.handle_right_type='AUTO_CLAMPED'
S.frame_set(0);S['ep03_native_scope']='native draft V1.1 cast, cameras, story animation and props; no render/QA approval'
S['ep03_actor_unit_ratio_locked']=.616
S['ep03_render_route']='Verified authorized GitHub Actions only, explicit Root allocation.'
S['ep03_audio_status']='No sound in this native scene; authorized supplied English mixed original packaged separately only.'
b.context.preferences.filepaths.save_version=0;b.ops.file.pack_all();b.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True)
print('Replacement native draft only:',len(S.objects),'objects;',len(S.timeline_markers),'cameras;',len(imgcache),'genuine Misc IDs')
