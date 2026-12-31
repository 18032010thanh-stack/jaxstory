#!/usr/bin/env python3
"""Actual synthetic loaded camera/world regression, no production rendering."""
import argparse,copy,json,shutil,subprocess,sys
from pathlib import Path
import cinematic_guard as c
import style_guard as style
from style_smoke_test import cli,obj,write,run,setup,ref
HERE=Path(__file__).resolve().parent
def fail(fn,expected):
    try:fn()
    except (ValueError,RuntimeError) as e:
        if expected not in str(e):raise
        return expected
    raise RuntimeError("unexpected accepted: "+expected)
def main(fixture,out):
    out.mkdir()
    for name in ("spec.json","source-clock.json","native.blend","inventory.json","cinematic.json","family-evidence.txt","assets.json"):
        shutil.copyfile(fixture/name,out/name)
    plan=obj(out/"cinematic.json")
    for seg in plan["segments"]:
        seg["continuous_path_limits"]={"max_step_world":0,"max_turn_degrees":0,"basis":"fixed fixture"}
    write(out/"cinematic.json",plan)
    spec=obj(out/"spec.json");clock=obj(out/"source-clock.json")
    cli("style-collect",out,out/"native-camera-good.json")
    snap=obj(out/"native-camera-good.json")
    deps=spec["dependencies"]
    check=lambda p=plan,s=snap:c.assess(out,spec,clock,p,s,deps)
    good=check()
    negatives=[]
    def variation(change,expected):
        a=copy.deepcopy(plan);change(a["segments"][0]);negatives.append(fail(lambda:check(a),expected))
    variation(lambda r:r.update(reason="dialogue_change"),"dialogue-only cuts")
    variation(lambda r:r.update(motion_expected=True),"stayed static")
    variation(lambda r:r.update(depth_context="exterior",minimum_distinct_art_hits=5),"sparse/empty actual camera depth")
    variation(lambda r:r.update(source_ordinals=[1,6]),"source ordinals not mapped")
    # Duplicate preset between actual same geometry at two named locations.
    reuse=copy.deepcopy(good);b=reuse["segments"][0];b.update(scene="scene-02",location_id="different-place")
    negatives.append(fail(lambda:c.review_episode([good,reuse]),"relabeling is not a new location"))
    b["set_reuse_reason"]="synthetic fixture explicit reuse";negatives.append(fail(lambda:c.review_episode([good,reuse]),"repeated actual camera preset"))
    b["view_reuse_reason"]="same viewpoint is a deliberate return in this fixture"
    assert c.review_episode([good,reuse])["possible_camera_preset_pairs"]
    # Test prebuilt environment relabeling as licensed furniture: actual set classification rejects.
    ledger=obj(out/"assets.json");inv=obj(out/"inventory.json")
    floor=ledger["assets"][inv["art"]["Floor"]["asset_id"]]
    floor["category"]="furniture";floor["method"]="self_build"
    negatives.append(fail(lambda:style.asset_checks(out,inv,ledger),"ready environment cannot be relabeled"))
    # Actual loaded native with bad camera path and a closed wall enclosing actual camera.
    edit=out/"edit-camera.py";edit.write_text("""
import bpy,json,sys
from pathlib import Path
root=Path(sys.argv[sys.argv.index("--")+1]);s=bpy.context.scene;cam=s.camera
cam.location.x+=0.8;cam.keyframe_insert("location",frame=3);cam.location.x-=0.8;cam.keyframe_insert("location",frame=1)
s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(root/"native.blend"))
""")
    run(["blender","--disable-autoexec","-b",out/"native.blend","-t","2","--python-exit-code","1","--python",edit,"--",out])
    cli("style-collect",out,out/"native-camera-jump.json")
    moved=obj(out/"native-camera-jump.json")
    inconsistent=copy.deepcopy(plan);inconsistent["segments"][0]["motion_expected"]=True
    negatives.append(fail(lambda:check(inconsistent,moved),"actual camera jumps"))
    # Widening the explicit fixture path limit permits this actual move (not an art approval).
    inconsistent["segments"][0]["continuous_path_limits"]={"max_step_world":1.0,"max_turn_degrees":1.0,"basis":"fixture-only authored move"}
    check(inconsistent,moved)
    edit.write_text("""
import bpy,json,sys
from pathlib import Path
root=Path(sys.argv[sys.argv.index("--")+1]);s=bpy.context.scene
s.frame_set(1);bpy.ops.mesh.primitive_cube_add(size=2,location=s.camera.location)
wall=bpy.context.object;wall.name="Camera-enclosing-wall"
p=root/"inventory.json";inv=json.loads(p.read_text());inv["art"][wall.name]={"category":"set","collision_check":True,"asset_id":"wall"};p.write_text(json.dumps(inv))
bpy.ops.wm.save_as_mainfile(filepath=str(root/"native.blend"))
""")
    run(["blender","--disable-autoexec","-b",out/"native.blend","-t","2","--python-exit-code","1","--python",edit,"--",out])
    cli("style-collect",out,out/"native-camera-wall.json")
    wall=obj(out/"native-camera-wall.json")
    assert "Camera-enclosing-wall" in wall["cinematic"]["0"]["camera_inside_closed_solid"]
    negatives.append(fail(lambda:check(inconsistent,wall),"camera inside declared solid"))
    print(json.dumps({"scope":"actual tiny synthetic native, no production content or rendering",
                      "frames":len(snap["cinematic"]),"negative_tests":negatives,
                      "actual_camera_inside_wall":wall["cinematic"]["0"]["camera_inside_closed_solid"],
                      "intentional_camera_preset_reuse":True},indent=2))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("fixture",type=Path);p.add_argument("out",type=Path);a=p.parse_args()
    main(a.fixture.resolve(),a.out.resolve())
