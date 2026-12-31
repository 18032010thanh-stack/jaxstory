#!/usr/bin/env python3
"""Integration smoke: synthetic source → actual Blender → interrupted resume → V1 MP4 pair."""
import argparse, hashlib, json, os, shutil, signal, subprocess, sys, time, wave
from pathlib import Path

HERE=Path(__file__).resolve().parent

def run(args,fail=False,timeout=120):
    p=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,timeout=timeout)
    if (p.returncode!=0)!=fail:
        raise RuntimeError(f"command exit {p.returncode} (expected failure={fail}): {args}\n{p.stdout}\n{p.stderr}")
    return p

def cli(*args,fail=False): return run([sys.executable,str(HERE/"v1.py"),*map(str,args)],fail=fail)

def result(*args): return json.loads(cli(*args).stdout)

def check_failed(reason,*args):
    p=cli(*args,fail=True)
    if reason not in p.stderr: raise RuntimeError(f"wrong failure: {p.stderr}")

def main(base):
    base.mkdir(parents=True)
    j=base/"original"; j.mkdir()
    src=base/"synthetic-reference.mp4"; wav=base/"silent-test-mix.wav"
    run(["ffmpeg","-v","error","-f","lavfi","-i","testsrc2=size=96x160:rate=60",
         "-frames:v","16","-c:v","libx264","-threads","1","-pix_fmt","yuv420p",str(src)])
    cp_clock=result("source",src,j/"source-clock.json")
    assert json.loads((j/"source-clock.json").read_text())["output_to_source_ordinal"]==list(range(0,16,2))
    run(["blender","--disable-autoexec","-b","-t","2","--python-exit-code","1","--python",
         str(HERE/"fixture_blend.py"),"--",str(j/"native.blend")])
    (j/"author-note.txt").write_text("Synthetic scene and tool fixture. Not production episode data.\n")
    spec={"schema":1,"episode":"synthetic","scene":"scene-01","attempt":"try-01",
          "backend":"fixture-cpu","source_clock":"source-clock.json","native_blend":"native.blend",
          "dependencies":["author-note.txt","frame-states.json"],"evaluated_states":"frame-states.json","output_ordinals":[0,7],"blender_first_frame":1,"resolution":[96,160],
          "engine":"BLENDER_WORKBENCH","synthetic_fixture":True}
    (j/"spec.json").write_text(json.dumps(spec))
    init=result("init",j)
    check_failed("File exists","init",j)
    first=result("render",j,"--threads",2,"--limit",2)
    assert first["rendered"]==2 and first["missing"]==[[2,7]]
    store=base/"checkpoint-stage"
    saved=result("checkpoint",j,store,"after-first")
    repeat=result("checkpoint",j,store,"same-files")
    assert saved["new_objects"]>0 and repeat["new_objects"]==0
    # Real interruption in the next Blender invocation, isolated process group.
    cmd=[sys.executable,str(HERE/"v1.py"),"render",str(j),"--threads","2"]
    with (base/"interrupted-command.log").open("wb") as log:
        child=subprocess.Popen(cmd,stdout=log,stderr=log,start_new_session=True)
        deadline=time.monotonic()+45
        hit=False
        try:
            while child.poll() is None and time.monotonic()<deadline:
                if any((j/"staging").glob("batch-*/*/render_00000002.png")):
                    os.killpg(child.pid,signal.SIGKILL);hit=True;break
                time.sleep(.005)
        finally:
            if child.poll() is None and not hit:
                os.killpg(child.pid,signal.SIGKILL)
            child.wait()
    assert hit and child.returncode==-signal.SIGKILL,"no actual interrupted staged frame observed"
    interrupted=result("plan",j)
    assert interrupted["verified"]==2 and interrupted["missing"]==[[2,7]] and interrupted["abandoned_staging_ignored"]>=1
    manifest=saved["manifest_sha256"]
    check_failed("snapshot manifest digest mismatch","restore",store,base/"bad-identity","after-first","0"*64)
    restored=base/"restored"
    rr=result("restore",store,restored,"after-first",manifest)
    assert rr["verified"]==2 and rr["missing"]==[[2,7]] and rr["abandoned_staging_ignored"]==0
    png=next((restored/"chunks").glob("*/render_00000000.png"))
    old=png.read_bytes(); png.unlink()
    check_failed("unexpected/absent chunk file","plan",restored)
    png.write_bytes(b"not a PNG")
    check_failed("recorded frame corrupt/changed","plan",restored)
    png.write_bytes(old)
    note=restored/"author-note.txt"; original_note=note.read_bytes()
    note.write_bytes(b"changed")
    check_failed("changed immutable input","plan",restored)
    note.write_bytes(original_note)
    old_chunk_sha=hashlib.sha256(png.read_bytes()).hexdigest()
    second=result("render",restored,"--threads",2)
    assert second["rendered"]==6 and not second["missing"]
    assert hashlib.sha256(png.read_bytes()).hexdigest()==old_chunk_sha
    assert result("render",restored,"--threads",2)["rendered"]==0
    saved2=result("checkpoint",restored,store,"after-resume")
    assert saved2["new_objects"]>0
    checksum=hashlib.sha256(png.read_bytes()).hexdigest(); obj=store/"objects"/checksum
    data=obj.read_bytes();obj.write_bytes(b"x"+data[1:])
    check_failed("copy input hash changed","restore",store,base/"bad-object","after-resume",saved2["manifest_sha256"])
    obj.write_bytes(data)
    with wave.open(str(wav),"wb") as f:
        f.setnchannels(2);f.setsampwidth(2);f.setframerate(48000);f.writeframes(bytes(8*1600*4))
    assert result("plan",restored,"--deep")["verification"]=="file_sha256+decoded_rgb"
    # New native is independently built; only final key changes. The state fingerprints
    # in this tiny fixture are full for this one cube/material/camera, not a general evaluator.
    revision=base/"revision";revision.mkdir()
    for name in ["source-clock.json","author-note.txt"]: shutil.copyfile(j/name,revision/name)
    spec["attempt"]="try-02"
    (revision/"spec.json").write_text(json.dumps(spec))
    run(["blender","--disable-autoexec","-b","-t","2","--python-exit-code","1","--python",
         str(HERE/"fixture_blend.py"),"--",str(revision/"native.blend"),"0.42"])
    j2=result("init",revision)
    carry_before=result("carry-plan",restored,revision)
    assert carry_before["candidate_ranges"]==[[0,6]] and carry_before["render_required"]==[[7,7]]
    witness=result("render",revision,"--threads",2,"--only","0:0")
    assert witness["rendered"]==1 and witness["missing"]==[[1,7]]
    evidence={"old_job_sha256":init["job_sha256"],"new_job_sha256":j2["job_sha256"],
              "producer":"fixture-producer","independent_qa":"fixture-qa","root":"fixture-root",
              "loaded_state_equivalence_reviewed":True,"basis_note":"fixture-only synthetic role assertions, not a scene approval",
              "ranges":[[0,7]],"witness_ordinals":[0]}
    approval=base/"synthetic-carry-approval.json"
    approval.write_text(json.dumps(evidence))
    check_failed("changed or unknown loaded state","carry",restored,revision,approval)
    evidence["ranges"]=[[0,6]];evidence["witness_ordinals"]=[1]
    approval.write_text(json.dumps(evidence))
    check_failed("missing exact freshly rendered RGB witness","carry",restored,revision,approval)
    evidence["witness_ordinals"]=[0]
    approval.write_text(json.dumps(evidence))
    carried=result("carry",restored,revision,approval)
    assert carried["carried"]==6 and carried["missing"]==[[7,7]]
    last=result("render",revision,"--threads",2)
    assert last["rendered"]==1 and not last["missing"]
    old7=next((restored/"chunks").glob("*/render_00000007.png"))
    new7=next((revision/"chunks").glob("*/render_00000007.png"))
    assert old7.read_bytes()!=new7.read_bytes()
    scene=result("picture",revision,base/"scene-technical")
    assert scene["frames"]==8 and scene["status"].endswith("review pending")
    receipt=result("compose",wav,base/"episode-technical",revision)
    assert receipt["frames"]==8 and receipt["audio_presentation_samples"]==12800
    summary={"source":cp_clock,"job_sha256":init["job_sha256"],"first":first,"interrupted":interrupted,
             "restart":second,"after_resume":saved2,"carry_plan":carry_before,"carry":carried,"scene":scene,"media":receipt, "negative_cases":[
               "immutable init","wrong manifest identity","missing PNG","corrupt PNG","changed input","corrupt checkpoint object","carry changed state","carry missing current witness"],
             "limitations":"Synthetic actual Blender+FFmpeg only. No episode, runner capacity, perceptual/audio/story QA or external retention certification."}
    (base/"smoke-result.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(json.dumps(summary,indent=2))

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    main(p.parse_args().output.resolve())
