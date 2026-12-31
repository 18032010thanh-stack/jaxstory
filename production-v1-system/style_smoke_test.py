#!/usr/bin/env python3
"""Actual Blender stylized stage integration fixture; no project/production audio/QA claims."""
import argparse, copy, hashlib, json, shutil, subprocess, sys, wave, array
import family_policy as family
import style_guard as style
from pathlib import Path
HERE=Path(__file__).resolve().parent

def run(args,fail=None):
    p=subprocess.run([str(a) for a in args],capture_output=True,text=True,timeout=150)
    if fail:
        if not p.returncode or fail not in p.stderr:raise RuntimeError(f"expected {fail}: {p.stdout}\n{p.stderr}")
    elif p.returncode:raise RuntimeError(f"command failed: {args}\n{p.stdout}\n{p.stderr}")
    return p
def cli(*a,fail=None):return run([sys.executable,HERE/"v1.py",*a],fail=fail)
def result(*a):return json.loads(cli(*a).stdout)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def obj(p):return json.loads(p.read_text())
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+"\n")
def ref(base,p):return {"path":p.relative_to(base).as_posix(),"sha256":sha(p)}
def actors(base):
    evidence=ref(base,base/"family-evidence.txt")
    return {"lead":{"source_actor_id":"black-source","role":"original lead","location":"front desk","family_role":"older_black_hair_son","story_lead":True,"whole_source_role_rationale":"synthetic identity-role mapping only","role_evidence":evidence},
            "peer":{"source_actor_id":"red-source","role":"original peer","location":"row three","family_role":"redhead_older_main","story_lead":False,"whole_source_role_rationale":"synthetic alternate actor","role_evidence":evidence}}
def master_template(clock,story,donor):
    return {"schema":1,"style":"stylized_3d_roblox_cartoon","duration_policy":"source_clock_unchanged",
      "source_sha256":obj(clock)["source_sha256"],"source_clock_sha256":sha(clock),"story_sha256":sha(story),
      "donor_snapshot_sha256":sha(donor),"source_roles":actors(clock.parent),
      "project":{"id":"jax_family","branch":"jax-family","commit":"f"*40,"lifecycle":"new",
                  "canonical_donor_evidence":ref(clock.parent,clock.parent/"family-evidence.txt")},
      "language_policy":{"mode":family.EN_MODE,"script":"en","voice":"en","subtitle":"en"},
      "dialogue_script":ref(clock.parent,clock.parent/"dialogue-script.txt"),"script_language_review":"fixture English text, no actual acting or speech",
      "targets":{"Redhead":{"donor_id":"fixture-red","donor_source_actor_id":"red-source","canonical_actor_id":"Redhead","family_role":"redhead_older_main","story_assignment":"lead",
                        "wardrobe":"new_design","outfit_intent":"synthetic red/black new garment","outfit_elements":family.REDHEAD_OUTFIT,"outfit_witness":ref(clock.parent,clock.parent/"family-evidence.txt")},
                 "black":{"donor_id":"fixture-black","donor_source_actor_id":"black-source","canonical_actor_id":"fixture-black","family_role":"older_black_hair_son","story_assignment":"supporting_student","wardrobe":"new_design","outfit_intent":"new simple blue tailoring"}},
      "mapping":{"lead":{"actor":"Redhead","change_intent":"deliberate_role_swap","why":"red-haired actor intentionally takes lead location/actions"},
                 "peer":{"actor":"black","change_intent":"deliberate_role_swap","why":"former lead occupies red actor position"}},
      "role_anchors":[{"scene":"scene-01","role":"lead","output_ordinal":0,"part_id":"root","expected_world_xyz":[1.1,0,0],"tolerance":0.001,"why":"deliberate target lead location"},
                      {"scene":"scene-01","role":"peer","output_ordinal":0,"part_id":"root","expected_world_xyz":[-1.1,0,0],"tolerance":0.001,"why":"deliberate target peer location"}],
      "beats":[{"source_ordinals":[0,7],"roles":["lead","peer"],"event":"synthetic two-person stance shift","intent":"fixture movement only","prop_ids":["book"]}]}

