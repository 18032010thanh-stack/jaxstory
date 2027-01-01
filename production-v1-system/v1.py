#!/usr/bin/env python3
"""V1 scene ledger: exact source clock, immutable attempt, committed chunks and recovery."""
import argparse, bisect, contextlib, fcntl, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time, uuid
from fractions import Fraction
from pathlib import Path
import style_guard as style
import family_policy as family
import runner_policy as runners
import cinematic_guard as cinema

HERE = Path(__file__).resolve().parent
HELPER = HERE.parent / "production-assets/tools/frame-receipt/frame_receipt.py"
PAT = r"render_(?P<frame>\d{8})\.png"
SHA = re.compile(r"[0-9a-f]{64}")
SLUG = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}")
SCHEMA = 1

def must(condition, message):
    if not condition:
        raise ValueError(message)

def read(path):
    return json.loads(path.read_text())

def digest(p):
    must(p.is_file() and not p.is_symlink(), f"missing/nonregular file: {p.name}")
    h = hashlib.sha256()
    with p.open("rb") as f:
        for block in iter(lambda: f.read(1024*1024), b""):
            h.update(block)
    return h.hexdigest()

def data_bytes(d):
    return (json.dumps(d, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode()

def fresh(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False, prefix=".stage-") as f:
        temp = Path(f.name)
        try:
            f.write(data_bytes(data)); f.flush(); os.fsync(f.fileno())
            os.link(temp, path)
        finally:
            temp.unlink(missing_ok=True)

def safe(root, name):
    must(type(name) is str and name and "\\" not in name, "invalid relative path")
    p = Path(name)
    must(not p.is_absolute() and not any(x in {".", ".."} for x in name.split("/"))
         and p.as_posix() == name and p.parts, "noncanonical relative path")
    cur = root
    for part in p.parts:
        cur = cur / part
        must(not cur.is_symlink(), f"symlink not allowed: {name}")
    return cur

def ranges(nums):
    out = []
    for n in sorted(nums):
        if out and n == out[-1][1]+1:
            out[-1][1] = n
        else:
            out.append([n,n])
    return out

def cmd_json(argv):
    return json.loads(subprocess.check_output(argv, text=True))

def source(video, out):
    h = digest(video)
    data = cmd_json(["ffprobe","-v","error","-select_streams","v:0","-show_streams","-show_frames",
                     "-show_entries","stream=time_base,avg_frame_rate,width,height:frame=best_effort_timestamp,duration,pkt_duration",
                     "-of","json",str(video.resolve())])
    st, = data["streams"]
    fr = data["frames"]
    pts = [int(x["best_effort_timestamp"]) for x in fr]
    must(pts and all(a < b for a,b in zip(pts,pts[1:])), "source PTS absent, duplicated or out of order")
    tb = Fraction(st["time_base"])
    must(tb > 0, "invalid source timebase")
    observed = fr[-1].get("duration", fr[-1].get("pkt_duration"))
    if not observed or int(observed) <= 0:
        gaps = {b-a for a,b in zip(pts,pts[1:])}
        must(len(gaps)==1, "last-frame duration ambiguous; supply verified source timing")
        observed = gaps.pop()
    duration = (pts[-1] + int(observed) - pts[0])*tb
    count = -(-duration.numerator*30//duration.denominator)
    relative = [(p-pts[0])*tb for p in pts]
    map30 = [bisect.bisect_right(relative,Fraction(k,30))-1 for k in range(count)]
    must(digest(video)==h, "source changed while probing")
    result = {"schema":SCHEMA,"source_sha256":h,"time_base":str(tb),
              "source_average_fps":st["avg_frame_rate"],"source_size":[st["width"],st["height"]],
              "source_pts":pts,"source_last_duration_ticks":int(observed),"source_duration":str(duration),
              "output_fps":"30/1","output_to_source_ordinal":map30,
              "note":"zero-based ordinals; hold previous source image at output time; no optical interpolation; original beginning rebased to output zero"}
    fresh(out,result)
    return {"source_frames":len(fr),"output_frames":count,"source_duration":str(duration),"sha256":h}

@contextlib.contextmanager
def locked(root):
    must(root.is_dir() and not root.is_symlink(), "job directory must exist and not be a symlink")
    with safe(root,".run.lock").open("a") as f:
        fcntl.flock(f,fcntl.LOCK_EX)
        yield

def exe(name):
    path = shutil.which(name)
    must(path is not None, f"{name} unavailable")
    return Path(path).resolve()

def profile(spec, clock):
    must(spec["schema"]==SCHEMA, "bad spec schema")
    for k in ("episode","scene","attempt","backend"):
        must(isinstance(spec[k],str) and SLUG.fullmatch(spec[k]), f"invalid {k}")
    a,b = spec["output_ordinals"]
    must(type(a) is int and type(b) is int and 0 <= a <= b < len(clock["output_to_source_ordinal"]), "invalid output range")
    must(type(spec["blender_first_frame"]) is int and spec["blender_first_frame"] >= 0, "invalid Blender frame origin")
    # Owner 2027-01-01 explicitly requested reduced resolution for these four exact Family episodes.
    # Preserve the historical 1080 and fixture policies; all fresh owner-720 jobs use the exact scope below.
    owner720_sources={
        "family-four-dibs":"2b8f661399442f6fef6a902b858a7264b6a800c26d171317bed59f1d70e8ecdd",
        "SICK":"83d3294c50055bc69b656470f3f189dd805376127e070464fdddad441f42b17e",
        "DadGotHateComments":"682101c351c8b339fd4f8a5fe6ecded9879919c95203793a52a561416764ca2c",
        "family-spelling":"05acb9d2396d2bfea2790c73658cde6716e25ed40852de3a5a9be644bdb1d7fb",
    }
    owner720=(spec.get("resolution_policy")=="family_four_owner_720_20270101" and
              spec.get("workflow")=="stylized_stages" and spec.get("stage") in {"V1.1","V1.2"} and
              spec.get("execution_policy")=="github_actions_only" and not spec.get("synthetic_fixture") and
              spec.get("episode") in owner720_sources and clock.get("source_sha256")==owner720_sources[spec["episode"]])
    must((spec["resolution"] == [720,1280] if owner720 else spec["resolution"] == [1080,1920]) or
         (spec.get("synthetic_fixture") is True and spec["resolution"] == [96,160]), "V1 resolution must match the exact owner-approved production profile")
    must(spec.get("resolution_policy")!="family_four_owner_720_20270101" or owner720,"owner-720 scope does not match exact allowed source episode")
    must(spec["engine"] in {"BLENDER_WORKBENCH","CYCLES","BLENDER_EEVEE_NEXT"}, "engine missing or unknown")
    must(clock["schema"]==SCHEMA and clock["output_fps"]=="30/1" and SHA.fullmatch(clock["source_sha256"]), "bad source clock")
    return a,b

def tools(render=True):
    import PIL
    return {"python_tool":digest(Path(__file__).resolve()),"worker":digest(HERE/"blender_worker.py"),
            "pinned_receipt_helper":digest(HELPER),**({"blender_binary":digest(exe("blender"))} if render else {}),
            "pillow_version":PIL.__version__,"style_guard":digest(HERE/"style_guard.py"),"style_collector":digest(HERE/"style_collect.py"),"family_policy":digest(HERE/"family_policy.py"),"runner_policy":digest(HERE/"runner_policy.py"),"cinematic_guard":digest(HERE/"cinematic_guard.py")}

def init(root):
    with locked(root):
        spec_file = safe(root,"spec.json")
        spec = read(spec_file)
        clock = read(safe(root,spec["source_clock"]))
        a,b = profile(spec,clock)
        if not family.fixture(spec):
            must(spec.get("execution_policy")=="github_actions_only" and spec["backend"].startswith("github-actions-"),"production backend must be GitHub Actions only")
            must(os.environ.get("GITHUB_ACTIONS")=="true" and os.environ.get("GITHUB_RUN_ID") and os.environ.get("GITHUB_REPOSITORY"),
                 "lock production job on authorized GitHub runner runtime, no cloud render fallback")
        names = ["spec.json",spec["source_clock"],spec["native_blend"],*spec["dependencies"]]
        must(len(set(names))==len(names) and all(n not in {"job.json",".run.lock"} and
             not n.startswith(("chunks/","staging/","review/")) for n in names), "invalid or duplicate immutable input path")
        style_state=style.validate(root,spec,clock)
        inventory = {n:digest(safe(root,n)) for n in names}
        job = {"schema":SCHEMA,"spec":spec,"files":inventory,"tools":tools(),
               "scope":"exact raw attempt lineage; art/physical QA is separate"}
        if style_state is not None:job["style_state"]={k:v for k,v in style_state.items() if k!="fixed"}
        fresh(safe(root,"job.json"),job)
        return {"job_sha256":digest(root/"job.json"),"first":a,"last":b}

def load_job(root, verify_tools=False):
    j = read(safe(root,"job.json")); s = j["spec"]
    must(j["schema"]==SCHEMA, "unsupported job")
    for n,h in j["files"].items():
        must(digest(safe(root,n))==h, f"changed immutable input: {n}; create new attempt")
    must(read(safe(root,"spec.json"))==s, "spec differs from lock")
    clock=read(safe(root,s["source_clock"]))
    profile(s,clock)
    state=style.validate(root,s,clock)
    if state is not None:must(j["style_state"]=={k:v for k,v in state.items() if k!="fixed"},"stylized lock mismatch")
    if verify_tools:
        must(j["tools"]==tools(), "renderer/worker/tool identity changed; no automatic resume")
    else:
        must({k:v for k,v in j["tools"].items() if k!="blender_binary"}==tools(render=False),
             "receipt/worker/tool identity changed; use pinned tooling")
    return j

def receipt_call(action, root, directory, low, high):
    p = subprocess.run([sys.executable,str(HELPER),action,"--lock",str(root/"job.json"),
                "--folder",str(directory),"--receipt",str(directory/"receipt.json"),
                "--first",str(low),"--last",str(high),"--pattern",PAT,"--kind","raw"],
                text=True,capture_output=True)
    must(p.returncode==0, f"frame receipt {action} failed: {p.stderr.strip()} {p.stdout.strip()}")
    result=json.loads(p.stdout)
    if action=="verify":
        must(result["complete"] and not result["untrusted_extra"], "incomplete or unexpected frame receipt")
    return result

def scan(root,job,deep=False):
    lo,hi = job["spec"]["output_ordinals"]
    verified = {}
    chunks = safe(root,"chunks")
    if chunks.exists():
        lock_sha=digest(root/"job.json")
        for d in sorted(chunks.iterdir()):
            must(d.is_dir() and not d.is_symlink(), "unexpected non-directory in committed chunks")
            dpath = safe(root,d.relative_to(root).as_posix())
            r = read(safe(dpath,"receipt.json"))
            a,b=r["first"],r["last"]
            must(lo<=a<=b<=hi and re.fullmatch(rf"{a:08d}-{b:08d}-[0-9a-f]{{12}}",d.name), "invalid committed chunk range/name")
            files={f"render_{n:08d}.png" for n in range(a,b+1)}
            optional={"receipt.json","blender.log","carry-evidence.json","runner-evidence.json"}
            must({x.name for x in d.iterdir()}-optional==files, "unexpected/absent chunk file")
            must(all(not x.is_symlink() and x.is_file() for x in d.iterdir()), "nonregular chunk content")
            must(r["schema"]==1 and r["kind"]=="raw" and r["lock_sha256"]==lock_sha and
                 r["pattern"]==PAT and r["recorded_count"]==b-a+1 and not r["missing_at_record"] and
                 set(r["frames"])=={str(n) for n in range(a,b+1)},"frame receipt identity/range mismatch")
            if deep: receipt_call("verify",root,d,a,b)
            for n in range(a,b+1):
                must(n not in verified, f"duplicate committed ordinal {n}")
                row=r["frames"][str(n)]
                must([row["width"],row["height"]]==job["spec"]["resolution"] and
                     SHA.fullmatch(row["decoded_rgb_sha256"]), "frame dimensions or RGB digest differ from lock")
                fname=f"render_{n:08d}.png"
                f=safe(d,fname)
                must(row["file"]==fname and f.stat().st_size==row["bytes"] and digest(f)==row["file_sha256"],
                     f"recorded frame corrupt/changed: ordinal {n}")
                verified[n]=(f,row)
    return verified, sorted(set(range(lo,hi+1))-set(verified))

def plan(root,deep=False):
    with locked(root):
        j=load_job(root); ok,miss=scan(root,j,deep)
        return {"job_sha256":digest(root/"job.json"),"verified":len(ok),"missing":ranges(miss),"complete":not miss,
                "verification":"file_sha256+decoded_rgb" if deep else "file_sha256_against_verified_receipt",
                "abandoned_staging_ignored":len(list(safe(root,"staging").glob("*")))}

def run_render(root,threads,limit,only,runner_plan=None,shard=None,runner_proof=None):
    must(1<=threads<=64 and limit>=0, "invalid threads/limit")
    with locked(root):
        j=load_job(root,verify_tools=True); existing,miss=scan(root,j)
        synthetic=family.fixture(j["spec"])
        binding=None;allowed=set(miss)
        if not synthetic or any((runner_plan,shard,runner_proof)):
            must(runner_plan and shard and runner_proof,"production render requires authorized GitHub runner plan, shard and proof; no cloud fallback")
            binding,allowed=runners.binding(runner_plan,shard,runner_proof,digest(root/"job.json"),j["spec"]["output_ordinals"],synthetic)
            bind=safe(root,"runner-binding.json")
            if bind.exists():must(read(bind)==binding,"cannot resume shard on different unverified runner context")
            else:
                must(not existing,"runner shard must start from clean immutable job")
                fresh(bind,binding)
            must(set(existing)<=allowed,"worker has out-of-scope/overlapping frames")
        requested=set(miss)&allowed
        if only:
            lo,hi=j["spec"]["output_ordinals"]
            requested=set()
            for part in only:
                m=re.fullmatch(r"(\d+):(\d+)",part)
                must(m is not None,"--only must be inclusive START:END")
                a,b=map(int,m.groups())
                must(lo<=a<=b<=hi,"--only outside job")
                requested.update(range(a,b+1))
            must(binding is None or requested<=allowed,"requested render outside authorized runner shard")
            requested.intersection_update(miss)
        batch=sorted(requested)
        if limit: batch=batch[:limit]
        if not batch:
            if binding and set(existing)==allowed:seal_runner(root,binding,existing)
            return {"rendered":0,"verified":len(existing),"missing":ranges(miss)}
        first,last=j["spec"]["output_ordinals"]; s=j["spec"]
        groups=ranges(batch)
        # One persistent Blender load per invocation; staged output never counts as complete.
        staging=safe(root,"staging"); staging.mkdir(exist_ok=True)
        stage=Path(tempfile.mkdtemp(prefix="batch-",dir=staging))
        started=time.monotonic()
        with (stage/"blender.log").open("wb") as log:
            proc=subprocess.run([str(exe("blender")),"--disable-autoexec","-b",str(safe(root,s["native_blend"])),
                       "-t",str(threads),"--python-exit-code","1","--python",str(HERE/"blender_worker.py"),
                       "--",str(root/"job.json"),str(stage),json.dumps(groups)],stdout=log,stderr=subprocess.STDOUT)
        must(proc.returncode==0, f"Blender exit {proc.returncode}; staged files are untrusted ({stage.name})")
        load_job(root,verify_tools=True)  # any mid-render input change invalidates staged output
        c=safe(root,"chunks"); c.mkdir(exist_ok=True)
        delivered=[]
        for a,b in groups:
            d=stage/f"{a:08d}-{b:08d}"
            receipt_call("record",root,d,a,b)
            receipt_call("verify",root,d,a,b)
            rows=read(d/"receipt.json")["frames"]
            must(all([r["width"],r["height"]]==s["resolution"] for r in rows.values()),"wrong staged dimensions")
            shutil.copyfile(stage/"blender.log",d/"blender.log")
            destination=c/f"{a:08d}-{b:08d}-{uuid.uuid4().hex[:12]}"
            d.rename(destination)
            delivered.append(destination.name)
        shutil.rmtree(stage)
        if binding:
            all_frames,_=scan(root,j)
            if set(all_frames)==allowed:seal_runner(root,binding,all_frames)
        return {"rendered":len(batch),"verified":len(existing)+len(batch),"missing":ranges(set(miss)-set(batch)),
                "seconds":round(time.monotonic()-started,3),"threads":threads,"committed":delivered}

def seal_runner(root,binding,frames):
    receipt=runners.seal(binding,{k:v[1] for k,v in frames.items()})
    dst=safe(root,"runner-receipt.json")
    if dst.exists():must(read(dst)==receipt,"worker receipt changed")
    else:fresh(dst,receipt)
    return receipt

def runner_provenance(root,j,frames):
    if family.fixture(j["spec"]):return {}
    job_sha=digest(root/"job.json");origins={}
    for n,(f,row) in frames.items():
        p=safe(f.parent,"runner-evidence.json")
        must(p.is_file(),"actual provider-verified GitHub aggregate evidence missing; do not release local/raw worker output")
        data=read(p);o=data["origins"][str(n)]
        must(data["job_sha256"]==job_sha and o["provider"]=="github_actions" and not o["fixture_test_only"] and
             o["raw_sha256"]==row["file_sha256"] and all(SHA.fullmatch(o[k]) for k in
                ("plan_sha256","provider_results_sha256","runner_receipt_sha256","provider_readback_sha256","artifact_readback_sha256","common_rgb_witness")),
             "frame GitHub provenance missing/changed")
        prev=o["original_job_sha256"]
        for link in o.get("carry_chain",[]):
            must(link["old_job_sha256"]==prev and SHA.fullmatch(link["approval_sha256"]),"broken GitHub carry lineage")
            prev=link["new_job_sha256"]
        must(prev==job_sha,"GitHub evidence belongs to another job")
        origins[n]=o
    return origins

def runner_partition(root,capacity,out,workers,scope):
    with locked(root):
        j=load_job(root);ok,miss=scan(root,j)
        if ok:runner_provenance(root,j,ok)
        only=None
        if scope:
            only=[]
            for part in scope:
                m=re.fullmatch(r"(\d+):(\d+)",part);must(m,"runner --only inclusive START:END")
                only.append(list(map(int,m.groups())))
        p=runners.make_plan(digest(root/"job.json"),j["spec"]["output_ordinals"],miss,capacity,workers,family.fixture(j["spec"]),only)
        fresh(out,p);return {"plan_sha256":digest(out),"shards":p["shards"],"status":p["status"]}

def runner_aggregate(root,plan_file,results_file,shard_dirs):
    p=read(plan_file);names=sorted(p["shards"])
    must(len(names)==len(shard_dirs) and len(set(shard_dirs))==len(names) and root not in shard_dirs,"one distinct authorized worker directory per shard")
    with contextlib.ExitStack() as e:
        for d in sorted([root,*shard_dirs]):e.enter_context(locked(d))
        j=load_job(root);ok,miss=scan(root,j);h=digest(root/"job.json");fixture=family.fixture(j["spec"])
        if ok:runner_provenance(root,j,ok)
        need=runners.check_plan(p,h,j["spec"]["output_ordinals"],fixture)
        must(need<=set(miss),"duplicate/overlapping aggregate outputs already committed")
        receipts={};all_rows={}
        for name,d in zip(names,shard_dirs):
            wj=load_job(d);must(digest(d/"job.json")==h,"worker native/tool/render job differs")
            raw,_=scan(d,wj,deep=True)
            rp=safe(d,"runner-receipt.json");r=read(rp);b=read(safe(d,"runner-binding.json"))
            must(r==runners.seal(b,{k:v[1] for k,v in raw.items()}),"worker receipt missing/different actual raw")
            receipts[name]={**r,"receipt_sha256":digest(rp)};all_rows[name]=raw
        owner,origins=runners.verify_provider_results(plan_file,results_file,receipts,h,j["spec"]["output_ordinals"],fixture)
        chunks=safe(root,"chunks");chunks.mkdir(exist_ok=True)
        staging=safe(root,"staging");staging.mkdir(exist_ok=True)
        stage=Path(tempfile.mkdtemp(prefix="github-aggregate-",dir=staging))
        try:
            for a,b in ranges(need):
                d=stage/f"{a:08d}-{b:08d}";d.mkdir()
                for i in range(a,b+1):
                    f,row=all_rows[owner[i]][i];copy_verified(f,d/f"render_{i:08d}.png",row["file_sha256"])
                receipt_call("record",root,d,a,b);receipt_call("verify",root,d,a,b)
                fresh(d/"runner-evidence.json",{"schema":1,"job_sha256":h,"origins":{str(i):origins[i] for i in range(a,b+1)}})
            for a,b in ranges(need):(stage/f"{a:08d}-{b:08d}").rename(chunks/f"{a:08d}-{b:08d}-{uuid.uuid4().hex[:12]}")
            return {"aggregated":len(need),"missing":ranges(set(miss)-need),"independent_shards":len(names),"fixture_test_only":fixture,
                    "status":"provider proof consistency and actual RGB witness verified; not proof of external identity if supplied evidence false"}
        finally:shutil.rmtree(stage)

def copy_verified(src,dst,h):
    dst.parent.mkdir(parents=True,exist_ok=True)
    must(digest(src)==h,"copy input hash changed")
    with tempfile.NamedTemporaryFile(dir=dst.parent,delete=False,prefix=".copy-") as f:
        tmp=Path(f.name)
        try:
            with src.open("rb") as inp: shutil.copyfileobj(inp,f)
            f.flush(); os.fsync(f.fileno())
            must(digest(tmp)==h,"staged copy hash mismatch")
            os.link(tmp,dst)
        finally:
            tmp.unlink(missing_ok=True)

def checkpoint(root,store,snapshot):
    must(SLUG.fullmatch(snapshot),"invalid snapshot")
    must(not store.is_relative_to(root) and not root.is_relative_to(store),"checkpoint store must be separate from job")
    store.mkdir(parents=True,exist_ok=True)
    with locked(root),locked(store):
        j=load_job(root); ok,miss=scan(root,j)
        files={"job.json",*j["files"]}
        for n in ("runner-binding.json","runner-receipt.json"):
            if safe(root,n).exists():files.add(n)
        for d in {p.parent for p,_ in ok.values()}:
            files.update(p.relative_to(root).as_posix() for p in d.iterdir())
        hashes={}
        objects=0
        for n in sorted(files):
            p=safe(root,n); h=digest(p)
            obj=safe(store,f"objects/{h}")
            if not obj.exists():
                copy_verified(p,obj,h); objects+=1
            must(digest(obj)==h,"checkpoint object corrupt")
            hashes[n]={"sha256":h,"bytes":p.stat().st_size}
        summary={"schema":SCHEMA,"job_sha256":digest(root/"job.json"),"files":hashes,"verified":len(ok),
                 "missing":ranges(miss),"storage":"local staging only; authorized external upload/readback is a separate operation"}
        manifest=safe(store,f"snapshots/{snapshot}.json")
        fresh(manifest,summary)
        return {"snapshot":snapshot,"manifest_sha256":digest(manifest),"new_objects":objects,"verified":len(ok),"missing":ranges(miss)}

def restore(store,snapshot,dst,expected_sha):
    must(SLUG.fullmatch(snapshot) and SHA.fullmatch(expected_sha),"invalid snapshot or expected digest")
    must(not dst.exists() and not dst.is_relative_to(store),"restore destination must be a new directory outside store")
    manifest=safe(store,f"snapshots/{snapshot}.json")
    must(digest(manifest)==expected_sha,"snapshot manifest digest mismatch")
    s=read(manifest)
    must(s["schema"]==SCHEMA and "job.json" in s["files"],"invalid checkpoint")
    dst.parent.mkdir(parents=True,exist_ok=True)
    stage=Path(tempfile.mkdtemp(prefix=".restore-",dir=dst.parent))
    try:
        for name,row in s["files"].items():
            h=row["sha256"]
            must(SHA.fullmatch(h),"invalid object digest")
            p=safe(store,f"objects/{h}")
            must(p.stat().st_size==row["bytes"],"checkpoint size mismatch")
            copy_verified(p,safe(stage,name),h)
        result=plan(stage)
        must(result["job_sha256"]==s["job_sha256"] and result["verified"]==s["verified"] and
             result["missing"]==s["missing"],"restore verified scope differs from manifest")
        must(not dst.exists(),"destination appeared during restore")
        stage.rename(dst)
        return {**result,"snapshot_sha256":expected_sha,"storage":"verified bytes and clean-directory restore, not proof of external retention"}
    finally:
        if stage.exists(): shutil.rmtree(stage)

def carry_plan(previous,current,evidence=None):
    # It is deliberately advisory: a machine can verify hashes, not whether a producer
    # evaluated every cast, lighting, scene and dependency influence on the pixels.
    must(previous!=current, "different attempts required")
    with contextlib.ExitStack() as es:
        for path in sorted([previous,current]): es.enter_context(locked(path))
        old,new=load_job(previous),load_job(current)
        ok,_=scan(previous,old); current_ok,miss=scan(current,new)
        old_origins=runner_provenance(previous,old,ok);runner_provenance(current,new,current_ok)
        a,b=old["spec"],new["spec"]
        must(a.get("workflow","exact_v1")==b.get("workflow","exact_v1") and a.get("stage")==b.get("stage"),"carry across stage/mode forbidden")
        must(all(a[k]==b[k] for k in ("episode","scene","backend","engine","resolution","output_ordinals","blender_first_frame")),
             "render context differs; carry disallowed")
        must(old["files"][a["source_clock"]]==new["files"][b["source_clock"]],"source clock differs")
        def states(root,j):
            name=j["spec"]["evaluated_states"]
            must(name in j["files"],"evaluated-state evidence not locked")
            d=read(safe(root,name))
            must(d["method"]=="loaded-evaluated-render-state-v1","unverified evidence type")
            return d["frame_states"]
        o,n=states(previous,old),states(current,new)
        candidate=[]
        for k in miss:
            h=o.get(str(k))
            if k in ok and isinstance(h,str) and SHA.fullmatch(h) and h==n.get(str(k)): candidate.append(k)
        if evidence is not None:
            e=read(evidence)
            h1,h2=digest(previous/"job.json"),digest(current/"job.json")
            must(e["old_job_sha256"]==h1 and e["new_job_sha256"]==h2 and
                 all(SLUG.fullmatch(e[k]) for k in ("independent_qa","root","producer")) and
                 len({e["independent_qa"],e["root"],e["producer"]})==3 and
                 e["loaded_state_equivalence_reviewed"] is True and e["basis_note"].strip(),
                 "carry approval not bound to these jobs or no independent review")
            approved=set()
            lo,hi=b["output_ordinals"]
            for l,r in e["ranges"]:
                must(type(l) is int and type(r) is int and lo<=l<=r<=hi,"invalid carry scope")
                chosen=set(range(l,r+1))
                must(not approved.intersection(chosen),"overlapping carry scope")
                must(all(i in ok and o.get(str(i)) and SHA.fullmatch(o[str(i)]) and o[str(i)]==n.get(str(i)) for i in chosen),
                     "changed or unknown loaded state in carry scope")
                anchors=[i for i in e["witness_ordinals"] if i in chosen and i in current_ok
                         and not (current_ok[i][0].parent/"carry-evidence.json").exists()]
                must(anchors and all(ok[i][1]["decoded_rgb_sha256"]==current_ok[i][1]["decoded_rgb_sha256"] for i in anchors),
                     "carry range missing exact freshly rendered RGB witness")
                approved.update(chosen)
            selected=set(candidate).intersection(approved)
            must(selected and approved.intersection(miss)==selected,"no eligible missing frames or unverified carry scope")
            staging=safe(current,"staging");staging.mkdir(exist_ok=True)
            stage=Path(tempfile.mkdtemp(prefix="carry-",dir=staging))
            c=safe(current,"chunks"); c.mkdir(exist_ok=True)
            try:
                for l,r in ranges(selected):
                    d=stage/f"{l:08d}-{r:08d}";d.mkdir()
                    for i in range(l,r+1):
                        f,row=ok[i]
                        copy_verified(f,d/f"render_{i:08d}.png",row["file_sha256"])
                    receipt_call("record",current,d,l,r)
                    receipt_call("verify",current,d,l,r)
                    fresh(d/"carry-evidence.json",{"old_job_sha256":h1,"new_job_sha256":h2,
                         "approval_sha256":digest(evidence),"reviewer":e["independent_qa"],"range":[l,r],
                         "old_raw_sha256":{str(i):ok[i][1]["file_sha256"] for i in range(l,r+1)},
                         "witnesses":e["witness_ordinals"],"approval":e,"old_signoffs_not_inherited":True})
                    if old_origins:
                        oo={}
                        for i in range(l,r+1):
                            o=json.loads(json.dumps(old_origins[i]));o.setdefault("carry_chain",[]).append({"old_job_sha256":h1,"new_job_sha256":h2,"approval_sha256":digest(evidence)})
                            oo[str(i)]=o
                        fresh(d/"runner-evidence.json",{"schema":1,"job_sha256":h2,"origins":oo})
                for l,r in ranges(selected):
                    (stage/f"{l:08d}-{r:08d}").rename(c/f"{l:08d}-{r:08d}-{uuid.uuid4().hex[:12]}")
                return {"carried":len(selected),"missing":ranges(set(miss)-selected),"status":"raw exact carry, scene review pending"}
            finally:
                shutil.rmtree(stage)
        return {"candidate_ranges":ranges(candidate),"render_required":ranges(set(miss)-set(candidate)),
                "status":"proposal only; no frame copied or approved",
                "requirements":"Independent QA must review actual loaded input equivalence, render current matching RGB witnesses and certify only unchanged ranges; no carry of old release approvals."}

def probe_video(path):
    p=cmd_json(["ffprobe","-v","error","-select_streams","v:0","-show_streams","-show_frames",
                "-show_entries","stream=width,height,time_base,avg_frame_rate:frame=best_effort_timestamp","-of","json",str(path)])
    st,=p["streams"]
    pts=[int(f["best_effort_timestamp"])*Fraction(st["time_base"]) for f in p["frames"]]
    must(pts and all(p==Fraction(i,30) for i,p in enumerate(pts)),"final picture PTS not exact CFR 30 from zero")
    return {"size":[st["width"],st["height"]],"frames":len(pts),"fps":"30/1"}

def decoded_hash(path):
    return subprocess.check_output(["ffmpeg","-v","error","-i",str(path),"-map","0:v:0",
                                    "-an","-c:v","rawvideo","-f","hash","-hash","sha256","-"],text=True).strip()

def media_audit(silent,av,frames,resolution):
    a,b=probe_video(silent),probe_video(av)
    must(a==b=={"size":resolution,"frames":frames,"fps":"30/1"},"output picture size/count mismatch")
    via=cmd_json(["ffprobe","-v","error","-select_streams","a","-show_entries","stream=sample_rate,channels,start_pts,duration_ts,time_base","-of","json",str(silent)])
    must(not via["streams"],"silent variant has audio")
    audio=cmd_json(["ffprobe","-v","error","-select_streams","a","-show_entries","stream=sample_rate,channels,start_pts,duration_ts,time_base","-of","json",str(av)])["streams"]
    st,=audio
    n=frames*1600
    must(int(st["sample_rate"])==48000 and st["channels"]==2 and st["start_pts"]==0
         and Fraction(st["duration_ts"])*Fraction(st["time_base"])*48000==n,"audio presentation clock mismatch")
    pcm=subprocess.check_output(["ffmpeg","-v","error","-i",str(av),"-map","0:a:0","-acodec","pcm_s16le","-f","s16le","-"])
    must(n*4 <= len(pcm) <= (n+1023)*4,"unexpected decoded AAC length")
    h=decoded_hash(silent)
    must(h==decoded_hash(av),"mute and AV decoded pictures differ")
    return {**a,"decoded_video_hash":h,"audio_presentation_samples":n,"aac_decoded_padding_samples":len(pcm)//4-n,
            "mute_sha256":digest(silent),"av_sha256":digest(av),"perceptual_audio":"not evaluated by this tool",
            "visual_approval":"not evaluated by this tool"}

def encode_picture(frames,silent,log,subtitle=False):
    p=subprocess.Popen(["ffmpeg","-hide_banner","-v","warning","-nostdin","-f","image2pipe","-framerate","30",
        "-c:v","png","-i","-","-an",*(["-vf","subtitles=captions.srt"] if subtitle else []),"-c:v","libx264","-pix_fmt","yuv420p","-preset","fast","-crf","18",
        "-threads","2","-video_track_timescale","30000","-movie_timescale","48000","-movflags","+faststart",str(silent)],
        stdin=subprocess.PIPE,stdout=log,stderr=log,cwd=silent.parent)
    try:
        with p.stdin:
            for f in frames:
                with f.open("rb") as b: shutil.copyfileobj(b,p.stdin)
    finally:
        code=p.wait()
    must(code==0,"picture encode failed")

def picture(root,out):
    must(not out.exists() and not out.is_relative_to(root),"picture needs a new directory outside job")
    with locked(root):
        j=load_job(root); ok,miss=scan(root,j,deep=True)
        runner_provenance(root,j,ok)
        must(not miss,"scene is incomplete")
        frames=[ok[k][0] for k in sorted(ok)]
        out.parent.mkdir(parents=True,exist_ok=True)
        stage=Path(tempfile.mkdtemp(prefix=".picture-",dir=out.parent))
        try:
            mp4=stage/"scene-mute.mp4"
            with (stage/"encode.log").open("wb") as log: encode_picture(frames,mp4,log)
            p=probe_video(mp4)
            must(p=={"size":j["spec"]["resolution"],"frames":len(frames),"fps":"30/1"},"scene video clock mismatch")
            p.update({"job_sha256":digest(root/"job.json"),"scene_video_sha256":digest(mp4),
                      "output_ordinals":j["spec"]["output_ordinals"],"status":"actual scene picture; independent review pending"})
            fresh(stage/"picture-receipt.json",p)
            must(not out.exists(),"scene output appeared during encode")
            stage.rename(out)
            return p
        finally:
            if stage.exists(): shutil.rmtree(stage)

def compose(roots,wav,out,audio_evidence=None,scene_reviews=None):
    must(len(set(roots))==len(roots) and not out.exists(),"unique scene jobs and new output dir required")
    must(all(not out.is_relative_to(p) for p in roots),"episode output separate from attempts")
    with contextlib.ExitStack() as e:
        for p in sorted(roots): e.enter_context(locked(p))
        jobs=[load_job(p) for p in roots]
        specs=[j["spec"] for j in jobs]
        mode={s.get("workflow","exact_v1") for s in specs}
        must(len(mode)==1,"mixed production modes")
        styled=mode=={style.MODE}
        tests={family.fixture(s) for s in specs}
        must(len(tests)==1,"test-only synthetic and production jobs cannot mix")
        synthetic=next(iter(tests))
        policies=[j.get("style_state",{}).get("audio_policy") for j in jobs]
        policy=policies[0]
        must(all(p==policy for p in policies),"different script/language/project policy")
        needs_audio_evidence=styled or not synthetic
        if needs_audio_evidence:
            must(policy and audio_evidence,"production/staged audio provenance and locked script language required")
        cinematic_report=None
        if styled:
            cinematic_report=cinema.review_episode([j["style_state"]["cinematic_report"] for j in jobs])
            must(all(s.get("stage")=="V1.2" for s in specs),"only final V1.2 may compose")
            must(len({j["style_state"]["contract_sha256"] for j in jobs})==1,"different source cast/story contracts")
            must(scene_reviews and len(scene_reviews)==len(jobs) and audio_evidence,"V1.2 needs QA scene reviews and audio evidence")
            for rp,root,j in zip(scene_reviews,roots,jobs):
                r=read(rp)
                must(r.get("status")=="SCENE_REVIEW_PASS" and r.get("job_sha256")==digest(root/"job.json") and r.get("stage")=="V1.2","scene review absent/stale")
                style.distinct(r["reviewers"])
                review_path=style.ref(rp.parent,r["review_ref"])
                expected=review_stage(root,review_path,None,False,existing_job=j)
                must(r==expected,"scene approval missing/stale actual current proof")
        else:
            must(not scene_reviews,"stylized scene reviews not applicable to exact historic workflow")
            if synthetic:must(not audio_evidence,"legacy synthetic fixture uses test-only signals, not production evidence")
        must(len({s["episode"] for s in specs})==1 and len({s["scene"] for s in specs})==len(roots),"one episode, unique scenes required")
        key=jobs[0]["files"][specs[0]["source_clock"]]
        resolution=specs[0]["resolution"]
        end=-1; frames=[]
        for root,j,s in zip(roots,jobs,specs):
            a,b=s["output_ordinals"]
            must(a==end+1 and s["resolution"]==resolution and j["files"][s["source_clock"]]==key,"scene seam gap/overlap or clock mismatch")
            ok,miss=scan(root,j)
            runner_provenance(root,j,ok)
            must(not miss,"missing actual scene frames")
            frames.extend(ok[k][0] for k in range(a,b+1));end=b
        clock=read(safe(roots[0],specs[0]["source_clock"]))
        must(len(frames)==len(clock["output_to_source_ordinal"]),"episode does not cover the entire source mapping")
        import wave
        with wave.open(str(wav),"rb") as v:
            must(v.getnchannels()==2 and v.getframerate()==48000 and v.getnframes()==len(frames)*1600 and
                 v.getsampwidth() in {2,3},"mix must be exact-duration 48 kHz stereo PCM16/24 WAV")
        mix_hash=digest(wav)
        ae=style.audio_validate(audio_evidence.parent,audio_evidence,wav,len(frames),clock["source_sha256"],policy,synthetic) if needs_audio_evidence else None
        if ae:
            must(ae["audio_candidate_ready"],"source mixed leakage unverified; cannot present replacement as final AV candidate")
            if not synthetic:must(ae["production_provenance"]["production_audio_eligible"],"audio not production eligible")
        out.parent.mkdir(parents=True,exist_ok=True)
        stage=Path(tempfile.mkdtemp(prefix=".encode-",dir=out.parent))
        try:
            stem="V1.2" if styled else "V1"
            silent,av=(stage/f"{stem}-mute.mp4",stage/f"{stem}-AV.mp4")
            if ae:shutil.copyfile(ae["subtitle"],stage/"captions.srt")
            with (stage/"encode.log").open("wb") as log:
                encode_picture(frames,silent,log,subtitle=bool(ae))
                subprocess.run(["ffmpeg","-v","warning","-nostdin","-i",str(silent),"-i",str(wav),"-map","0:v:0","-map","1:a:0",
                    "-c:v","copy","-c:a","aac","-b:a","192k","-video_track_timescale","30000","-movie_timescale","48000",
                    "-movflags","+faststart",str(av)],stdout=log,stderr=log,check=True)
            must(digest(wav)==mix_hash,"audio changed during encoding")
            receipt=media_audit(silent,av,len(frames),resolution)
            receipt.update({"mix_sha256":mix_hash,"job_sha256":[digest(p/"job.json") for p in roots],
                            "status":"technical preview only; visual/audio/story and rights review separate"})
            if ae:
                receipt["style_audio_evidence"]={k:v for k,v in ae.items() if k!="subtitle"}
                receipt["subtitle_sha256"]=digest(stage/"captions.srt")
                if styled:
                    receipt["scene_review_sha256"]=[digest(p) for p in scene_reviews]
                    receipt["stage"]="V1.2";receipt["cinematic_report"]=cinematic_report
            receipt["fixture_test_only"]=synthetic
            fresh(stage/"media-receipt.json",receipt)
            must(not out.exists(),"episode output appeared during encode")
            stage.rename(out)
            return receipt
        finally:
            if stage.exists(): shutil.rmtree(stage)

def cinematic_audit(roots):
    jobs=[load_job(r) for r in roots]
    must(jobs and all(j["spec"].get("workflow")==style.MODE for j in jobs),"cinematic audit requires initialized stylized jobs")
    jobs.sort(key=lambda j:j["spec"]["output_ordinals"][0])
    end=-1;first=jobs[0]
    for j in jobs:
        s=j["spec"];a,b=s["output_ordinals"]
        must(a==end+1 and s["episode"]==first["spec"]["episode"] and s["stage"]==first["spec"]["stage"] and
             j["files"][s["source_clock"]]==first["files"][first["spec"]["source_clock"]],
             "cinematic audit requires contiguous same episode/source/stage jobs")
        end=b
    clock=read(safe(roots[0],read(safe(roots[0],"spec.json"))["source_clock"]))
    must(end+1==len(clock["output_to_source_ordinal"]),"cinematic audit does not cover whole source")
    return cinema.review_episode([j["style_state"]["cinematic_report"] for j in jobs])

def collect_style(root,out,threads):
    must(not out.exists() and 1<=threads<=64,"new native evidence path and valid threads required")
    with locked(root):
        s=read(safe(root,"spec.json"))
        profile(s,read(safe(root,s["source_clock"])))
        must(s.get("workflow")==style.MODE,"stylized collection requires staged specification")
        out.parent.mkdir(parents=True,exist_ok=True)
        before=digest(safe(root,s["native_blend"]))
        tmp=out.with_name(f".{out.name}-{uuid.uuid4().hex}.tmp")
        try:
            subprocess.run([str(exe("blender")),"--disable-autoexec","-b",str(safe(root,s["native_blend"])),
              "-t",str(threads),"--python-exit-code","1","--python",str(HERE/"style_collect.py"),"--",str(root),str(tmp)],check=True,stdout=subprocess.DEVNULL)
            a=read(tmp)
            must(a["native_sha256"]==before==digest(safe(root,s["native_blend"])),"native changed during actual evidence collection")
            fresh(out,a)
            return {"native_sha256":before,"snapshot_sha256":digest(out),"frames":len(a["frames"]),"scope":"actual native diagnostics, QA pending"}
        finally:tmp.unlink(missing_ok=True)

def style_witness(root,video,out,n):
    must(not out.exists() and not out.is_relative_to(root),"witness must be fresh private directory")
    with locked(root):
        j=load_job(root);s=j["spec"];must(s.get("workflow")==style.MODE,"wrong workflow")
        clock=read(safe(root,s["source_clock"]))
        must(digest(video)==clock["source_sha256"],"wrong original source")
        ok,_=scan(root,j);runner_provenance(root,j,ok);must(n in ok,"requested witness lacks committed actual render")
        i=clock["output_to_source_ordinal"][n]
        out.mkdir(parents=True)
        raw,row=ok[n];dst=out/"modified.png";copy_verified(raw,dst,row["file_sha256"])
        src=out/"source.png"
        subprocess.run(["ffmpeg","-v","error","-nostdin","-i",str(video),"-map","0:v:0","-vf",f"select=eq(n\\,{i})",
          "-frames:v","1","-fps_mode","vfr",str(src)],check=True)
        from PIL import Image
        with Image.open(src) as im:im.verify()
        must(digest(video)==clock["source_sha256"],"source changed during extraction")
        p={"job_sha256":digest(root/"job.json"),"source_sha256":clock["source_sha256"],
           "output_ordinal":n,"source_ordinal":i,"source_pts":clock["source_pts"][i],"source_time_base":clock["time_base"],
           "source":{"path":"source.png","sha256":digest(src)},"modified":{"path":"modified.png","sha256":digest(dst)}}
        fresh(out/"witness.json",p);return p

def review_stage(root,review_file,out,lock11,existing_job=None):
    with (locked(root) if existing_job is None else contextlib.nullcontext()):
        j=load_job(root) if existing_job is None else existing_job;s=j["spec"];must(s.get("workflow")==style.MODE and s["stage"]==("V1.1" if lock11 else "V1.2"),"wrong stage for review")
        q=read(review_file);proof_root=review_file.parent
        style.distinct(q)
        must(q["status"]=="PASS" and q["job_sha256"]==digest(root/"job.json") and q["contract_sha256"]==j["style_state"]["contract_sha256"],"review identity/status mismatch")
        must(set(q["checks"])=={"role_identity","wardrobe_and_skin_hair","camera_acting_story","timing_humor","physical","stage_delta"} and
             all(x["status"]=="PASS" and x["evidence"] for x in q["checks"].values()),"manual stage review incomplete")
        ledger=style.ref(proof_root,q["issue_ledger"])
        style.issues(style.read_issues(ledger),True)
        ok,miss=scan(root,j,deep=True);runner_provenance(root,j,ok);clock=read(safe(root,s["source_clock"]))
        seen=set();witnesses=[];witness_metadata=[]
        for wr in q["witnesses"]:
            wp=style.ref(proof_root,wr);w=read(wp)
            n=w["output_ordinal"]
            must(n in ok and n not in seen and w["job_sha256"]==q["job_sha256"] and w["source_sha256"]==clock["source_sha256"] and
               w["source_ordinal"]==clock["output_to_source_ordinal"][n] and w["source_pts"]==clock["source_pts"][w["source_ordinal"]] and
               w["source_time_base"]==clock["time_base"],"witness is not actual same-time source/current render")
            style.ref(wp.parent,w["source"]);style.ref(wp.parent,w["modified"])
            must(w["modified"]["sha256"]==ok[n][1]["file_sha256"],"review modified image not current committed render")
            seen.add(n);witnesses.append(digest(wp));witness_metadata.append(w)
        must(len(seen)>=min(2,s["output_ordinals"][1]-s["output_ordinals"][0]+1),"insufficient same-time actual witnesses")
        if lock11:
            state=style.validate(root,s,clock)
            result={"schema":1,"stage":"V1.1","status":"LOCKED","job_sha256":q["job_sha256"],
                    "fixed":state["fixed"],"fixed_sha256":state["fixed_sha256"],"art_sha256":state["art_sha256"],
                    "review_sha256":digest(review_file),"witness_sha256":witnesses,"witness_metadata":witness_metadata,
                    "reviewed_checks":q["checks"],"issue_ledger_sha256":digest(ledger),"reviewers":{k:q[k] for k in ("producer","qa","root")},"scope":"V1.1 fixed state; no V1.2 final approval"}
        else:
            must(not miss,"final scene review needs complete actual frames")
            pic=style.ref(proof_root,q["scene_video"])
            a,b=s["output_ordinals"]
            must(probe_video(pic)=={"size":s["resolution"],"frames":b-a+1,"fps":"30/1"},"actual scene review picture clock differs")
            pr=read(style.ref(proof_root,q["picture_receipt"]))
            must(pr["job_sha256"]==q["job_sha256"] and pr["scene_video_sha256"]==digest(pic),"actual scene picture receipt stale")
            must(q["whole_scene_muted_review"].strip() and q["actual_seam_review"].strip(),"full muted scene and actual seam review required")
            must(out is None or out.parent==proof_root,"V1.2 review receipt must stay beside its inspectable proof")
            result={"schema":1,"stage":"V1.2","status":"SCENE_REVIEW_PASS","job_sha256":q["job_sha256"],"scene_video_sha256":digest(pic),
                "review_sha256":digest(review_file),"review_ref":{"path":review_file.name,"sha256":digest(review_file)},"witness_sha256":witnesses,"reviewers":{k:q[k] for k in ("producer","qa","root")},
                "scope":"recorded manual scene approval; final assembled AV QA remains"}
        if out is not None:fresh(out,result)
        return {k:v for k,v in result.items() if k!="fixed"}

def style_audio_check(manifest,wav,frames,source_sha,job=None,fixture_test=False):
    policy=None
    if job is not None:
        with locked(job):
            j=load_job(job);sp=j["spec"];clock=read(safe(job,sp["source_clock"]))
            must(clock["source_sha256"]==source_sha and len(clock["output_to_source_ordinal"])==frames,"audio check source/clock differs from job")
            must(not fixture_test or family.fixture(sp),"fixture flag cannot bypass production job policy")
            fixture_test=family.fixture(sp)
            policy=j.get("style_state",{}).get("audio_policy")
            must(policy,"audio policy not locked")
    result=style.audio_validate(manifest.parent,manifest,wav,frames,source_sha,policy,fixture_test)
    return {k:str(v) if isinstance(v,Path) else v for k,v in result.items()}

def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest="cmd",required=True)
    def args(name,*paths):
        q=sub.add_parser(name)
        for arg in paths: q.add_argument(arg,type=lambda s:Path(os.path.abspath(s)))
        return q
    args("source","video","out")
    q=args("cinematic-audit");q.add_argument("jobs",nargs="+",type=lambda s:Path(os.path.abspath(s)))
    q=args("style-collect","job","out");q.add_argument("--threads",type=int,default=2)
    q=args("style-witness","job","video","out");q.add_argument("ordinal",type=int)
    args("style-lock-v11","job","review","out")
    args("style-review-v12","job","review","out")
    args("style-issues","ledger")
    args("style-issue-add","ledger","event")
    q=args("style-audio-check","audio_evidence","wav");q.add_argument("frames",type=int);q.add_argument("source_sha256");q.add_argument("--job",type=Path);q.add_argument("--fixture-test",action="store_true")
    args("init","job");args("plan","job").add_argument("--deep",action="store_true")
    q=args("render","job");q.add_argument("--threads",type=int,default=2);q.add_argument("--limit",type=int,default=0);q.add_argument("--only",action="append");q.add_argument("--runner-plan",type=Path);q.add_argument("--shard");q.add_argument("--runner-proof",type=Path)
    q=args("runner-partition","job","capacity","out");q.add_argument("--workers",type=int,required=True);q.add_argument("--only",action="append")
    q=args("runner-aggregate","job","runner_plan","provider_results");q.add_argument("shard_dirs",nargs="+",type=lambda s:Path(os.path.abspath(s)))
    args("carry-plan","previous","current")
    args("carry","previous","current","evidence")
    q=args("checkpoint","job","store");q.add_argument("snapshot")
    q=args("restore","store","destination");q.add_argument("snapshot");q.add_argument("manifest_sha256")
    args("picture","job","out")
    q=args("compose","wav","out");q.add_argument("jobs",nargs="+",type=lambda s:Path(os.path.abspath(s)));q.add_argument("--audio-evidence",type=Path);q.add_argument("--scene-review",action="append",type=Path)
    a=p.parse_args()
    actions={"source":lambda:source(a.video,a.out),
             "cinematic-audit":lambda:cinematic_audit(a.jobs),
             "style-collect":lambda:collect_style(a.job,a.out,a.threads),
             "style-witness":lambda:style_witness(a.job,a.video,a.out,a.ordinal),
             "style-lock-v11":lambda:review_stage(a.job,a.review,a.out,True),
             "style-review-v12":lambda:review_stage(a.job,a.review,a.out,False),
             "style-issues":lambda:style.issues(style.read_issues(a.ledger)),
             "style-issue-add":lambda:style.append_issue(a.ledger,read(a.event)),
             "style-audio-check":lambda:style_audio_check(a.audio_evidence.resolve(),a.wav,a.frames,a.source_sha256,a.job.resolve() if a.job else None,a.fixture_test),
             "init":lambda:init(a.job),"plan":lambda:plan(a.job,a.deep),
             "render":lambda:run_render(a.job,a.threads,a.limit,a.only,a.runner_plan.resolve() if a.runner_plan else None,a.shard,a.runner_proof.resolve() if a.runner_proof else None),
             "runner-partition":lambda:runner_partition(a.job,a.capacity,a.out,a.workers,a.only),
             "runner-aggregate":lambda:runner_aggregate(a.job,a.runner_plan,a.provider_results,a.shard_dirs),
             "carry-plan":lambda:carry_plan(a.previous,a.current),
             "carry":lambda:carry_plan(a.previous,a.current,a.evidence),
             "checkpoint":lambda:checkpoint(a.job,a.store,a.snapshot),
             "restore":lambda:restore(a.store,a.snapshot,a.destination,a.manifest_sha256),
             "picture":lambda:picture(a.job,a.out),
             "compose":lambda:compose(a.jobs,a.wav,a.out,a.audio_evidence.resolve() if a.audio_evidence else None,a.scene_review)}
    print(json.dumps(actions[a.cmd](),indent=2,ensure_ascii=False))

if __name__=="__main__":
    try: main()
    except (ValueError,OSError,TypeError,KeyError,subprocess.SubprocessError,AttributeError) as e:
        print(f"FAIL: {e}",file=sys.stderr);sys.exit(2)
