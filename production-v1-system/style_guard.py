"""Fail-closed checks for direct stylized V1.1 -> V1.2. No automatic art/QA sign-off."""
import hashlib,json,re,fcntl,os,wave,array,math
from pathlib import Path
import family_policy as family
import cinematic_guard as cinematic

MODE="stylized_stages"
SHA=re.compile(r"[0-9a-f]{64}")
RULES={"ground_support","prop_contact_collision","environment_collision","frustum","occlusion","continuity"}

def require(c,m):
    if not c:raise ValueError(m)
def digest(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for p in iter(lambda:f.read(1024*1024),b""):h.update(p)
    return h.hexdigest()
def jread(p):return json.loads(p.read_text())
def hashval(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def path(root,name):
    require(isinstance(name,str) and name and not Path(name).is_absolute() and Path(name).as_posix()==name and
            ".." not in Path(name).parts and "\\" not in name,"unsafe private evidence path")
    p=root
    for n in Path(name).parts:
        p=p/n;require(not p.is_symlink(),"symlink in evidence")
    require(p.is_file(),"missing private evidence file")
    return p
def ref(root,r):
    p=path(root,r["path"]);require(SHA.fullmatch(r["sha256"]) and digest(p)==r["sha256"],"evidence bytes differ")
    return p
def distinct(d):
    x=[d[k] for k in ("producer","qa","root")]
    require(all(isinstance(v,str) and v.strip() for v in x) and len(set(x))==3,"producer/QA/root must be distinct actual roles")
def covered(a,b,ranges):
    count=set()
    for x,y in ranges:
        require(type(x) is int and type(y) is int and a<=x<=y<=b,"invalid evidence range")
        count.update(range(x,y+1))
    require(count==set(range(a,b+1)),"incomplete evidence timeline")
def asset_checks(root,inventory,ledger):
    # Ledger is producer/QA testimony with verified evidence, not a web research bot.
    require(ledger["schema"]==1,"asset ledger schema")
    for key,asset in ledger["assets"].items():
        require(asset["provenance"].strip(),"missing provenance")
        cat,method=asset["category"],asset["method"]
        require(cat in {"specialized_small","furniture","architecture","environment","large_prop","other"} and
                method in {"self_build","free_licensed","approved_teacher_school"},"unknown asset class/method")
        require(asset["fit_note"].strip(),"asset dimensions/fit explanation missing")
        if method=="free_licensed":
            require(asset["source_url"].startswith("https://") and asset["license"].strip() and asset["license_evidence"],"free licensed asset needs real URL/licence evidence")
            ref(root,asset["license_evidence"])
        if cat=="specialized_small":
            require(isinstance(asset["search_attempts"],list) and asset["search_attempts"] and
                    all(x["query"].strip() and x["outcome"].strip() for x in asset["search_attempts"]),"specialized small asset needs documented real search first")
            if method=="self_build":require(asset["fallback_reason"].strip(),"specialized self-build needs no suitable licensed source reason")
        if cat in {"architecture","environment"}:require(method in {"self_build","approved_teacher_school"},"architecture and environment must be self-built; prebuilt maps/ready sets forbidden")
        if method=="approved_teacher_school":
            require(cat=="architecture" and asset["scope"]=="teacher_school_only","wrong architecture reuse exception")
            ref(root,asset["owner_approval"])
    for n,r in inventory["art"].items():
        if r["category"] not in {"light","effect"}:
            require(r["asset_id"] in ledger["assets"],f"art asset missing provenance: {n}")
            if r["category"] in {"set","environment"}:
                a=ledger["assets"][r["asset_id"]]
                require(a["category"] in {"architecture","environment"} and a["method"] in {"self_build","approved_teacher_school"},
                        f"environment object {n}: ready environment cannot be relabeled as furniture or prop")

def physical_checks(root,p,snapshot,snap_sha):
    distinct(p)
    require(p["native_sha256"]==snapshot["native_sha256"] and p["snapshot_sha256"]==snap_sha and
            p["method"]=="actual_loaded_native_review" and p["status"]=="PASS","physical review must match actual loaded evidence and PASS")
    a,b=snapshot["frame_range"];covered(a,b,[x["range"] for x in p["ranges"]])
    require(p["evidence"],"physical review needs actual evidence files")
    for x in p["evidence"]:ref(root,x)
    for row in p["ranges"]:
        require(set(row["checks"])==RULES,"physical checks missing")
        for k,c in row["checks"].items():
            require(c["status"] in {"PASS","SOURCE_INTENT_NA"} and c["basis"].strip(),"physical rule FAIL or missing evidence")
        require(row["reviewed_intersections"] is not None,"candidate collision dispositions absent")
        known={(x["actor"],x["art"]):x["basis"] for x in row["reviewed_intersections"] if x["basis"].strip() and x["status"] in {"INTENTIONAL_CONTACT","FALSE_POSITIVE"}}
        for n in range(row["range"][0],row["range"][1]+1):
            diag=snapshot["diagnostics"][str(n)]
            for a1,e,_ in diag["intersection_candidates"]:
                require((a1,e) in known,f"unreviewed evaluated intersection {a1}/{e} at {n}")
            require(diag["camera_points"] and isinstance(diag["support_rays"],list),"native camera/support diagnostic missing")

def validate(root,s,clock):
    if s.get("workflow","exact_v1")=="exact_v1":
        if family.fixture(s):return None
        require(s.get("project",{}).get("lifecycle")=="historic","new production uses staged English policy; exact mode reserved for explicitly historic jobs")
        return {"audio_policy":family.language(root,s,s,set(s["dependencies"]))}
    require(s["workflow"]==MODE and s["stage"] in {"V1.1","V1.2"},"unknown workflow/stage")
    deps=set(s["dependencies"])
    for n in ("style_contract","inventory","native_evidence","donor_snapshot","story_lock","asset_ledger","physical_review","cinematic_plan"):
        require(s[n] in deps,f"unlocked stylized dependency: {n}")
    cpath=path(root,s["style_contract"]);c=jread(cpath)
    inv=jread(path(root,s["inventory"]));snap_path=path(root,s["native_evidence"]);sn=jread(snap_path)
    donor_path=path(root,s["donor_snapshot"]);donor=jread(donor_path)
    require(c["schema"]==1 and c["style"]=="stylized_3d_roblox_cartoon" and c["duration_policy"]=="source_clock_unchanged","wrong style or timing contract")
    require(c["source_sha256"]==clock["source_sha256"] and c["source_clock_sha256"]==digest(path(root,s["source_clock"])),"source identity/timing changed")
    require(c["donor_snapshot_sha256"]==digest(donor_path) and donor["method"]=="actual-loaded-blender-style-v1","unlocked donor identity witness")
    require(c["story_sha256"]==digest(path(root,s["story_lock"])),"source story lock changed")
    require(c["project"]["id"] in {"jax_family","other_stylized","historic_storytime"},"unknown project profile")
    require(c["project"]["lifecycle"] in {"new","historic"},"invalid project lifecycle")
    audio_policy=family.language(root,c,s,deps)
    src,tgt,mp=c["source_roles"],c["targets"],c["mapping"]
    require(src and set(mp)==set(src) and len({x["source_actor_id"] for x in src.values()})==len(src),"source registry/mapping incomplete or duplicate")
    require(set(x["actor"] for x in mp.values())==set(tgt) and len(mp)==len(tgt),"role-to-target actor mapping not bijective")
    # Whole episode role/beat registry remains locked, while each scene loads only
    # actors actually present in that source interval. No fabricated hidden actors.
    a,b=s["output_ordinals"]
    scene_scope=c.get("scene_scope")
    if scene_scope is not None:
        require(c["project"]["id"]=="jax_family" and c["project"]["lifecycle"]=="new" and
                scene_scope["schema"]==1 and scene_scope["scene"]==s["scene"],"invalid explicit scene actor scope")
        active=set(scene_scope["active_roles"])
        require(len(active)==len(scene_scope["active_roles"]) and active<=set(src) and active,"bad active scene roles")
        # Use actual displayed source samples, not discarded source frames between
        # 60→30 FPS samples at an odd-ordinal hard cut. Full beats still cover all source frames.
        mapped=clock["output_to_source_ordinal"][a:b+1]
        expected_active={r for beat in c["beats"] if any(beat["source_ordinals"][0]<=n<=beat["source_ordinals"][1] for n in mapped) for r in beat["roles"]}
        require(active==expected_active,"scene actors must exactly match intersecting full-source story beats")
        active_tgt={mp[r]["actor"] for r in active}
        episode_registry={"source_sha256":c["source_sha256"],"source_clock_sha256":c["source_clock_sha256"],"story_sha256":c["story_sha256"],
            "project":{k:c["project"][k] for k in ("id","branch","commit","lifecycle")},"source_roles":src,
            "targets":{k:{x:y for x,y in v.items() if x!="outfit_witness"} for k,v in tgt.items()},"mapping":mp,"beats":c["beats"],
            "language_policy":c["language_policy"],"dialogue_script":c["dialogue_script"]}
        episode_contract_sha256=hashval(episode_registry)
    else:
        active=set(src);active_tgt=set(tgt);episode_contract_sha256=None
    require(active_tgt==set(inv["actors"])==set(sn["actor_identities"])==set(donor["actor_identities"]),"active actor registry not current/native donor inventory")
    source_ids={v["source_actor_id"] for v in src.values()}
    known=[a["donor_source_actor_id"] for a in tgt.values() if a["donor_source_actor_id"] is not None]
    require(len(set(known))==len(known) and set(known)<=source_ids,"target donor source identities duplicated/unknown")
    family.family_roles(root,c,s,deps)
    for role,m in mp.items():
        require(src[role]["location"].strip() and src[role]["role"].strip(),"source role/location missing")
        target=tgt[m["actor"]];did=target["donor_source_actor_id"]
        if did is None:
            require(c["project"]["id"]=="jax_family" and target["family_role"]=="redhead_older_main" and
                    m["change_intent"]=="canonical_family_recast" and m["why"].strip(),"external donor requires explicit canonical Redhead family recast")
        elif did!=src[role]["source_actor_id"]:
            intents={"deliberate_role_swap"}
            if c["project"].get("teacher_existing_recast"):intents.add("preserve_existing_recast")
            require(m["change_intent"] in intents and m["why"].strip(),"wrong protagonist/implicit actor swap")
        else:require(m["change_intent"]=="retain_role","unexpected mapping override")
        if c["project"].get("teacher_existing_recast"):
            require(m["change_intent"] in {"retain_role","preserve_existing_recast"},"Teacher recast already applied; do not repeat swap")
    anchored={x["role"] for x in c["role_anchors"]}
    swapped={r for r,m in mp.items() if m["change_intent"]!="retain_role"}
    if scene_scope is not None:
        require((swapped&active)<=anchored<=active and all(x["scene"]==s["scene"] for x in c["role_anchors"]),"active scene role swap needs current actual placement anchors")
    else:require(swapped<=anchored<=set(src),"deliberate role swap needs actual target placement anchors")
    for x in c["role_anchors"]:
        require(x["scene"].strip() and type(x["output_ordinal"]) is int and
                0<=x["output_ordinal"]<len(clock["output_to_source_ordinal"]) and x["part_id"].strip() and x["why"].strip() and
                len(x["expected_world_xyz"])==3 and all(math.isfinite(v) for v in x["expected_world_xyz"]) and
                math.isfinite(x["tolerance"]) and x["tolerance"]>0,"invalid role placement anchor")
    for actor,t in tgt.items():
        require(t["donor_id"].strip() and t["outfit_intent"].strip(),"donor and outfit intent required")
        if actor not in active_tgt:continue
        expected=donor["actor_identities"][actor];actual=sn["actor_identities"][actor]
        io=t.get("identity_overrides",{})
        require(set(io)<={"rig","skin","hair","face"},"invalid identity override")
        for k in ("rig","skin","hair","face"):
            if k in io:
                o=io[k]
                require(o["reason"].strip() and o["target_sha256"]==actual[k],"identity override does not match actual")
                ref(root,o["owner_approval"])
            else:require(actual[k]==expected[k],f"protected {k} changed for {actor}; costume is not identity permission")
        mode=t["wardrobe"]
        require(mode in {"preserve","new_design"},"unknown wardrobe intent")
        if mode=="preserve":
            require(actual["wardrobe_design"]==expected["wardrobe_design"] and actual["wardrobe_appearance"]==expected["wardrobe_appearance"],f"unexpected wardrobe change {actor}")
        else:
            require(actual["wardrobe_design"]!=expected["wardrobe_design"] and actual["wardrobe_appearance"]!=expected["wardrobe_appearance"],
                    f"wardrobe {actor} is unchanged or tint-only")
    for b in c["beats"]:
        require(set(b["roles"])<=set(src) and b["event"].strip() and b["intent"].strip() and isinstance(b["prop_ids"],list),"source story beat incomplete")
    covered(0,len(clock["source_pts"])-1,[b["source_ordinals"] for b in c["beats"]])
    a,b=s["output_ordinals"]
    require(sn["method"]=="actual-loaded-blender-style-v1" and sn["native_sha256"]==digest(path(root,s["native_blend"])) and
            sn["inventory_sha256"]==digest(path(root,s["inventory"])) and sn["frame_range"]==[a,b] and
            sn["blender_first_frame"]==s["blender_first_frame"] and sn["fps"]=="30/1" and sn["engine"]==s["engine"] and sn["resolution"]==s["resolution"],
            "native state evidence stale or different recipe")
    exact={str(n) for n in range(a,b+1)}
    require(set(sn["frames"])==set(sn["diagnostics"])==exact,"actual evaluated timeline incomplete")
    if s["stage"]=="V1.1":
        for x in c["role_anchors"]:
            if x["scene"]==s["scene"]:
                require(a<=x["output_ordinal"]<=b,"role anchor outside declared scene")
                actor=mp[x["role"]]["actor"]
                pos=sn["frames"][str(x["output_ordinal"])]["fixed"]["actor_anchors"][actor][x["part_id"]]
                err=math.dist(pos,x["expected_world_xyz"])
                require(err<=x["tolerance"],f"actual target role placement disagrees: {x['role']} -> {actor}")
    for fr in sn["frames"].values():
        require(set(fr["fixed"]["cast"])==active_tgt and set(fr["fixed"]["prop_motion"])==set(inv["prop_anchors"]) and
                fr["fixed"]["active_camera"] in inv["cameras"] and set(fr["art"])==set(inv["art"]),"native frame actor/prop/camera/art inventory mismatch")
    assets=jread(path(root,s["asset_ledger"]));physical=jread(path(root,s["physical_review"]))
    must_refs=list(physical["evidence"])
    for t in tgt.values():
        must_refs.extend(x["owner_approval"] for x in t.get("identity_overrides",{}).values())
    for arow in assets["assets"].values():
        for k in ("license_evidence","owner_approval"):
            if k in arow:must_refs.append(arow[k])
    for item in must_refs:require(item["path"] in deps,"manual proof file must be locked dependency for checkpoint restore")
    asset_checks(root,inv,assets)
    physical_checks(root,physical,sn,digest(snap_path))
    cinema_report=cinematic.assess(root,s,clock,jread(path(root,s["cinematic_plan"])),sn,deps)
    fixed={"contract_sha256":digest(cpath),"story_sha256":c["story_sha256"],"clock_sha256":c["source_clock_sha256"],
           "range":[a,b],"blender_first_frame":s["blender_first_frame"],"fps":sn["fps"],"resolution":sn["resolution"],"camera_render_mapping":sn["camera_render_mapping"],
           "cinematic_plan_sha256":digest(path(root,s["cinematic_plan"])),"role_inventory":sn["roles"],"cameras":sn["cameras"],"prop_anchors":sn["prop_anchors"],"actor_identities":sn["actor_identities"],
           "frame_fixed":{k:row["fixed"] for k,row in sn["frames"].items()}}
    if s["stage"]=="V1.2":
        require(s["v11_lock"] in deps,"V1.2 lacks locked V1.1 artifact")
        lock=jread(path(root,s["v11_lock"]))
        require(lock["schema"]==1 and lock["stage"]=="V1.1" and lock["status"]=="LOCKED" and
                lock["fixed_sha256"]==hashval(lock["fixed"]),"invalid V1.1 stage lock")
        require(lock["fixed"]==fixed,"V1.2 changed locked cast/camera/lens/acting/prop motion/timing/story; reopen V1.1")
        distinct(lock["reviewers"])
    return {"fixed":fixed,"fixed_sha256":hashval(fixed),"snapshot_sha256":digest(snap_path),"stage":s["stage"],
            "contract_sha256":digest(cpath),**({"episode_contract_sha256":episode_contract_sha256,"scene_actor_identities":sn["actor_identities"]} if scene_scope is not None else {}),"audio_policy":audio_policy,"cinematic_report":cinema_report,"art_sha256":hashval({k:v["art"] for k,v in sn["frames"].items()})}

def issues(events, require_closed=False):
    states={};fingerprints={};ids={}
    for x in events:
        issue,kind,who=x["issue_id"],x["event"],x["by"]
        require(issue and who and x["timestamp_utc"],"issue event identity/time missing")
        basis=x["basis_sha256"];require(SHA.fullmatch(basis),"issue basis must be exact")
        prev=states.get(issue)
        if kind=="FAIL":
            require(x["role"]=="qa" and x["rule"] and x["source_pts"] and x["subject"] and x["evidence"] and x["reason"],"QA FAIL lacks rule/time/actual evidence/reason")
            group=(x["rule"],x["source_pts"],x["subject"])
            require(group not in fingerprints or fingerprints[group]==issue,"repeat defect must use original issue ID")
            require(prev is None or prev["state"]=="FIX" and prev["basis"]==basis or
                    prev["state"]=="PASS" and basis not in ids.get(issue,set()) and x.get("regression_reason","").strip(),"invalid re-FAIL / unchanged submission")
            if prev:require(who==prev["qa"],"reviewer changed without escalation")
            fingerprints[group]=issue
            states[issue]={"state":"FAIL","basis":basis,"qa":who,"producer":None if prev is None else prev["producer"]}
        elif kind=="ACK":
            require(prev and prev["state"]=="FAIL" and basis==prev["basis"] and who!=prev["qa"] and x["role"]=="producer" and
                    x["root_cause"] and x["fix_plan"],"ACK must identify producer/root cause and plan on failed basis")
            prev.update(state="ACK",producer=who)
        elif kind=="FIX":
            require(prev and prev["state"]=="ACK" and who==prev["producer"] and basis!=prev["basis"] and
                    basis not in ids.get(issue,set()) and x["fix"] and x["regression_prevention"] and x["retest_evidence"],"same submission/missing concrete fix or prevention")
            prev.update(state="FIX",basis=basis)
        elif kind=="PASS":
            require(prev and prev["state"]=="FIX" and who==prev["qa"] and who!=prev["producer"] and basis==prev["basis"] and
                    x["role"]=="qa" and x["evidence"] and x["reason"],"QA PASS must retest exact fixed basis and not self-pass")
            prev.update(state="PASS")
        elif kind=="ESCALATE":
            require(prev and prev["state"] in {"FAIL","ACK","FIX"} and who in {prev["qa"],prev["producer"]} and x["reason"],"bad escalation")
            prev.update(state="ESCALATE")
        elif kind=="ROOT_RESOLVE":
            require(prev and prev["state"]=="ESCALATE" and x["role"]=="root" and who not in {prev["qa"],prev["producer"]} and x["resolution"],"bad root resolution")
            # Resolution opens another producer/QA iteration, never grants silent PASS.
            prev.update(state="FAIL",basis=basis)
        else:raise ValueError("unknown QA event")
        ids.setdefault(issue,set()).add(basis)
    if require_closed:require(all(x["state"]=="PASS" for x in states.values()),"unresolved QA issue")
    return {"issues":{k:v["state"] for k,v in states.items()},"closed":all(v["state"]=="PASS" for v in states.values()),
            "scope":"protocol integrity only; actual agent identity/QA evidence reviewed separately"}
def append_issue(file,event):
    file.parent.mkdir(parents=True,exist_ok=True)
    with file.open("a+",encoding="utf-8") as f:
        fcntl.flock(f,fcntl.LOCK_EX);f.seek(0)
        rows=[json.loads(line) for line in f if line.strip()]
        result=issues(rows+[event]);f.seek(0,os.SEEK_END)
        f.write(json.dumps(event,sort_keys=True,ensure_ascii=False)+"\n");f.flush();os.fsync(f.fileno())
        return result
def read_issues(file):
    return [json.loads(l) for l in file.read_text().splitlines() if l.strip()]

def read_pcm(p,samples):
    with wave.open(str(p),"rb") as f:
        require(f.getnchannels()==2 and f.getframerate()==48000 and f.getsampwidth()==2 and f.getnframes()==samples,"audio must be exact 48k stereo PCM16 and output clock")
        data=array.array("h");data.frombytes(f.readframes(samples))
    if os.sys.byteorder!="little":data.byteswap()
    return data

def srt_duration(text):
    # Require nonempty, strictly ordered timestamps. Language is human-checked against lock.
    pat=re.compile(r"^(\d\d):(\d\d):(\d\d),(\d\d\d) --> (\d\d):(\d\d):(\d\d),(\d\d\d)$")
    prev=0;ends=[]
    for block in re.split(r"\n\s*\n",text.strip()):
        lines=block.splitlines()
        require(len(lines)>=3 and lines[0].strip().isdigit() and any(t.strip() for t in lines[2:]),"bad/empty SRT cue")
        m=pat.fullmatch(lines[1].strip());require(m,"bad SRT timestamp")
        nums=list(map(int,m.groups()));t=lambda n:((n[0]*60+n[1])*60+n[2])*1000+n[3]
        require(all(0<=nums[i]<60 for i in (1,2,5,6)),"invalid SRT clock")
        a,b=t(nums[:4]),t(nums[4:]);require(a>=prev and b>a,"overlapping/unordered SRT");prev=b;ends.append(b)
    require(ends,"empty subtitles");return ends[-1]

def audio_validate(root,manifest,wav,frames,source_sha,policy=None,fixture_test=False):
    m=jread(manifest);n=frames*1600
    lang=policy["delivery_language"] if policy else "en"
    allowed_modes={"replace_source_dialogue_with_en_no_source_dialogue_overlay","retain_authorized_english_dialogue"} if lang=="en" else {"replace_en_with_vi_no_source_dialogue_overlay"}
    require(m["schema"]==1 and m["source_sha256"]==source_sha and m["source_language"].strip() and
            m["script_language"]==m["voice_language"]==m["subtitle_language"]==lang and m["dialogue_mode"] in allowed_modes,
            "audio replacement/language/source contract mismatch; English default, historic VI only if locked")
    script=ref(root,m["dialogue_script"])
    if policy:require(digest(script)==policy["dialogue_script_sha256"],"dialogue script differs from locked production contract")
    require(m["script_language_review"].strip(),"dialogue script language review missing")
    distinct(m)
    subtitle=ref(root,m["subtitles"]);voice=ref(root,m["voice"])
    require(srt_duration(subtitle.read_text())*30<=frames*1000,"subtitle exceeds exact output duration")
    require(digest(wav)==m["mix_sha256"],"master audio bytes mismatch")
    master=read_pcm(wav,n);v=read_pcm(voice,n)
    require(m["rights_note"].strip() and m["voice_language_review"].strip() and m["subtitle_language_review"].strip() and
            m["dialogue_removal_review"].strip() and m["perceptual_listening"] in {"REVIEWED","UNVERIFIED"},"audio rights/manual language/dialogue evidence missing")
    # Independent same-source BGM/SFX proof requires authorized actual supplied
    # component files, not a guessed separation from a mixed clip.
    mode=m["stem_mode"];require(mode in {"independent_source_stems","mixed_or_separated_unverified","authorized_recorded_substitute"},"unknown source stem provenance")
    require(isinstance(m["claim_unchanged_source_bgm_sfx"],bool),"missing parity claim")
    provenance=family.audio_provenance(root,m,["voice","bgm","sfx"] if mode=="independent_source_stems" else ["voice","bed"],source_sha,fixture_test)
    provenance["production_audio_eligible"] = not fixture_test and bool(policy)
    if m["dialogue_mode"]=="retain_authorized_english_dialogue" and not fixture_test:
        require(m["source_language"]=="en" and m["audio_provenance"]["components"]["voice"]["origin"]=="user_supplied_source","retained English voice must be authorized original source dialogue")
    if mode=="independent_source_stems":
        a,b=ref(root,m["bgm"]),ref(root,m["sfx"])
        require(m["stem_provenance"]=="user_supplied_independent_stems" and m["stem_authorization_note"].strip(),"independent stem source/authorization missing")
        x,y=read_pcm(a,n),read_pcm(b,n)
        require(m["claim_unchanged_source_bgm_sfx"],"independent proof inconsistent")
        for i,(g,h,z) in enumerate(zip(x,y,v)):
            expected=g+h+z
            require(-32768<=expected<=32767 and master[i]==expected,"master altered BGM/SFX/VO timing/gain or clipped")
    else:
        require(not m["claim_unchanged_source_bgm_sfx"],"mixed/separated/substitute track cannot claim identical original BGM/SFX")
        require(m["limitation_note"].strip() and m["leakage_status"] in {"MEASURED","UNVERIFIED_NOT_SEPARABLE","NOT_APPLICABLE_SUBSTITUTE"},"mixed source leakage/limitation not reported")
        if m["leakage_status"]=="MEASURED":ref(root,m["leakage_evidence"])
        bed=read_pcm(ref(root,m["bed"]),n)
        require(m["bed_provenance"].strip(),"mixed/substitute bed provenance missing")
        if mode=="authorized_recorded_substitute":
            ref(root,m["owner_substitute_approval"])
            require(m["leakage_status"]=="NOT_APPLICABLE_SUBSTITUTE","substitute leakage status mismatch")
        for i,(x,z) in enumerate(zip(bed,v)):
            expected=x+z
            require(-32768<=expected<=32767 and master[i]==expected,"master not exact declared bed + approved dialogue VO or clipped")
    ready=(mode=="independent_source_stems" or mode=="authorized_recorded_substitute" or m["leakage_status"]=="MEASURED")
    return {"subtitle":subtitle,"voice_sha256":digest(voice),"stem_mode":mode,"source_bgm_sfx_claim":m["claim_unchanged_source_bgm_sfx"],"audio_candidate_ready":ready,
            "delivery_language":lang,"dialogue_script_sha256":digest(script),"policy_bound_to_job":bool(policy),"production_provenance":provenance,
            "technical_audio":"exact master/voice clock, SRT bounds and declared stem parity checks", "perceptual_listening":m["perceptual_listening"],
            "manual_limits":"No automatic proof of spoken language, rights, semantic stem independence, laughter/dialogue leakage or intelligibility."}