def setup(base,variant,stage,clock,story):
    j=base/variant;j.mkdir()
    shutil.copyfile(clock,j/"source-clock.json");shutil.copyfile(story,j/"story.json")
    for name in ("family-evidence.txt","dialogue-script.txt"):shutil.copyfile(clock.parent/name,j/name)
    run(["blender","--disable-autoexec","-b","-t","2","--python-exit-code","1","--python",HERE/"style_fixture_blend.py","--",j/"native.blend",variant])
    s={"schema":1,"episode":"synthetic-style","scene":"scene-01","attempt":variant,"backend":"fixture-cpu",
       "workflow":"stylized_stages","stage":stage,"source_clock":"source-clock.json","native_blend":"native.blend",
       "style_contract":"contract.json","inventory":"inventory.json","native_evidence":"native.json","donor_snapshot":"donor.json",
       "story_lock":"story.json","asset_ledger":"assets.json","physical_review":"physical.json","cinematic_plan":"cinematic.json",
       "dependencies":["contract.json","inventory.json","native.json","donor.json","story.json","assets.json","physical.json","cinematic.json","actual-probe-note.txt","family-evidence.txt","dialogue-script.txt"],
       "output_ordinals":[0,3],"blender_first_frame":1,"resolution":[96,160],"engine":"BLENDER_WORKBENCH","synthetic_fixture":True}
    if stage=="V1.2":s["v11_lock"]="v11-lock.json";s["dependencies"].append("v11-lock.json")
    write(j/"spec.json",s)
    result("style-collect",j,j/"native.json")
    return j

def fill(j,contract,donor,lock=None):
    write(j/"contract.json",contract);shutil.copyfile(donor,j/"donor.json")
    if lock:shutil.copyfile(lock,j/"v11-lock.json")
    inv=obj(j/"inventory.json")
    assets={k:{"category":"architecture" if k in {"floor","backdrop"} else "other","method":"self_build","provenance":"synthetic fixture; actual Blender cube",
      "fit_note":"fixture authored size; not production asset"} for k in {v["asset_id"] for v in inv["art"].values()}}
    write(j/"assets.json",{"schema":1,"assets":assets})
    write(j/"cinematic.json",{"schema":1,"source_sha256":contract["source_sha256"],"scene":"scene-01","segments":[{"range":[0,3],"source_ordinals":[0,6],"source_evidence":ref(j,j/"family-evidence.txt"),"camera_intent":"synthetic test view","location_id":"fixture-place","reason":"scene_start","reason_detail":"fixture action","transition":"start","motion_expected":False,"continuous_path_limits":{"max_step_world":0,"max_turn_degrees":0,"basis":"fixed synthetic camera"},"depth_context":"closeup","minimum_distinct_art_hits":0,"depth_reason":"synthetic fixture only","depth_layers":"fixture","view_reuse_reason":"","set_reuse_reason":""}]})
    (j/"actual-probe-note.txt").write_text("Synthetic mechanical fixture assertions only; see actual native loaded diagnostics. Not a production QA pass.\n")
    snap=obj(j/"native.json")
    checks={k:{"status":"PASS","basis":"synthetic fixture-only protocol assertion; actual native diagnostics"} for k in ["ground_support","prop_contact_collision","environment_collision","frustum","occlusion","continuity"]}
    write(j/"physical.json",{"producer":"fixture-producer","qa":"fixture-qa","root":"fixture-root","status":"PASS",
         "method":"actual_loaded_native_review","native_sha256":snap["native_sha256"],"snapshot_sha256":sha(j/"native.json"),
         "evidence":[ref(j,j/"actual-probe-note.txt")],"ranges":[{"range":[0,3],"checks":checks,"reviewed_intersections":[]}]})

