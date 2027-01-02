"""Audit a reopened Blender scene. Rasterisation requires a matching receipt on Actions."""
from pathlib import Path
import json
import math
import os
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plan import LIMITS, need, prepare, sha  # noqa: E402


def world(scene, object_name, anchor, graph):
    obj = scene.objects.get(object_name)
    need(obj is not None, f'Missing evaluated scene object: {object_name}')
    return obj.evaluated_get(graph).matrix_world @ Vector(anchor)


def range_of(probe, count):
    first, end = probe['frames']
    need(type(first) is int and type(end) is int and 0 <= first < end <= count, 'Invalid probe scope')
    return first, end


def evaluate(scene, probes, motions, count):
    starts = []
    for probe in probes:
        first, end = range_of(probe, count)
        need(probe['kind'] in {'visible', 'plant', 'contact'}, 'Unknown native probe')
        starts.append((probe, first, end))
    walks = [m for m in motions if m['file'] in {'003-crouch-walk.blend','025-run.blend','030-walk.blend','031-walk-2.blend'} or m.get('gait')]
    for motion in walks:
        feet = {p['foot'] for p in probes if p['kind']=='plant' and p.get('actor')==motion['actor']}
        need(feet == {'left','right'}, f"{motion['actor']}: record separate evaluated left/right support checks")
    results = {}
    origin = {}
    for frame in range(count):
        scene.frame_set(scene.frame_start+frame)
        graph = bpy.context.evaluated_depsgraph_get()
        camera = scene.camera
        need(camera is not None and camera.type=='CAMERA', f'Frame {frame}: camera missing')
        cam = camera.evaluated_get(graph)
        need(all(math.isfinite(x) for row in cam.matrix_world for x in row), f'Frame {frame}: invalid camera matrix')
        for i, (probe, first, end) in enumerate(starts):
            if not first <= frame < end:
                continue
            p = world(scene, probe['object'], probe.get('point',[0,0,0]), graph)
            kind = probe['kind']
            tol = float(probe.get('tolerance', .04))
            need(0 < tol <= .25, 'Contact tolerance must be bounded in scene units')
            if kind == 'visible':
                margin = float(probe.get('margin', .05))
                need(0 <= margin < .4, 'Invalid camera margin')
                x,y,z = world_to_camera_view(scene, cam, p)
                need(z > cam.data.clip_start and margin <= x <= 1-margin and margin <= y <= 1-margin,
                     f'Frame {frame}: {probe["object"]} leaves safe composition')
                if probe.get('allow_hits') is not None and cam.data.type == 'PERSP':
                    eye = cam.matrix_world.translation
                    ray = p-eye
                    hit, _, _, _, obj, _ = scene.ray_cast(graph, eye, ray.normalized(), distance=max(.001, ray.length-.01))
                    need(not hit or obj.name in probe['allow_hits'], f'Frame {frame}: {probe["object"]} occluded by {obj.name if hit else ""}')
                error = 0.
            elif kind == 'plant':
                support = scene.objects.get(probe['support'])
                need(support is not None and support.type == 'MESH', 'Plant requires a real support mesh')
                evaluated = support.evaluated_get(graph)
                matrix = evaluated.matrix_world
                inverse = matrix.inverted()
                q = inverse @ p
                origin.setdefault(i,q.copy())
                error = ((matrix @ q)-(matrix @ origin[i])).length
                above = inverse @ (p+Vector((0,0,tol+.02)))
                below = inverse @ (p-Vector((0,0,tol)))
                ray = below-above
                hit, point, _, _ = evaluated.ray_cast(above,ray.normalized(),distance=ray.length)
                need(hit and abs((matrix @ point).z-p.z)<=tol,
                     f'Frame {frame}: {probe["object"]} not on declared support')
            else:
                target = world(scene, probe['target'], probe.get('target_point',[0,0,0]), graph)
                error = (p-target).length
            need(error <= tol, f'Frame {frame}: {kind} error {error:.4f} on {probe["object"]}')
            row = results.setdefault(i,{'kind':kind,'object':probe['object'],'samples':0,'max_error':0.})
            row['samples'] += 1
            row['max_error'] = max(row['max_error'],float(error))
    return list(results.values())


