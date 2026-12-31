"""Create hash-bound private runner fixture copies of already packed native textures, not public outputs.
Run inside allocated GitHub prep job, with job_dir on private runner storage before outbound-only CMS.
"""
import bpy as b,hashlib,json,sys
from pathlib import Path
root=Path(sys.argv[-1]).resolve();root.mkdir(parents=True,exist_ok=True)
d=root/'packed-texture-deps';d.mkdir(exist_ok=True)
rows={}
# Blender's append remembers the original donor path in a read-only weak ID reference.
# It is not required by the scene, but blend_paths() lists it. Copy only linked-tagged
# datablocks, preserving pixels, vertices, UVs, rest/bone hierarchy and shader graphs,
# and retain their exact names; do not carry original donor files into a media artifact.
def fp(ob):
 def h(v):return hashlib.sha256(repr(v).encode('utf-8')).hexdigest()
 if isinstance(ob,b.types.Image):
  assert ob.packed_file
  return ('image',h((tuple(ob.size),ob.colorspace_settings.name,ob.alpha_mode,dict(ob.items()))),hashlib.sha256(bytes(ob.packed_file.data)).hexdigest())
 if isinstance(ob,b.types.Armature):
  return ('rest',h([(bone.name,bone.parent.name if bone.parent else None,tuple(tuple(row) for row in bone.matrix_local),tuple(bone.head_local),tuple(bone.tail_local),bone.use_connect) for bone in ob.bones]))
 if isinstance(ob,b.types.Mesh):
  return ('mesh',h(([(tuple(v.co),tuple(v.normal)) for v in ob.vertices],[(tuple(p.vertices),p.material_index,p.use_smooth) for p in ob.polygons],[(a.name,[tuple(z.uv) for z in a.data]) for a in ob.uv_layers],[m.name if m else None for m in ob.materials])))
 if isinstance(ob,b.types.Material):
  nt=ob.node_tree
  def vr(x):
   if isinstance(x,(str,int,float,bool)):return x
   try:return tuple(x)
   except TypeError:return repr(x.__class__)
  graph=([ (n.name,n.bl_idname,[(q.identifier,vr(q.default_value)) for q in n.inputs if hasattr(q,'default_value')],getattr(getattr(n,'image',None),'name',None)) for n in nt.nodes],[(l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier) for l in nt.links]) if nt else None
  return ('material',h((ob.use_nodes,tuple(ob.diffuse_color),graph,dict(ob.items()))))
 raise ValueError('Unsupported weak-native dependency:'+ob.name)
copied=[]
for name in ('images','materials','meshes','armatures'):
 coll=getattr(b.data,name)
 for prior in list(coll):
  if not prior.library_weak_reference:continue
  signature=fp(prior);temp=prior.copy();label=prior.name
  assert not temp.library_weak_reference and fp(temp)==signature,(name,label,'payload changed on copy')
  prior.user_remap(temp);coll.remove(prior);temp.name=label
  copied.append({'name':label,'type':name,'signature':signature})
for im in list(b.data.images):
 if not im.packed_file:
  if im.source in ('FILE','SEQUENCE','MOVIE','TILED') and im.users:
   raise ValueError(f'Unpacked unexpected dependency: {im.name}')
  continue
 p=im.packed_file;raw=bytes(p.data);assert raw
 h=hashlib.sha256(raw).hexdigest();ext=Path(im.filepath).suffix
 if ext not in ('.jpg','.jpeg','.png','.webp','.tga','.bmp','.exr','.dds'):ext='.bin'
 q=d/(h+ext)
 if not q.exists():q.write_bytes(raw)
 rel=q.relative_to(root).as_posix();im.filepath='//'+rel;im.filepath_raw='//'+rel
 rows[rel]={'bytes':len(raw),'sha256':h}
S=b.context.scene
assert not b.data.libraries and not b.data.sounds and not b.data.movieclips and not b.data.texts
b.context.preferences.filepaths.save_version=0
dest=root/'native.blend';assert not dest.exists()
b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
paths=set(b.utils.blend_paths(absolute=True,packed=True))
bad=[p for p in paths if not Path(p).is_file() or not Path(p).is_relative_to(root)]
assert not bad, ('INPUT_DISALLOWED_OR_NONPORTABLE',bad)
for p in paths:
 dep=Path(p);rel=dep.relative_to(root).as_posix()
 if rel not in rows:rows[rel]={'bytes':dep.stat().st_size,'sha256':hashlib.sha256(dep.read_bytes()).hexdigest()}
(root/'private-texture-dependencies.json').write_text(json.dumps({
 'scope':'native render input only, never publish plaintext; protect with outbound recipient certificate on verified runner',
 'files':dict(sorted(rows.items())),'absolute_loaded_path_count':len(paths),'weak_id_paths_removed_after_equal_payload_check':copied
},indent=2)+'\n',encoding='utf-8')
print(f'Portable private native, {len(rows)} hash-bound packed dependencies; no render')