def scene_review(base,j,video,stage):
    folder=base/("review"+stage.replace(".",""));folder.mkdir()
    receipt=[]
    for n in (0,3):
        d=folder/f"witness-{n}"
        result("style-witness",j,video,d,n)
        receipt.append(ref(folder,d/"witness.json"))
    ledger=folder/"issues.jsonl";ledger.write_text("")
    proof={"producer":"fixture-producer","qa":"fixture-qa","root":"fixture-root","status":"PASS",
           "job_sha256":sha(j/"job.json"),"contract_sha256":sha(j/"contract.json"),
           "checks":{r:{"status":"PASS","evidence":"synthetic fixture assertion, not a real aesthetic approval"} for r in
              ("role_identity","wardrobe_and_skin_hair","camera_acting_story","timing_humor","physical","stage_delta")},
           "issue_ledger":ref(folder,ledger),"witnesses":receipt}
    if stage=="V1.2":
        result("picture",j,folder/"scene")
        proof.update(scene_video=ref(folder,folder/"scene/scene-mute.mp4"),picture_receipt=ref(folder,folder/"scene/picture-receipt.json"),
                     whole_scene_muted_review="fixture-only protocol evidence",actual_seam_review="single fixture scene, no junction")
    path=folder/"review.json";write(path,proof)
    out=folder/"approval.json"
    result("style-lock-v11" if stage=="V1.1" else "style-review-v12",j,path,out)
    return out

