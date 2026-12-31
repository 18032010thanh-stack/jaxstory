"""Jax Family policy. Evidence validation, not a detector of voices, recordings or actor intent."""
import hashlib,re,json
from pathlib import Path

EN_MODE="english_family_default"
HISTORIC_MODE="historic_vi_explicit"
FAMILY_VI_MODE="vietnamese_family_owner_explicit"
POLICY="recorded_or_authorized_audio_only_v1"
GIT_SHA=re.compile(r"[0-9a-f]{40}")
LEGACY_VI_SYSTEM="5f257f28e6833b210ae042c80d502872d387d43d"
ROLES={"redhead_older_main","older_black_hair_son","younger_black_hair_brother","muscular_dad","supporting_student","other"}
REDHEAD_OUTFIT={"outer":"red_black_streetwear_jacket","inner":"black_shirt","necklace":"star","pants":"jeans"}

def need(c,why):
    if not c:raise ValueError(why)
def digest(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
    return h.hexdigest()

def checked_ref(root,r):
    name=r["path"];p=root
    need(isinstance(name,str) and name and Path(name).as_posix()==name and not Path(name).is_absolute() and
         ".." not in Path(name).parts and "\\" not in name,"unsafe policy evidence path")
    for k in Path(name).parts:
        p=p/k;need(not p.is_symlink(),"policy evidence may not be symlink")
    need(p.is_file() and digest(p)==r["sha256"],"policy evidence missing or changed")
    return p
def locked_ref(root,r,deps):
    need(r["path"] in deps,"policy evidence omitted from locked checkpoint inputs")
    return checked_ref(root,r)

def fixture(s):
    return s.get("synthetic_fixture") is True and s["resolution"]==[96,160]

def language(root,c,s,deps):
    """Pin actual dialogue and episode-specific owner language approval; English remains default."""
    pol=c.get("language_policy")
    need(isinstance(pol,dict),"missing production language policy; English is default")
    lc=c["project"]["lifecycle"]
    mode=pol["mode"]
    if mode==EN_MODE:
        lang="en"
    elif mode==HISTORIC_MODE:
        need(lc=="historic" and pol["episode_id"]==s["episode"] and pol["historic_system_commit"]==LEGACY_VI_SYSTEM and
             pol["why"].strip(),"Vietnamese not allowed by default; explicit historic episode exception required")
        locked_ref(root,pol["owner_approval"],deps)
        lang="vi"
    elif mode==FAMILY_VI_MODE:
        need(c["project"]["id"]=="jax_family" and lc=="new" and pol["episode_id"]==s["episode"] and
             isinstance(pol.get("why"),str) and pol["why"].strip(),"Vietnamese Family override requires new-family exact episode")
        approval=json.loads(locked_ref(root,pol["owner_approval"],deps).read_text())
        need(approval.get("schema")==1 and approval.get("scope")=="episode_specific_owner_language_override" and
             approval.get("project_id")=="jax_family" and approval.get("episode_id")==s["episode"] and
             approval.get("source_sha256")==c["source_sha256"] and re.fullmatch(r"[0-9a-f]{64}",c["source_sha256"]) and
             approval.get("script")==approval.get("voice")==approval.get("subtitle")=="vi" and
             isinstance(approval.get("owner_message_ref"),str) and approval["owner_message_ref"].strip() and
             isinstance(approval.get("decision"),str) and approval["decision"].strip(),
             "owner Vietnamese approval must bind exact source, episode and all language fields")
        lang="vi"
    else:raise ValueError("unknown production language policy")
    if c["project"]["id"]=="jax_family" and lc=="new":
        need(mode in {EN_MODE,FAMILY_VI_MODE},"new Family requires English default or exact owner-approved Vietnamese episode")
    need(pol["script"]==pol["voice"]==pol["subtitle"]==lang,"script/voice/subtitle language must match locked policy")
    script_ref=c["dialogue_script"]
    locked_ref(root,script_ref,deps)
    need(c["script_language_review"].strip(),"actual script language review missing")
    return {"mode":mode,"delivery_language":lang,"dialogue_script_sha256":script_ref["sha256"],
            "project_id":c["project"]["id"],"lifecycle":lc,"synthetic_fixture":fixture(s),
            **({"owner_language_approval_sha256":pol["owner_approval"]["sha256"]} if mode==FAMILY_VI_MODE else {})}

def family_roles(root,c,s,deps):
    project=c["project"];src,tgt,mp=c["source_roles"],c["targets"],c["mapping"]
    if project["id"]!="jax_family":return
    need(project["branch"]=="jax-family" and GIT_SHA.fullmatch(project["commit"]),"pin canonical jax-family branch and exact verified commit")
    need(project["lifecycle"] in {"new","historic"},"bad family lifecycle")
    locked_ref(root,project["canonical_donor_evidence"],deps)
    for key,r in src.items():
        need(r["family_role"] in ROLES and isinstance(r["story_lead"],bool),"source family role unidentified")
        need(r["whole_source_role_rationale"].strip(),"black-haired identity/lead requires full-source role evidence, not technical object name")
        locked_ref(root,r["role_evidence"],deps)
    donor_roles={r["source_actor_id"]:r["family_role"] for r in src.values()}
    for key,t in tgt.items():
        need(t["family_role"] in ROLES and t["canonical_actor_id"].strip(),"target canonical family identity missing")
        if t["donor_source_actor_id"] is not None:
            need(t["family_role"]==donor_roles[t["donor_source_actor_id"]],"target donor family identity mislabeled; older/younger are distinct")
        need(t["story_assignment"].strip(),"target narrative assignment missing")
    need(len({t["canonical_actor_id"] for t in tgt.values()})==len(tgt),"canonical family actors must remain distinct")
    # Only one of each known family person; multiple supporting students are fine.
    for r in ROLES-{"other","supporting_student"}:
        need(sum(t["family_role"]==r for t in tgt.values())<=1 and sum(x["family_role"]==r for x in src.values())<=1,"duplicate family identities")
    leads=[r for r,x in src.items() if x["story_lead"]]
    need(len(leads)==1,"identify exact story lead from whole source")
    lead=leads[0];lead_src=src[lead]["family_role"];lead_tgt=tgt[mp[lead]["actor"]]["family_role"]
    # Main Redhead is older brother. A technical actor named Lead is never evidence of the younger brother.
    need(lead_tgt=="redhead_older_main" and mp[lead]["actor"]=="Redhead" and tgt[mp[lead]["actor"]]["canonical_actor_id"]=="Redhead","default family main actor is exact Redhead older brother ID")
    if lead_src not in {"older_black_hair_son","redhead_older_main"}:
        ov=c.get("explicit_other_source_lead_recast")
        need(isinstance(ov,dict) and ov["source_role"]==lead and ov["rationale"].strip(),"not the older black-haired son; do not auto-cast younger/other Lead")
        locked_ref(root,ov["owner_approval"],deps)
    for r,info in src.items():
        target=tgt[mp[r]["actor"]]
        if info["family_role"]=="younger_black_hair_brother" and not (r==lead and c.get("explicit_other_source_lead_recast")):
            need(target["family_role"]=="younger_black_hair_brother","younger brother is a distinct actor; do not replace or relabel")
        if target["family_role"]=="redhead_older_main":
            need(target["story_assignment"]=="lead" and target["outfit_elements"]==REDHEAD_OUTFIT,"Redhead requires red-black jacket, black inner shirt, star necklace and jeans")
            need(not target.get("identity_overrides"),"Redhead hair/skin/face/native rig locked; garment is not identity permission")
            locked_ref(root,target["outfit_witness"],deps)
        if info["family_role"]=="muscular_dad":
            need(target["family_role"]=="muscular_dad","muscular Dad identity changed")
    teacher=project.get("teacher_existing_recast")
    if teacher:
        need(teacher["policy"]=="preserve_existing_recast" and teacher["old_technical_lead_role"]=="supporting_student" and
             teacher["preserve_swapped_seats"] is True and teacher["preserve_new_books"] is True and teacher["recast_again"] is False,
             "Teacher already-swapped roles/seats/books must not be recast again")
        locked_ref(root,teacher["canonical_stage_evidence"],deps)
        old=teacher["old_technical_lead_actor_id"]
        need(any(t["canonical_actor_id"]==old and t["story_assignment"]=="supporting_student" and t["family_role"] not in {"redhead_older_main","younger_black_hair_brother"} for t in tgt.values()),
             "Teacher old technical Lead must be supporting student, not younger brother/main Redhead")

def audio_provenance(root,m,required,source_sha,fixture_test):
    """Strict allowlist + verifiable files. Test-only signals never eligible for a production asset."""
    need("audio_provenance" in m,"audio provenance mandatory; no procedural/code-generated music/SFX")
    p=m["audio_provenance"]
    need(p["policy"]==POLICY and set(p["components"])==set(required),"incomplete audio provenance/unknown components")
    need(m.get("fixture_test_only",False) is fixture_test,"synthetic audio is test-only, never production")
    need(p["generation_policy"]=="no_procedural_or_code_generated_music_sfx","procedural/code-generated music/SFX banned")
    for key,asset in p["components"].items():
        expected=m[key]
        need(asset["asset"]==expected,"provenance not bound to actual audio component")
        checked_ref(root,asset["asset"])
        origin=asset["origin"]
        if fixture_test:
            need(origin=="synthetic_fixture_test_only","test fixture must be clearly marked")
            continue
        allowed={"user_supplied_source","licensed_existing_recording"}
        if key=="voice":allowed|={"approved_speech_tool","actual_recorded_voice"}
        need(origin in allowed,"unapproved or procedural/code-generated audio provenance")
        need(asset["procedural_or_code_generated"] is False and asset["note"].strip(),"procedural/code-generated music/SFX banned")
        steps=asset["derivation_steps"]
        need(isinstance(steps,list) and set(steps)<={"trim","mix","retime","separate","convert","none"},"audio may be edited/converted, not composed or synthesized by code")
        acquisition={"user_supplied_source":"user_supplied_or_authorized_connected_file","licensed_existing_recording":"licensed_authorized_existing_file",
                     "approved_speech_tool":"owner_approved_speech_tool","actual_recorded_voice":"actual_recording_with_permission"}
        need(asset["acquisition"]==acquisition[origin],"unverified audio acquisition")
        checked_ref(root,asset["rights_evidence"])
        need(asset["input_recordings"],"actual source recording inputs required")
        for file in asset["input_recordings"]:checked_ref(root,file)
        if origin=="user_supplied_source":need(asset["source_sha256"]==source_sha,"source audio provenance not bound to supplied original")
        if origin=="approved_speech_tool":checked_ref(root,asset["owner_speech_approval"])
        if origin=="licensed_existing_recording":need(asset["license_note"].strip(),"actual recording license missing")
    if not fixture_test and m["stem_mode"]=="independent_source_stems":
        need(all(p["components"][k]["origin"]=="user_supplied_source" for k in ("bgm","sfx")),"original stem parity requires authorized user-supplied source")
    return {"policy":POLICY,"fixture_test_only":fixture_test,"production_audio_eligible":not fixture_test}
