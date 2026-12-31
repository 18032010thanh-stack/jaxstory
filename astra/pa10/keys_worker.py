"""V1 job adapter for the ten authorized native cut keys."""
import sys,json,bpy,hashlib
from pathlib import Path

args=sys.argv[sys.argv.index("--")+1:]
root=Path(args[0]).resolve().parent
job=json.loads(Path(args[0]).read_text())
spec=job['spec']
stage=Path(args[1])
groups=json.loads(args[2])
cuts=json.loads((root/'cuts.json').read_text())
assert groups==[[k,k] for _,k,_,_ in cuts]
for start,k,stem,tag in cuts:
    name=f'key-{k}.blend'
    path=root/name
    assert hashlib.sha256(path.read_bytes()).hexdigest()==job['files'][name]
    bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False)
    scene=bpy.context.scene
    assert scene['review_key']==k and scene['review_pose']==stem
    assert json.loads(scene['cut_map'])==cuts and scene.camera is not None
    assert not bpy.data.libraries
    for obj in scene.objects:
        if obj.hide_render: continue
        for slot in obj.material_slots:
            mat=slot.material
            if mat and mat.use_nodes:
                for node in mat.node_tree.nodes:
                    if node.type=='TEX_IMAGE' and node.image and node.image.source=='FILE':
                        assert node.image.packed_file, 'Unpacked visible image'
    r=scene.render
    assert [r.resolution_x,r.resolution_y]==spec['resolution'] and r.resolution_percentage==100
    assert r.engine==spec['engine'] and r.fps==30 and r.fps_base==1
    assert not (r.use_border or r.use_multiview or r.use_sequencer)
    frame=spec['blender_first_frame']+k-spec['output_ordinals'][0]
    assert scene.frame_start<=frame<=scene.frame_end
    scene.frame_set(frame)
    r.image_settings.file_format='PNG'
    r.image_settings.color_mode='RGB'
    r.image_settings.color_depth='8'
    r.image_settings.compression=40
    r.use_file_extension=True
    out=stage/f'{k:08d}-{k:08d}'
    out.mkdir()
    dst=out/f'render_{k:08d}.png'
    r.filepath=str(dst)
    bpy.ops.render.render(write_still=True)
    assert dst.is_file() and dst.stat().st_size
    print('V1_ACTUAL_FRAME',k,frame,dst.stat().st_size,flush=True)
