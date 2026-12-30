"""Build the CC0-derived true 3D phone in the already loaded scene; all geometry
children have original palm grip coordinate. Local front is -Y, top +Z."""
import bpy as b,math,json
from mathutils import Vector as V
from pathlib import Path
P=Path(__file__).resolve().parent
def create(parent,loc,st,width=.67,height=1.55):
 scene=b.context.scene;root=st.empty('PD_PROP_3310 actual handheld original grip',loc,parent);root.rotation_mode='QUATERNION';root['immutable_prop_id']='PD_PHONE_3310_CC0_RONES'
 outline=json.loads((P/'outline.json').read_text())['outline'];poly=[((x-.5)*width,(.5-y)*height) for x,y in outline];n=len(poly)
 # Four closed bevel rings around the downloaded public vector silhouette.
 rings=[(.90,-.115),(1,-.075),(1,.075),(.90,.115)]
 zc=height*.22
 v=[(x*s,y,z*s+zc) for s,y in rings for x,z in poly]
 faces=[tuple(reversed(range(n)))]+[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(3) for j in range(n)]+[tuple(range(3*n,4*n))]
 me=b.data.meshes.new('CC0 vector traced closed 4-ring handset shell');me.from_pydata(v,[],faces);me.update();ob=b.data.objects.new('PD_PHONE_3310 actual thick navy polycarbonate body',me);scene.collection.objects.link(ob);ob.parent=root
 mat=st.color('283855');mat=mat.copy();mat.name='PD_PHONE_3310 authored CC0-vector LCD and bezel face';mat.use_nodes=True;nd=mat.node_tree.nodes.new('ShaderNodeTexImage');img=b.data.images.load(str(P/'telephone_front_authored.png'));img.pack();img.filepath='//telephone_front_authored.png';nd.image=img;mat.node_tree.links.new(nd.outputs['Color'],mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color']);mat.node_tree.nodes.active=nd;me.materials.append(mat);me.materials.append(st.color('283855'));me.materials.append(st.color('bcc5d4'))
 uv=me.uv_layers.new()
 for p in me.polygons:
  p.material_index=0 if p.index==0 else 2 if 1<=p.index<=n else 1
  for li in p.loop_indices:
   q=me.vertices[me.loops[li].vertex_index].co;uv.data[li].uv=(q.x/(width*.90)+.5,(q.z-zc)/(height*.90)+.5)
 # 12 raised physical pill keycaps, based on CC0 vector centers.
 # A separate authored LCD plane is part of shell graphic, not a fake phone.
 for row,cy in enumerate([.685,.758,.831,.903]):
  for col,cx in enumerate([.215,.5,.785]):
   x=(cx-.5)*width*.9;z=(.5-cy)*height*.90+zc
   key=st.oval(root,(x,-.122,z),(.135,.038,.066),'d7d8ca');key.name='PD_PHONE_3310 actual raised key %02d'%(row*3+col+1)
   # Actual tiny numeral glyph for close-up. Font orientation lies on front.
   st.text(root,(x,-.143,z),str((row*3+col+1)%12) if row<3 else ('*','0','#')[col],.032,'3c4141')
   text=next(o for o in root.children if o.type=='FONT' and o.name.startswith(str((row*3+col+1)%12) if row<3 else ('*','0','#')[col]) and not o.get('phone_key'))
   text.name='PD_PHONE_3310 inset key number %02d'%(row*3+col+1);text['phone_key']=1
 return root,ob
