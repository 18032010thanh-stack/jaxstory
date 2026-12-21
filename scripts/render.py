"""Blender entry point. Check scene locally or render on Actions."""
from pathlib import Path
import os
import sys
import time
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scene import calibration
from encode import check_mix

mode = sys.argv[sys.argv.index("--") + 1]
if mode not in ("check", "smoke", "phone", "silent", "preview", "final"):
    raise ValueError(mode)
if mode in ("check", "smoke"):
    scene = calibration()
elif mode == "phone":
    from phone import phone_scene, verify
    scene = phone_scene()
    verify(scene)
else:
    scene = bpy.context.scene
    if scene.frame_start != 1 or not 2 <= scene.frame_end <= 1800:
        raise ValueError("Use frames 1..N with N in 2..1800")
    if mode != "silent":
        check_mix("public/mix.wav", scene.frame_end)
    if scene.render.fps != 30 or scene.render.fps_base != 1:
        raise ValueError("Author at 30 fps")
    if scene.sequence_editor or scene.library or bpy.data.libraries:
        raise ValueError("Use a self-contained 3D shot")
    for img in bpy.data.images:
        if img.source in ("FILE", "MOVIE", "SEQUENCE") and not img.packed_file:
            raise ValueError("Unpacked image: " + img.name)
if not scene.camera:
    raise ValueError("Camera missing")
w, samples = {"check": (270, 2), "smoke": (270, 8), "phone": (540, 8), "silent": (540, 8), "preview": (540, 8), "final": (1080, 24)}[mode]
r = scene.render
r.engine = "CYCLES"
scene.cycles.device, scene.cycles.samples = "CPU", samples
scene.cycles.use_denoising = False
if mode == "phone":
    scene.cycles.pixel_filter_type = "BOX"
    scene.cycles.use_adaptive_sampling = False
r.resolution_x, r.resolution_y, r.resolution_percentage = w, w * 16 // 9, 100
r.pixel_aspect_x = r.pixel_aspect_y = 1
r.fps, r.fps_base, scene.frame_step = 30, 1, 1
r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGB"
r.use_border = r.use_multiview = False
r.use_file_extension = True
if mode == "check":
    scene.frame_set(1)
    start = bpy.data.objects["Meter"].scale.x
    scene.frame_set(30)
    assert bpy.data.objects["Meter"].scale.x > start + 4
    print("PASS: animated calibration scene. No frames rendered.")
else:
    if os.environ.get("GITHUB_ACTIONS") != "true":
        raise RuntimeError("Render only in GitHub Actions")
    frames = Path("out/frames").resolve()
    frames.mkdir(parents=True)
    r.use_persistent_data = True
    for f in range(1, scene.frame_end + 1):
        path = frames / f"{f:04d}.png"
        # Only copy proven still holds of the locked UI test.
        if mode == "phone" and (2 <= f <= 36 or 54 <= f <= 60 or 104 <= f <= 144):
            import shutil
            shutil.copyfile(frames / f"{f-1:04d}.png", path)
            continue
        r.filepath = str(path)
        scene.frame_set(f)
        start = time.monotonic()
        if "FINISHED" not in bpy.ops.render.render(write_still=True):
            raise RuntimeError(f"Render failed at {f}")
        print(f"FRAME {f}: {time.monotonic()-start:.3f}s {path.stat().st_size} bytes", flush=True)
    (frames.parent / "count").write_text(str(scene.frame_end))