def main():
    mode, plan_file, scene_id, native_root, profile, output = sys.argv[sys.argv.index('--')+1:]
    need(mode in {'audit','check','render'}, 'Unknown operation')
    need(mode=='audit' or os.environ.get('GITHUB_ACTIONS')=='true','Use the authorized GitHub Actions runner')
    need(bpy.app.version[:3]==(5,1,2),'Pinned Blender 5.1.2 required')
    plan_file, output = Path(plan_file).resolve(), Path(output).resolve()
    receipt = output/('local-qa.json' if mode=='audit' else 'native-qa.json')
    if mode!='render' and receipt.is_file():
        receipt.unlink()
    plan, spec, path = prepare(plan_file, scene_id, Path(native_root), profile)
    need(Path(bpy.data.filepath).resolve() == path, 'Opened scene and pinned input differ')
    scene = bpy.context.scene
    if plan['id']=='der-lautlose-snack' and scene_id=='s01':
        need(spec.get('direction') and spec.get('environment'), 'S01 needs direction and set evidence')
        from direction import validate_audio
        validate_audio(plan, Path(native_root)/'Audio' if mode=='audit' else None)
        need(scene.get('home_sha256')==spec['environment']['sha256'], 'Wrong home')
    if scene.get('render_hold') or plan.get('render_hold'):
        if mode!='audit':
            from snack_preview import allow
            allow(plan,scene_id,profile)
        need('direction' in spec, 'Direction is mandatory for held scene')
    if plan['id']=='der-lautlose-snack' and scene_id=='s01' and profile=='preview':
        scene.cycles.samples=6
        scene.cycles.max_bounces=3
        scene.cycles.use_denoising=True
        scene.render.use_persistent_data=True
    count = spec['frames'][1] - spec['frames'][0]
    need((scene.frame_start,scene.frame_end,scene.frame_step)==(1,count,1), 'Native range must be local, 1-based and complete')
    need(scene.render.fps==30 and scene.render.fps_base==1., 'Incorrect scene frame clock')
    need(not bpy.data.libraries, 'Pack or append dependencies before production')
    for image in bpy.data.images:
        if image.users and image.source=='FILE':
            need(image.packed_file is not None, f'Unpacked texture {image.name}')
    w,h = LIMITS[profile]
    scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage = w,h,100
    output.mkdir(parents=True,exist_ok=True)
    identity = {'episode':plan['id'],'scene':scene_id,'plan_sha256':sha(plan_file),
                'native_sha256':sha(path),'profile':profile,'frames':count,'size':[w,h],
                'commit':os.environ.get('GITHUB_SHA','')}
    if mode in {'check','audit'}:
        results = evaluate(scene,spec['probes'],spec.get('motions',[]),count)
        detail={}
        if 'direction' in spec:
            from performance import audit
            detail=audit(scene,spec,bpy)
        if plan['id']=='der-lautlose-snack' and scene_id=='s01':
            from snack_preview import compare,check_scope
            check_scope(plan,scene_id,profile)
            compare(detail)
        status='LOCAL_PREFLIGHT_PASS' if mode=='audit' else 'NATIVE_PREFLIGHT_PASS'
        receipt.write_text(json.dumps({'status':status,'performance':detail,'input':identity,'probes':results,
                                       'visual_review':'pending'},indent=2)+'\n')
    else:
        need(mode == 'render' and receipt.is_file(), 'Render needs a prior preflight on the same runner')
        prior = json.loads(receipt.read_text())
        need(prior['status']=='NATIVE_PREFLIGHT_PASS' and prior['input']==identity, 'Preflight receipt is stale')
        frames=output/'frames'
        frames.mkdir(exist_ok=True)
        need(not list(frames.glob('*.png')), 'Refusing to mix distinct frame attempts')
        scene.render.image_settings.file_format='PNG'
        scene.render.image_settings.color_mode='RGB'
        scene.render.use_file_extension=True
        scene.render.film_transparent=False
        scene.render.filepath=str(frames)+'/'
        bpy.ops.render.render(animation=True)


if __name__ == '__main__':
    main()
