"""Read-only Blender inventory. Pass unpacked exporter root after --."""
import bpy,sys,json
from pathlib import Path
sys.path.insert(0,str(Path(sys.argv[sys.argv.index('--')+1])/'faceanim_exporter'))
from discovery import discover_scene_channels
from manifest import build_sequence_manifest
rig=bpy.data.objects['FacePanel']
rows=[]
for ch in discover_scene_channels(bpy.context.scene,rig):
    row=vars(ch).copy()
    if ch.status=='READY':
        image=bpy.data.materials[ch.material_name].node_tree.nodes[ch.image_node_name].image
        row['path']=image.filepath
        try:
            row['files']=len(build_sequence_manifest(bpy.path.abspath(image.filepath)))
        except ValueError as e:
            row['error']=str(e)
    rows.append(row)
Path(__file__).with_name('channels.json').write_text(json.dumps(rows,indent=2)+'\n')
