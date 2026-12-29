"""Use the supplied FacePanel's Misc channel and UV scale on R6 heads."""
from pathlib import Path
import sys
import json
import math
import bpy as b
import numpy as np

root = Path(__file__).resolve().parents[2]
# Absolute frame, Misc sequence number. Step changes only, never interpolate.
tracks = {
    'Dad': [(0,121),(4,98),(12,39),(16,26),(22,102),(27,20),
            (47,16),(49,39),(77,39),(80,116),(88,116)],
    'Jax': [(0,99),(3,1),(6,113),(9,1),(12,113),(15,23),(16,102),
            (26,20),(30,98),(47,52),(65,20),(77,52),(83,23)],
    'Brother': [(0,99),(6,98),(13,99),(18,25),(20,26),(26,52),(47,52),(77,23)],
    'Mom': [(0,8),(30,8),(33,95),(39,8),(46,24),(65,17),(68,14),(72,16)],
    'Baby': [(0,47),(30,99),(65,23)]
}


def extract():
    from discovery import discover_scene_channels
    from manifest import build_sequence_manifest, resolve_sequence_file
    rig = b.data.objects['FacePanel']
    expected = json.loads((root/'handoff/face/channels.json').read_text())
    assert len(expected) == 9
    row = next(r for r in expected if r['channel_id'] == 'misc_fx')
    ch = next(c for c in discover_scene_channels(b.context.scene, rig)
              if c.channel_id == row['channel_id'])
    assert ch.status == 'READY' and ch.object_name == row['object_name']
    obj = b.data.objects[ch.object_name]
    assert obj.parent_bone == 'DEF_Face'
    node = b.data.materials[ch.material_name].node_tree.nodes[ch.image_node_name]
    path = Path(b.path.abspath(node.image.filepath))
    assert path.parent.name == 'Misc' and node.image.filepath == row['path']
    seq = build_sequence_manifest(path)
    assert len(seq) == row['files']
    uv = obj.data.uv_layers.active.data
    # FacePanel faces +Y. R6 faces -Y. Measure the original UV projection
    # at the middle two rows, avoiding the rounded crown and chin.
    samples = [(obj.matrix_world @ obj.data.vertices[l.vertex_index].co, uv[l.index].uv)
               for l in obj.data.loops if abs(uv[l.index].uv.y-.5) < .27]
    def slope(i, j):
        return (max(v[j] for p,v in samples)-min(v[j] for p,v in samples))/(
                max(p[i] for p,v in samples)-min(p[i] for p,v in samples))
    urls = {i:str(path.with_name(f'texture.{resolve_sequence_file(seq,i):04d}.png'))
            for track in tracks.values() for _,i in track}
    return slope(0,0), slope(2,1), urls


def open_panel(folder):
    folder = Path(folder).resolve()
    sys.path.insert(0,str(next(folder.glob('rbx-*/faceanim_exporter'))))
    b.ops.wm.open_mainfile(filepath=str(next(folder.glob('R*/R*/*.blend'))),use_scripts=False)
    return extract()


def attach(panel):
    sx, sz, urls = panel
    # Only clear the V1 overlays in the unsaved study scene, preserving hair.
    for ob in list(b.context.scene.objects):
        if ob.parent_bone == 'Head' and ob.animation_data and any(
                d.data_path == 'hide_render' for d in ob.animation_data.drivers):
            b.data.objects.remove(ob, do_unlink=True)
    nodes, layers, cache = {}, {}, {}
    for role in tracks:
        head = b.data.objects['R6 | Head' if role=='Dad' else role+' | Head']
        if role != 'Dad':
            anchor = next(o for o in head.parent.children if o.name.startswith('Face'))
            for ob in anchor.children:
                if ob.name != role+' hair':
                    ob.hide_render = True
        data = head.data
        uv = data.uv_layers.active or data.uv_layers.new()
        for poly in data.polygons:
            for i in poly.loop_indices:
                x,y,z = data.vertices[data.loops[i].vertex_index].co
                uv.data[i].uv = (.5+sx*x*.92, .5+sz*(z+.085)*.91) if poly.center.y < -.22 else (.001,.001)
        mat = head.active_material.copy()
        head.active_material = mat
        nt = mat.node_tree
        node = nt.nodes.new('ShaderNodeTexImage')
        node.extension = 'EXTEND'
        nt.nodes.active = node
        nt.links.new(node.outputs[0],nt.nodes['Principled BSDF'].inputs[0])
        nodes[role] = node, np.array(mat.diffuse_color[:3], dtype=np.float32)

    def change(f):
        for role, track in tracks.items():
            index = next(i for start,i in reversed(track) if start<=f)
            node, skin = nodes[role]
            key = (role,index)
            if key not in cache:
                if index not in layers:
                    src = b.data.images.load(urls[index])
                    src.scale(384,384)
                    pixels = np.empty(384*384*4, dtype=np.float32)
                    src.pixels.foreach_get(pixels)
                    layers[index] = pixels.reshape((-1,4))
                    b.data.images.remove(src)
                rgba = layers[index].copy()
                a = rgba[:,3:4]
                rgba[:,:3] = rgba[:,:3]*a + skin*(1-a)
                rgba[:,3] = 1
                im = b.data.images.new(f'{role} Misc {index}',384,384,float_buffer=True)
                im.pixels.foreach_set(rgba.ravel())
                im.update()
                cache[key] = im
            node.image = cache[key]
    return change
