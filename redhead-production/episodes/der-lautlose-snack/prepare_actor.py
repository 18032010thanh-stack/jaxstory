"""Blender donor preparation only. Run from repository root."""
import bpy as b, sys, runpy, hashlib, json
from pathlib import Path
out=Path(sys.argv[-1]).resolve()
work=Path(sys.argv[-1])
root=b.data.objects['Redhead']
def check(ok,msg):
    if not ok: raise ValueError(msg)
def digest(data): return hashlib.sha256(data).hexdigest()
def parts():
    for k in ['Torso','Left Arm','Right Arm','Left Leg','Right Leg']:
        part='body' if k=='Torso' else 'arm' if 'Arm' in k else k[0]
        yield b.data.objects['Redhead | '+k],work/f'11-{part}.png'
def signature():
    return {o.name:[o.parent.name,len(o.data.vertices),digest(str([tuple(v.co) for v in o.data.vertices]).encode())] for o in root.children_recursive if o.type=='MESH'}
if sys.argv[-2]=='build':
    check(digest(Path(b.data.filepath).read_bytes())=='bddd6cf7a2a739fd7d14a2920cca8d73e284af033abcaa3d68deda1f8a25531d','Wrong C6')
    runpy.run_path('production-assets/source/teacher/scripts/relink_project_misc.py')['restore'](next(work.rglob('Misc')))
    keep={root,*root.children_recursive}
    for o in list(b.data.objects):
        if o not in keep:b.data.objects.remove(o,do_unlink=True)
    root.location=(0,0,0)
    for o,path in parts():
        for slot in o.material_slots:
            m=slot.material.copy();slot.link='OBJECT';slot.material=m
            t=m.node_tree;link=t.links.new
            def node(name):return t.nodes.new('ShaderNode'+name)
            target=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color']
            tex=node('TexImage');tex.image=b.data.images.load(str(path),check_existing=True);tex.extension='EXTEND'
            split=node('SeparateXYZ');uv=node('CombineXYZ')
            link(node('TexCoord').outputs['Generated'],split.inputs[0])
            for a,c in [('X','X'),('Z','Y')]:link(split.outputs[a],uv.inputs[c])
            link(uv.outputs[0],tex.inputs[0]);color=tex.outputs[0]
            if 'Arm' in o.name:
                mask=node('Math');mask.operation='GREATER_THAN';mask.inputs[1].default_value=.15
                link(split.outputs['Z'],mask.inputs[0]);mix=node('MixRGB')
                link(mask.outputs[0],mix.inputs[0]);link(target.links[0].from_socket,mix.inputs[1]);link(color,mix.inputs[2]);color=mix.outputs[0]
            link(color,target)
    b.data.orphans_purge(do_recursive=True)
    b.ops.file.pack_all()
    check(signature()==json.loads(Path('redhead-production/redhead-lock.json').read_text())['mesh'],'Actor geometry mismatch')
    b.context.preferences.filepaths.save_version=0
    b.ops.wm.save_as_mainfile(filepath=str(out/'Redhead.blend'),compress=True)
else:
    check(root.get('cast_id')=='TCH-REDHEAD','ID')
    check(all(not o.hide_render for o in [root,*root.children_recursive]), 'Hidden actor component')
    check('Redhead hair' in signature() and signature()==json.loads(Path('redhead-production/redhead-lock.json').read_text())['mesh'],'Hair or geometry')
    for o,path in parts():
        check(len(o.material_slots)>0,'No clothing')
        for slot in o.material_slots:
            nodes=slot.material.node_tree.nodes
            n=next(n for n in nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].links[0].from_node
            if 'Arm' in o.name:n=n.inputs[2].links[0].from_node
            check(n.type=='TEX_IMAGE' and n.image.packed_file and digest(n.image.packed_file.data)==digest(path.read_bytes()),o.name)
    check(all(i.packed_file for i in b.data.images if i.users and i.source=='FILE'),'External image')
    print('ACTOR_DATA_PASS',signature().keys())
