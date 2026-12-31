import bpy as b,pathlib,hashlib,json,os
J=pathlib.Path(b.data.filepath).parent; packed=J/'packed';packed.mkdir(exist_ok=True);deps=[]
for im in b.data.images:
 if im.packed_file:
  raw=bytes(im.packed_file.data);h=hashlib.sha256(raw).hexdigest()
  rel='packed/'+h+('.png' if raw[:4]==b'\x89PNG' else '.dat')
  (J/rel).write_bytes(raw);im.filepath='//'+rel
  for pf in im.packed_files:
   try:pf.filepath='//'+rel
   except (AttributeError,RuntimeError):pass
  deps.append(rel)
for p in (J/'donors').glob('*.blend'):deps.append(p.relative_to(J).as_posix())
b.context.preferences.filepaths.save_version=0
b.ops.file.make_paths_relative()
b.ops.wm.save_as_mainfile(filepath=str(J/'native.blend'),compress=True)
sp=json.loads((J/'spec.json').read_text());sp['dependencies']=sorted(set(sp['dependencies'])|set(deps));(J/'spec.json').write_text(json.dumps(sp,indent=2))
print('actual deps',len(deps),len(set(deps)))
