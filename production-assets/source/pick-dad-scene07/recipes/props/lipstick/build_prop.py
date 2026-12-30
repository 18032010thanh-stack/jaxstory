"""CC0 Mint true dimensional open lipstick. Select positive-Y original
component before local normalization by source coordinate; preserve original
UV/materials and actual mesh. The GLTF contains two physical sides and UV
splits, not 150 independent props. Cap excluded. See source_manifest."""
import bpy as b,bmesh
from mathutils import Vector as V
from pathlib import Path
def create_lipstick(parent,anchor,source,height=.63):
 before={o.name for o in b.data.objects};b.ops.import_scene.gltf(filepath=str(source))
 added=[o for o in b.data.objects if o.name not in before];ob=next(o for o in added if o.type=='MESH')
 mw=ob.matrix_world.copy();ob.parent=None;ob.matrix_world.identity()
 for v in ob.data.vertices:v.co=mw@v.co
 bm=bmesh.new();bm.from_mesh(ob.data);kill=[v for v in bm.verts if v.co.y<0];bmesh.ops.delete(bm,geom=kill,context='VERTS');bm.to_mesh(ob.data);bm.free()
 vs=[v.co.copy()for v in ob.data.vertices];lo=[min(v[i]for v in vs)for i in range(3)];hi=[max(v[i]for v in vs)for i in range(3)]
 assert lo[1]>0 and hi[2]-lo[2]>1.8
 origin=V(((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]));scale=height/(hi[2]-lo[2])
 for v in ob.data.vertices:v.co=(v.co-origin)*scale
 ob.data.update();v=[v.co.copy()for v in ob.data.vertices];top=max(q.z for q in v);tipset=[q for q in v if q.z>top-.01];tip=sum(tipset,V((0,0,0)))/len(tipset)
 for o in added:
  if o!=ob:b.data.objects.remove(o,do_unlink=True)
 ob.name='S07 true Mint CC0 open lipstick (original mesh and colors)';ob.data.name='S07 CC0 open lipstick isolated, original UV';ob.parent=parent;ob.location=anchor;ob.rotation_mode='QUATERNION';ob.scale=(1,1,1)
 for mat in ob.data.materials:
  n=mat.node_tree.nodes
  p=next(q for q in n if q.type=='BSDF_PRINCIPLED');base=p.inputs['Base Color'];node=base.links[0].from_node if base.is_linked else next(q for q in n if q.type=='TEX_IMAGE')
  n.active=node
  for tx in [x for x in n if x.type=='TEX_IMAGE']:
   # Reuse exact JPEG payload from original GLB embedded buffer view.
   # No Blender generated-image alias, no source file path dependency.
   import json,struct
   raw=Path(source).read_bytes();jn,_=struct.unpack_from('<II',raw,12);gltf=json.loads(raw[20:20+jn]);binary_offset=20+jn+8
   name=tx.image.name.split('.')[0];imeta=next(q for q in gltf['images']if q['name']==name);bv=gltf['bufferViews'][imeta['bufferView']];offset=binary_offset+bv.get('byteOffset',0)
   path=Path(source).parent/('embedded_'+name+('.jpg'if imeta['mimeType']=='image/jpeg'else'.png'));path.write_bytes(raw[offset:offset+bv['byteLength']]);oo=b.data.images.load(str(path),check_existing=True);oo.colorspace_settings.name=tx.image.colorspace_settings.name;oo.pack();tx.image=oo
 return ob,tip,dict(source_removed_cap_vertices=len(kill),remaining_vertices=len(v),remaining_polygons=len(ob.data.polygons),height=height,original_extent=[lo,hi],local_actual_tip=list(tip),true_source='Mint Red Lipstick CC0')
