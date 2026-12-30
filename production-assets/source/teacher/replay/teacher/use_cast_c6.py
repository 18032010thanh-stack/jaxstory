"""Append exact owner-approved immutable cast collections, use actual project Misc."""
import sys,hashlib,json
from pathlib import Path
import bpy as b
from mathutils import Vector as V
D=Path(__file__).resolve().parent
C6=D/'cast_c1'
sys.path.insert(0,str(C6))
import build_registry as reg
import sets_and_cast as kit
P=C6/'Teacher_Cast_C6_candidate.blend'
if not P.is_file():
 raise FileNotFoundError('Run the release MISC relink tool to populate replay/teacher/cast_c1/Teacher_Cast_C6_candidate.blend first.')
audit=json.loads((C6/'Teacher_Cast_C6_look_audit.json').read_text())['asset_set']
def load_cast(locmap):
 ids=[audit[a]['id'] for a in locmap]
 with b.data.libraries.load(str(P),link=False) as (frm,to):
  assert all(x in frm.collections for x in ids)
  to.collections=ids
 for collection in to.collections:
  kit.st.S.collection.children.link(collection)
  role=next(a for a in locmap if audit[a]['id']==collection.name)
  rt=next(o for o in collection.objects if o.get('cast_id')==collection.name)
  assert rt['immutable_look_sha256']==audit[role]['immutable_look_sha256']
  assert rt['base_donor_sha256']==audit[role]['body_source_sha256']
  j={k:b.data.objects[role+' '+k] for k in ('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg')}
  rt.location=V(locmap[role]);rt.rotation_euler=(0,0,0)
  kit.JART[role]=(rt,j);reg.DIRECT[role]=(rt,j)
  assert reg.verify(role)['rig']==audit[role]['rig']
 return kit.JART

def authentic_faces(panel,tracks):
 # Read official MISC index images available under project-authorized panel folder.
 # Reuse exact owner-approved C6 UV coordinates; never rebuild/morph face or head.
 import numpy as np
 face=kit.face
 face.tracks=tracks
 _,_,urls=panel; local=next((D/'face').rglob('Misc'))
 layers={};cache={};nodes={}
 for role in tracks:
  ob=b.data.objects[role+' | Head']
  node=ob.active_material.node_tree.nodes.active
  assert node.type=='TEX_IMAGE' and 'Misc' in node.image.name
  skin=np.array(ob.active_material.diffuse_color[:3],dtype=np.float32)
  nodes[role]=(node,skin)
 def change(f):
  for role,tr in tracks.items():
   i=next(x for n,x in reversed(tr) if n<=f)
   node,skin=nodes[role]
   key=(role,i)
   if key not in cache:
    if i not in layers:
     p=local/f'texture.{i:04d}.png'
     src=b.data.images.load(str(p));src.scale(384,384)
     a=np.empty(384*384*4,dtype=np.float32);src.pixels.foreach_get(a)
     layers[i]=a.reshape((-1,4));b.data.images.remove(src)
    rgba=layers[i].copy();alpha=rgba[:,3:4]
    rgba[:,:3]=rgba[:,:3]*alpha + skin*(1-alpha);rgba[:,3]=1
    im=b.data.images.new(f'{role} C6 Project Misc {i}',384,384,float_buffer=True)
    im.pixels.foreach_set(rgba.ravel());im.update();cache[key]=im
   node.image=cache[key]
 return change
