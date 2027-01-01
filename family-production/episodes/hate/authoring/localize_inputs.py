from pathlib import Path
import bpy as b,sys,shutil,hashlib,json
import os
P=Path(os.environ['FAMILY_EPISODE_WORK']).resolve()/'S01';store=P/'deps';store.mkdir(exist_ok=True)
needed={};links=[]
for prop in b.data.bl_rna.properties:
 try:
  col=getattr(b.data,prop.identifier)
  if prop.type!='COLLECTION':continue
  for item in col:
   wk=getattr(item,'library_weak_reference',None)
   if wk:
    raw=wk.filepath
    if raw:links.append((item.name,raw,[x.identifier+':'+str(x.is_readonly) for x in wk.bl_rna.properties]))
 except Exception as e:pass
print('WEAK',links[:2]);print('libraries',[(i.name,i.filepath) for i in b.data.libraries]);print('bpy paths', [i for i in dir(b.utils) if 'path' in i])
for img in b.data.images:
 if img.packed_file:
  fat=bytes(img.packed_file.data); name=hashlib.sha256(fat).hexdigest()+'.png';(store/name).write_bytes(fat);img.filepath='//deps/'+name
  for ip in img.packed_files:ip.filepath='//deps/'+name
  needed[name]=len(fat)
for prop in b.data.bl_rna.properties:
 try:
  col=getattr(b.data,prop.identifier)
  if prop.type!='COLLECTION':continue
  for item in col:
   wk=getattr(item,'library_weak_reference',None)
   if wk and wk.filepath:
    src=Path(b.path.abspath(wk.filepath)); name=src.name; dest=store/name
    if not dest.exists():shutil.copy2(src,dest)
    assert src.resolve()==dest.resolve(),(src,dest);needed[name]=dest.stat().st_size
 except AttributeError:pass
print('LEFT',set(b.utils.blend_paths(absolute=True,packed=True)),flush=True)
js=json.loads((P/'spec.json').read_text());js['dependencies']=sorted(set(js.get('dependencies',[]))|{'deps/'+n for n in needed});(P/'spec.json').write_text(json.dumps(js,indent=1));b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(P/'native.blend'),compress=True,relative_remap=False)