def audio(base,source_sha,valid_job,scene):
    d=base/"audio";d.mkdir();n=4*1600
    def pcm(name,s):
        p=d/name
        with wave.open(str(p),"wb") as f:f.setnchannels(2);f.setframerate(48000);f.setsampwidth(2);f.writeframes(array.array("h",s).tobytes())
        return p
    samples=[[i%20-10 for i in range(n*2)],[30 if i%200==0 else 0 for i in range(n*2)],[5 if i%8==0 else -5 for i in range(n*2)]]
    bg,sf,vo=[pcm(name,x) for name,x in zip(("fixture-bgm.wav","fixture-sfx.wav","fixture-vo.wav"),samples)]
    mix=pcm("fixture-sum.wav",[sum(x) for x in zip(*samples)])
    sub=d/"en.srt";sub.write_text("1\n00:00:00,000 --> 00:00:00,120\nHello\n",encoding="utf-8")
    script=d/"dialogue-script.txt";shutil.copyfile(base/"dialogue-script.txt",script)
    m={"schema":1,"source_sha256":source_sha,"source_language":"en","script_language":"en","voice_language":"en","subtitle_language":"en",
       "dialogue_mode":"replace_source_dialogue_with_en_no_source_dialogue_overlay","dialogue_script":ref(d,script),"script_language_review":"synthetic English text","producer":"fixture-producer","qa":"fixture-qa","root":"fixture-root",
       "subtitles":ref(d,sub),"voice":ref(d,vo),"mix_sha256":sha(mix),"rights_note":"synthetic numeric test signals, no music or real dialogue",
       "voice_language_review":"fixture structural assertion only; no actual speech","subtitle_language_review":"synthetic English text",
       "dialogue_removal_review":"fixture synthetic separate signals; no actual conversation","perceptual_listening":"UNVERIFIED",
       "stem_mode":"independent_source_stems","bgm":ref(d,bg),"sfx":ref(d,sf),"stem_provenance":"user_supplied_independent_stems",
       "stem_authorization_note":"synthetic fixture stand-in, no production source","claim_unchanged_source_bgm_sfx":True,"fixture_test_only":True,
       "audio_provenance":{"policy":family.POLICY,"generation_policy":"no_procedural_or_code_generated_music_sfx",
                          "components":{k:{"asset":ref(d,p),"origin":"synthetic_fixture_test_only"} for k,p in [("bgm",bg),("sfx",sf),("voice",vo)]}}}
    manifest=d/"audio.json";write(manifest,m)
    proof=result("style-audio-check",manifest,mix,4,source_sha,"--fixture-test")
    assert proof["source_bgm_sfx_claim"] and proof["delivery_language"]=="en" and not proof["production_provenance"]["production_audio_eligible"]
    # Fixture flag cannot be presented as production evidence.
    cli("style-audio-check",manifest,mix,4,source_sha,fail="synthetic audio is test-only")
    badprov=copy.deepcopy(m);badprov["fixture_test_only"]=False;badprov["audio_provenance"]["components"]["bgm"]["origin"]="code_generated_music"
    write(d/"bad-procedural.json",badprov)
    cli("style-audio-check",d/"bad-procedural.json",mix,4,source_sha,fail="unapproved or procedural")
    badprov=copy.deepcopy(m);badprov["fixture_test_only"]=False;badprov.pop("audio_provenance");write(d/"bad-provenance.json",badprov)
    cli("style-audio-check",d/"bad-provenance.json",mix,4,source_sha,fail="audio provenance mandatory")
    bad=copy.deepcopy(m);bad["voice_language"]="vi";write(d/"bad-lang.json",bad)
    cli("style-audio-check",d/"bad-lang.json",mix,4,source_sha,"--fixture-test",fail="language/source contract")
    bad=copy.deepcopy(m);bad["stem_mode"]="mixed_or_separated_unverified"
    bed=pcm("fixture-bed.wav",[x+y for x,y in zip(samples[0],samples[1])])
    bad["bed"]=ref(d,bed)
    bad["audio_provenance"]["components"]={"voice":m["audio_provenance"]["components"]["voice"],"bed":{"asset":ref(d,bed),"origin":"synthetic_fixture_test_only"}}
    write(d/"bad-mixed.json",bad)
    cli("style-audio-check",d/"bad-mixed.json",mix,4,source_sha,"--fixture-test",fail="cannot claim identical")
    bad["claim_unchanged_source_bgm_sfx"]=False;bad["limitation_note"]="synthetic unverified mix";bad["leakage_status"]="UNVERIFIED_NOT_SEPARABLE";bad["bed"]=ref(d,bed);bad["bed_provenance"]="fixture synthetic unverified bed";write(d/"honest-mixed.json",bad)
    assert not result("style-audio-check",d/"honest-mixed.json",mix,4,source_sha,"--fixture-test")["audio_candidate_ready"]
    cli("compose",mix,base/"blocked-audio",valid_job,"--audio-evidence",d/"honest-mixed.json","--scene-review",scene,fail="mixed leakage unverified")
    fake=obj(scene);fake["scene_video_sha256"]="0"*64;fakepath=scene.parent/"fake-approval.json";write(fakepath,fake)
    cli("compose",mix,base/"blocked-review",valid_job,"--audio-evidence",manifest,"--scene-review",fakepath,fail="stale actual current proof")
    damaged=pcm("bad-sum.wav",[sum(x)+1 for x in zip(*samples)]);bad=copy.deepcopy(m);bad["mix_sha256"]=sha(damaged);write(d/"bad-sum.json",bad)
    cli("style-audio-check",d/"bad-sum.json",damaged,4,source_sha,"--fixture-test",fail="master altered")
    wrongsub=d/"bad.srt";wrongsub.write_text("1\n00:00:00,000 --> 00:00:01,000\nHello\n");bad=copy.deepcopy(m);bad["subtitles"]=ref(d,wrongsub);write(d/"bad-srt.json",bad)
    cli("style-audio-check",d/"bad-srt.json",mix,4,source_sha,"--fixture-test",fail="subtitle exceeds")
    # Explicit historic Vietnamese language path (protocol-only fixture, no production voice).
    vi=d/"historic-dialogue.txt";vi.write_text("Xin chào\n",encoding="utf-8")
    visrt=d/"historic.srt";visrt.write_text("1\n00:00:00,000 --> 00:00:00,120\nXin chào\n",encoding="utf-8")
    permit=d/"historic-exception-fixture.txt";permit.write_text("Synthetic protocol test of explicit historic authorization, never a real approval.\n")
    historic={"project":{"id":"historic_storytime","lifecycle":"historic"},"language_policy":{"mode":family.HISTORIC_MODE,"script":"vi","voice":"vi","subtitle":"vi","episode_id":"historic-fixture","historic_system_commit":family.LEGACY_VI_SYSTEM,"why":"fixture tests explicit historical scope","owner_approval":ref(d,permit)},"dialogue_script":ref(d,vi),"script_language_review":"synthetic historical text"}
    fixed=family.language(d,historic,{"episode":"historic-fixture","resolution":[96,160],"synthetic_fixture":True},{vi.name,permit.name})
    old=copy.deepcopy(m);old.update(script_language="vi",voice_language="vi",subtitle_language="vi",dialogue_mode="replace_en_with_vi_no_source_dialogue_overlay",dialogue_script=ref(d,vi),subtitles=ref(d,visrt))
    write(d/"historic-audio-fixture.json",old)
    assert style.audio_validate(d,d/"historic-audio-fixture.json",mix,4,source_sha,fixed,True)["delivery_language"]=="vi"
    return result("compose",mix,base/"final-technical",valid_job,"--audio-evidence",manifest,"--scene-review",scene)

