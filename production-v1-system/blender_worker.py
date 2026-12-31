"""Internal Blender entry point. Normalizes output encoding, not authored animation."""
import bpy, json, os, sys
from pathlib import Path

args=sys.argv[sys.argv.index("--")+1:]
job= json.loads(Path(args[0]).read_text())
stage=Path(args[1]); groups=json.loads(args[2]); spec=job["spec"]
scene=bpy.context.scene
r=scene.render
root=Path(args[0]).resolve().parent
allowed={(root/name).resolve() for name in job["files"]}
for reference in bpy.utils.blend_paths(absolute=True,packed=True):
    linked=Path(reference).resolve()
    if linked not in allowed or not linked.is_file():
        raise ValueError("unlocked/unavailable unpacked Blender dependency; pack or declare exact relative file")
if (r.engine != spec["engine"] or [r.resolution_x,r.resolution_y]!=spec["resolution"]
    or r.resolution_percentage != 100 or r.fps!=30 or r.fps_base!=1 or scene.camera is None
    or r.use_border or r.use_multiview or r.use_sequencer and scene.sequence_editor is not None and len(scene.sequence_editor.sequences_all)>0):
    raise ValueError("actual loaded engine, clock, resolution, camera or output mode conflicts with lock")
r.image_settings.file_format="PNG"
r.image_settings.color_mode="RGB"
r.image_settings.color_depth="8"
r.image_settings.compression=60
r.use_file_extension=True
for a,b in groups:
    out=stage/f"{a:08d}-{b:08d}"
    out.mkdir()
    for n in range(a,b+1):
        frame=spec["blender_first_frame"]+n-spec["output_ordinals"][0]
        if not scene.frame_start <= frame <= scene.frame_end:
            raise ValueError(f"authored frame absent: {frame}")
        scene.frame_set(frame)
        dst=out/f"render_{n:08d}.png"
        r.filepath=str(dst)
        bpy.ops.render.render(write_still=True)
        if not dst.is_file() or dst.stat().st_size==0:
            raise ValueError(f"render missing: {dst.name}")
        print("V1_ACTUAL_FRAME",n,frame,dst.stat().st_size,flush=True)
