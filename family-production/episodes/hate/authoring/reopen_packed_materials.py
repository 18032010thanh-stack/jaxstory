"""Reopen the actual stage. No rendering or pixel data is emitted."""
import bpy as b,hashlib,json
from pathlib import Path
p=Path(b.data.filepath).resolve(); dep=(p.parent/'deps').resolve();ref={'Redhead | Head': {'Redhead Misc 18': ('e41f18417d7cd67c4c33e277101c731bb227d056449675df957d6cc73e11be65', [384, 384])}, 'Redhead | Torso': {'redhead_torso.png': ('81b63f2a624ca7d648c989ac053e678770b5d5f231739f05b65fa58942118cc1', [960, 640]), '11-body.png': ('a31b0275f370f6fed4d1c365809fc992a3dfe66636d890c7e99133f93be5ba6a', [512, 512])}, 'Redhead | Left Arm': {'redhead_arm.png': ('539be02d091d1604f6b7ba4626a7ac47c1d34d7fa38f59c271754d5a570ec7b0', [960, 640]), '11-arm.png': ('80f6b47fccf733e19939b10628f3e41ed70bcf53b8f447c5be9828e4484c8625', [512, 512])}, 'Redhead | Right Arm': {'redhead_arm.png': ('539be02d091d1604f6b7ba4626a7ac47c1d34d7fa38f59c271754d5a570ec7b0', [960, 640]), '11-arm.png': ('80f6b47fccf733e19939b10628f3e41ed70bcf53b8f447c5be9828e4484c8625', [512, 512])}, 'Redhead | Left Leg': {'redhead_leg.png': ('e35e0c290d3368774ed61a38a67b08870d0a99dd50458e7c6ad254596329c406', [960, 640]), '11-L.png': ('e79d508720398fc2cc337103f2d60f28b98f1f9f85d0f3d0e248ea5e86f7fafb', [512, 512])}, 'Redhead | Right Leg': {'redhead_leg.png': ('e35e0c290d3368774ed61a38a67b08870d0a99dd50458e7c6ad254596329c406', [960, 640]), '11-R.png': ('e1e57ee37d80cea6419d193c8c0fe8be0166841f43aaf851d63f5ee00a05d2dd', [512, 512])}};out={}
def live(node,material):
 seen=set(); frontier=[node]
 while frontier:
  n=frontier.pop()
  if n.as_pointer() in seen:continue
  seen.add(n.as_pointer())
  if n.type=='OUTPUT_MATERIAL' and n.is_active_output:return True
  frontier.extend(l.to_node for l in material.node_tree.links if l.from_node==n and l.is_valid)
 return False
for name,wanted in ref.items():
 o=b.context.scene.objects[name];found={}
 for sl in o.material_slots:
  m=sl.material
  if not m or not m.use_nodes:continue
  for node in m.node_tree.nodes:
   if node.type!='TEX_IMAGE' or not node.image:continue
   im=node.image;tag=im.name;assert tag in wanted,(name,tag)
   pck=im.packed_file;assert pck and len(pck.data)>0,(name,tag,'not packed')
   digest=hashlib.sha256(bytes(pck.data)).hexdigest(); dims=list(im.size); assert (digest,dims)==wanted[tag],(name,tag,'native texture changed')
   dst=Path(b.path.abspath(im.filepath)).resolve();assert dst.parent==dep and dst.name==digest+'.png' and hashlib.sha256(dst.read_bytes()).hexdigest()==digest,(name,tag,'nonportable')
   connected=live(node,m)
   expected_connected=tag not in {'redhead_torso.png','redhead_leg.png'}
   polygon_count=sum(o.material_slots[poly.material_index].material==m for poly in o.data.polygons)
   assert connected==expected_connected and polygon_count>0,(name,tag,connected,expected_connected,polygon_count)
   # Canonical fabric over body and legs replaces those two base images; arms blend the base + overlay.
   found[tag]={'sha256':digest,'dimensions':dims,'actual_nonempty_packed':True,'reaches_active_material_output':connected,'actual_slot_polygons':polygon_count,'verified_external_hash_match':True}
 assert set(found)==set(wanted),(name,sorted(found),sorted(wanted))
 out[name]=found
receipt={'scope':'Actual native reopen, packed textures and relative copies. Not a visual or rendering approval.','native_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'objects':out}
(p.parent/'packed-redhead-reopen.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
print('Fresh stage: 6 authentic Redhead mesh regions, 11 actual material/packed image edges, source hashes and relative dependencies verified.')
