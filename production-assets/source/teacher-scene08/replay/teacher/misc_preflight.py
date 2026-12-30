"""Private owner-approved genuine Misc preflight, inactive image pack/fake-user and exact reload map.
Never invent face textures, use only existing authorized project Misc and immutable head UVs.
Public export must sanitize raw face data and rehydrate from authorized original pin, not share these private packed face images.
"""
import bpy as b,json
from use_cast_c6 import authentic_faces

def preload(panel,tracks,initial_f, preserve_active=False):
 original={r:b.data.objects[r+' | Head'].active_material.node_tree.nodes.active.image for r in tracks}
 change=authentic_faces(panel,tracks);images={r:{} for r in tracks}
 frames=sorted({int(f) for entries in tracks.values() for f,i in entries}|{int(initial_f)})
 for f in frames:
  change(f)
  for r,entries in tracks.items():
   i=next(i for t,i in reversed(entries) if t<=f);node=b.data.objects[r+' | Head'].active_material.node_tree.nodes.active;im=node.image
   assert 'Misc' in im.name and im.has_data and len(im.pixels)>64,(r,i,im.name)
   im.use_fake_user=True
   if im.packed_file is None:im.pack()
   assert im.packed_file is not None and im.use_fake_user
   images[r][str(i)]=im.name
 change(initial_f)
 active={}
 for r,entries in tracks.items():
  i=next(i for t,i in reversed(entries) if t<=initial_f);node=b.data.objects[r+' | Head'].active_material.node_tree.nodes.active
  if preserve_active:
   im=original[r];assert 'Misc' in im.name and im.has_data;im.use_fake_user=True
   if im.packed_file is None:im.pack()
   node.image=im;images[r][str(i)]=im.name
  active[r]={'misc_id':i,'image_name':node.image.name}
 b.context.scene['teacher_required_misc_map']=json.dumps(images,sort_keys=True);b.context.scene['teacher_required_misc_active']=json.dumps(active,sort_keys=True);b.context.scene['teacher_required_misc_tracks']=json.dumps(tracks,sort_keys=True)
 return from_saved(tracks)

def verify_saved():
 S=b.context.scene;table=json.loads(S['teacher_required_misc_map']);active=json.loads(S['teacher_required_misc_active']);tracks=json.loads(S['teacher_required_misc_tracks']);proof={}
 for r,entries in tracks.items():
  required={str(i) for f,i in entries};assert required==set(table[r]),(r,required,table[r]);p={}
  for i,n in table[r].items():
   im=b.data.images.get(n);assert im and im.packed_file and im.use_fake_user and 'Misc' in im.name,(r,i,n);assert len(im.pixels)>64 and im.has_data,(r,i,n,'actual inactive pixel load');p[i]={'packed':True,'fake_user':True,'size':list(im.size),'genuine_image_name':n}
  im=b.data.objects[r+' | Head'].active_material.node_tree.nodes.active.image;assert im.name==active[r]['image_name'],(r,im.name,active[r]);proof[r]={'required':p,'active':active[r]}
 return proof

def from_saved(tracks=None):
 S=b.context.scene;table=json.loads(S['teacher_required_misc_map']);tracks=tracks or json.loads(S['teacher_required_misc_tracks']);nodes={r:b.data.objects[r+' | Head'].active_material.node_tree.nodes.active for r in tracks}
 for r,entries in tracks.items():
  for f,i in entries:
   n=table[r][str(i)];im=b.data.images.get(n);assert im and im.packed_file and im.use_fake_user
 def change(f):
  active={}
  for r,entries in tracks.items():
   i=next(i for t,i in reversed(entries) if t<=f);im=b.data.images[table[r][str(i)]];nodes[r].image=im;active[r]={'misc_id':i,'image_name':im.name}
  S['teacher_required_misc_active']=json.dumps(active,sort_keys=True)
 return change