def issue_test(base):
    l=base/"sample-issues.jsonl";e=base/"event.json"
    state={"issue_id":"wrong-skin","event":"FAIL","by":"fixture-qa","role":"qa","timestamp_utc":"2026-12-31T15:00:00Z",
           "basis_sha256":"a"*64,"rule":"skin-lock","source_pts":"1/30","subject":"red","evidence":"fixture digest","reason":"unexpected skin tint"}
    def add(data,bad=None):
        write(e,data);p=cli("style-issue-add",l,e,fail=bad)
        return json.loads(p.stdout) if not bad else None
    add(state);add({**state,"issue_id":"cover-up"},bad="repeat defect")
    state.update(event="ACK",by="fixture-producer",role="producer",root_cause="shared material",fix_plan="separate protected slot");add(state)
    state.update(event="FIX",fix="new garment region",regression_prevention="protected slot check",retest_evidence="fresh synthetic basis")
    add(state,bad="same submission");state["basis_sha256"]="b"*64;add(state)
    state.update(event="PASS",by="fixture-producer",role="qa")
    add(state,bad="not self-pass");state["by"]="fixture-qa";assert add(state)["closed"]

def main(base):
    base.mkdir(parents=True)
    source=base/"synthetic-source.mp4";clock=base/"clock.json";story=base/"story.json"
    run(["ffmpeg","-v","error","-f","lavfi","-i","testsrc2=size=96x160:rate=60","-frames:v","8","-c:v","libx264","-threads","1","-pix_fmt","yuv420p",source])
    result("source",source,clock);write(story,{"story":"test-only two actors role swap with stable intent"})
    (base/"family-evidence.txt").write_text("Synthetic protocol fixture, fake role metadata and pin ONLY; no canonical donor or genuine family appearance/QA claims.\n")
    (base/"dialogue-script.txt").write_text("Hello.\n")
    donor=setup(base,"donor","V1.1",clock,story)/"native.json"
    c=master_template(clock,story,donor)
    v11=setup(base,"v11","V1.1",clock,story);fill(v11,c,donor)
    bad=copy.deepcopy(c);bad["mapping"]["lead"]["change_intent"]="retain_role";write(v11/"contract.json",bad)
    cli("init",v11,fail="implicit actor swap")
    write(v11/"contract.json",c)
    bad=copy.deepcopy(c);bad["targets"]["black"]["family_role"]="younger_black_hair_brother";write(v11/"contract.json",bad)
    cli("init",v11,fail="older/younger are distinct")
    bad=copy.deepcopy(c);bad["mapping"]["lead"]["actor"]="black";bad["mapping"]["peer"]["actor"]="Redhead";write(v11/"contract.json",bad)
    cli("init",v11,fail="main actor is exact Redhead")
    bad=copy.deepcopy(c);bad["language_policy"].update(script="vi",voice="vi",subtitle="vi");write(v11/"contract.json",bad)
    cli("init",v11,fail="language must match")
    bad=copy.deepcopy(c);bad["project"]["teacher_existing_recast"]={"policy":"preserve_existing_recast","old_technical_lead_role":"supporting_student","preserve_swapped_seats":True,"preserve_new_books":True,"recast_again":False,
        "old_technical_lead_actor_id":"fixture-black","canonical_stage_evidence":ref(base,base/"family-evidence.txt")}
    write(v11/"contract.json",bad);cli("init",v11,fail="do not repeat swap")
    write(v11/"contract.json",c)
    # Policy evidence isn't an online search test; missing search fails.
    oldassets=obj(v11/"assets.json");badassets=copy.deepcopy(oldassets);badassets["assets"]["book"]["category"]="specialized_small";badassets["assets"]["book"]["search_attempts"]=[];write(v11/"assets.json",badassets)
    cli("init",v11,fail="documented real search first")
    write(v11/"assets.json",oldassets)
    result("init",v11);r=result("render",v11,"--threads",2,"--only","0:0","--only","3:3")
    assert r["rendered"]==2
    lock=scene_review(base,v11,source,"V1.1")
    print("V1.1 actual two witnesses, lock recorded, no full V1 beforehand",flush=True)
    for variant,stage,reason in [
        ("wrong-position","V1.1","actual target role placement disagrees"),("skin","V1.1","protected skin changed"),("hair","V1.1","protected hair changed"),("tint","V1.1","tint-only"),
        ("camera","V1.2","V1.2 changed locked"),("motion","V1.2","V1.2 changed locked"),("ward","V1.2","V1.2 changed locked"),
        ("collision","V1.2","unreviewed evaluated intersection")]:
        j=setup(base,variant,stage,clock,story);fill(j,c,donor,lock if stage=="V1.2" else None)
        cli("init",j,fail=reason);print("Rejected "+variant,flush=True)
    v12=setup(base,"v12","V1.2",clock,story);fill(v12,c,donor,lock)
    old=obj(v12/"physical.json");bad=copy.deepcopy(old);bad["ranges"][0]["checks"].pop("occlusion");write(v12/"physical.json",bad)
    cli("init",v12,fail="physical checks missing");write(v12/"physical.json",old)
    result("init",v12)
    s11=obj(v11/"job.json")["style_state"];s12=obj(v12/"job.json")["style_state"]
    assert s11["fixed_sha256"]==s12["fixed_sha256"] and s11["art_sha256"]!=s12["art_sha256"]
    checkpoint=result("checkpoint",v12,base/"store","pre-render")
    recovered=base/"v12-recovered";result("restore",base/"store",recovered,"pre-render",checkpoint["manifest_sha256"])
    assert result("render",recovered,"--threads",2)["rendered"]==4
    review=scene_review(base,recovered,source,"V1.2")
    media=audio(base,obj(clock)["source_sha256"],recovered,review)
    issue_test(base)
    summary={"actual_stage11_frames":2,"actual_stage12_frames":4,"fixed_sha256":s11["fixed_sha256"],
             "art_sha256_changed":True,"stage12_checkpoint_restored":True,"media":media,
             "negative_tests":["implicit actor swap","older vs younger donor","wrong family main","new VI language","repeat Teacher recast","actual wrong actor location","missing specialized search","skin recolor","hair recolor","tint-only",
                "V1.2 camera","V1.2 motion","V1.2 wardrobe","actual unreviewed geometry intersection","missing occlusion check","wrong VO language","test signal production misuse","procedural code music","missing provenance",
                "mixed source falsely claimed equal","unverified leakage blocks AV","forged/stale actual scene review","altered audio sum","subtitle beyond duration","repeat issue identity","unchanged fix","QA self-pass"],
             "scope":"synthetic actual Blender/FFmpeg and protocol fixtures; no production actor, sound, art or independent human approval"}
    write(base/"style-result.json",summary);print(json.dumps(summary,ensure_ascii=False,indent=2))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("output",type=Path);main(p.parse_args().output.resolve())
