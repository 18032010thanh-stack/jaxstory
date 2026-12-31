"""Extract approved Jax Family Redhead only; no render or episode set reuse.

Invocation: blender -b --disable-autoexec --python extract_redhead.py -- INPUT_C6 MISC_DIR GENERATED_FABRIC APPROVED_STAGE RELINK_SCRIPT OUTPUT_BLEND
Use the owner-authorized pinned donor and face files. Keep the packed output private.
"""
import ast, hashlib, json, runpy, sys
from pathlib import Path
import bpy as b
from mathutils import Vector as V

source, misc_dir, work, stage_py, relink_py, output = map(Path, sys.argv[sys.argv.index('--')+1:])
pins={
    'c6':'bddd6cf7a2a739fd7d14a2920cca8d73e284af033abcaa3d68deda1f8a25531d',
}
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(source)==pins['c6'], 'C6 immutable donor bytes do not match'
assert misc_dir.is_dir() and work.is_dir()
assert output.resolve()!=source.resolve() and not output.exists()
b.ops.wm.open_mainfile(filepath=str(source.resolve()),use_scripts=False)
S=b.context.scene
root=b.data.objects['Redhead']
assert root.get('cast_id')=='TCH-REDHEAD'
assert root.get('base_donor_sha256')=='ad3208ce41c21d042b13e917b6f7557e339c2986d89a0075d32d0b59f5cf6edf'
assert root.get('immutable_look_sha256')=='e746369df2286098d4d48a17bb28948dd803257b1d404d13b0479870e87d8bdb'
keep={root,*root.children_recursive}
assert len(keep)==15
old_world={o.name:tuple(tuple(row) for row in o.matrix_basis) for o in keep if o!=root}
for o in list(b.data.objects):
    if o not in keep: b.data.objects.remove(o,do_unlink=True)
# Drop non-Redhead datablocks; preserve protected resolved images within this private file only.
b.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
old_img=b.data.objects['Redhead | Head'].active_material.node_tree.nodes.active.image
assert old_img.get('authorized_misc_id')==18
faces=runpy.run_path(str(relink_py.resolve()))['restore'](misc_dir.resolve())
assert ('Redhead Misc 18',18) in faces
assert len(faces)==1

# Use the actual upstream approved costume & art functions, never its scene assembly/recast.
def hide_group(name):
    o=b.data.objects.get(name)
    if o:
        for item in (o,*o.children_recursive): item.hide_render=True
raw=stage_py.read_bytes()
tree=ast.parse(raw)
selected=[]
for n in tree.body:
    if isinstance(n,ast.FunctionDef) and n.name in {'dress','interior'}: selected.append(n)
    if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='order': selected.append(n)
assert len(selected)==3
exec(compile(ast.Module(body=selected,type_ignores=[]),str(stage_py),'exec'))
dress();interior()
rear_shader=runpy.run_path(str(Path(__file__).resolve().with_name('rear_wardrobe_redhead.py')))
guard_parts=[o for o in keep if o.type=='MESH']
def geometry_signature(o):
    data=o.data
    groups=[[list(v.co) for v in data.vertices],
            [list(p.vertices) for p in data.polygons],
            [[list(q.uv) for q in uv.data] for uv in data.uv_layers]]
    return hashlib.sha256(json.dumps(groups,separators=(',',':')).encode()).hexdigest()
geometry_before={o.name:geometry_signature(o) for o in guard_parts}
original_front_before={i.name:sha(Path(b.path.abspath(i.filepath))) for i in b.data.images if i.filepath and Path(i.filepath).name in ('11-body.png','11-arm.png','11-L.png','11-R.png')}
assert len(original_front_before)==4
rear_shader_evidence=rear_shader['amend'](work)
original_front_after={i.name:sha(Path(b.path.abspath(i.filepath))) for i in b.data.images if i.filepath and Path(i.filepath).name in ('11-body.png','11-arm.png','11-L.png','11-R.png')}
assert original_front_before==original_front_after
assert geometry_before=={o.name:geometry_signature(o) for o in guard_parts}
assert all(old_world[o.name]==tuple(tuple(row) for row in o.matrix_basis) for o in keep if o!=root)
for part,fx in [('Torso','body'),('Left Arm','arm'),('Right Arm','arm'),('Left Leg','L'),('Right Leg','R')]:
    ob=b.data.objects['Redhead | '+part]
    m=ob.active_material
    assert m['fabric']==f'11-{fx}.png'
    tx=[n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image and n.image.filepath.endswith(f'11-{fx}.png')]
    assert len(tx)==1
root['family_actor_id']='Redhead'
root['family_role']='OLDER_BROTHER_MAIN'
root['family_approved_wardrobe']='astra/pa10/fabric.py index 11 — red-black patterned jacket, black inner, star necklace, jeans'
root['family_identity_upstream_sha256']=root['immutable_look_sha256']
root['family_outfit_source_sha256']=sha(stage_py)
root['family_source_pack_sha256']=sha(source)
S.name='Jax Family — Redhead cast donor only'
S['production_role']='donor only; not a scene/environment; native geometry not rendered in this preparation'
b.context.view_layer.update()
b.context.preferences.filepaths.save_version=0
b.ops.file.pack_all()
b.ops.wm.save_as_mainfile(filepath=str(output.resolve()),compress=True)
r={
 'base':'18032010thanh-stack/jaxstory@b4cb036572b96b840bb7bb04b553ddd0688717d7',
 'canonical_face_pin':'80a4d152e7f34c38513b5b0d8279552b41dc468f',
 'role':'Redhead', 'cast_id':'TCH-REDHEAD', 'legacy_c6_identity':root['immutable_look_sha256'],
 'source_pack_sha256':sha(source),'approved_stage_sha256':sha(stage_py),'donor_sha256':sha(output),
 'objects':sorted(o.name for o in keep),
 'parts':old_world,
 'rear_shader_only':rear_shader_evidence,
 'original_front_unchanged_sha256':original_front_before,
 'unchanged_geometry_uv_sha256':geometry_before,
 'misc':faces,
 'fabric_sha256':{f.name:sha(f) for f in sorted(work.glob('11-*.png'))},
 'privacy':'Packed donor contains restored original identity face; authorized use only, never upload raw/packed donor, no environment loaded or rendered.',
}
output.with_suffix('.inventory.json').write_text(json.dumps(r,indent=2)+'\n')
