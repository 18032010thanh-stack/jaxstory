"""Synthetic test-only object; no episode data, meshes, textures or music."""
import bpy, sys
from mathutils import Vector
from pathlib import Path

path=Path(sys.argv[sys.argv.index("--")+1]).resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine="BLENDER_WORKBENCH"
s.render.resolution_x=96
s.render.resolution_y=160
s.render.resolution_percentage=100
s.render.fps=30; s.render.fps_base=1.
s.frame_start=1; s.frame_end=8
s.display.shading.color_type="MATERIAL"
s.display.render_aa="FXAA"
bpy.ops.mesh.primitive_cube_add(size=1)
cube=bpy.context.object
mat=bpy.data.materials.new("Synthetic-orange")
mat.diffuse_color=(0.9,0.28,0.07,1)
cube.data.materials.append(mat)
for i in range(1,9):
    cube.location.x=-0.75+i*0.18
    cube.rotation_euler.z=i*.11
    cube.keyframe_insert(data_path="location",frame=i)
    cube.keyframe_insert(data_path="rotation_euler",frame=i)
bpy.ops.object.camera_add(location=(3,-6,3))
cam=bpy.context.object
cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat("-Z","Y").to_euler()
cam.data.type="ORTHO"; cam.data.ortho_scale=4
s.camera=cam
bpy.ops.wm.save_as_mainfile(filepath=str(path))
