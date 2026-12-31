#!/usr/bin/env python3
"""V1 scene ledger: exact source clock, immutable attempt, committed chunks and recovery."""
import argparse, bisect, contextlib, fcntl, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time, uuid
from fractions import Fraction
from pathlib import Path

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
    must(spec["resolution"] == [1080,1920] or
         (spec.get("synthetic_fixture") is True and spec["resolution"] == [96,160]), "V1 resolution is 1080x1920")
    must(spec["engine"] in {"BLENDER_WORKBENCH","CYCLES","BLENDER_EEVEE_NEXT"}, "engine missing or unknown")
    must(clock["schema"]==SCHEMA and clock["output_fps"]=="30/1" and SHA.fullmatch(clock["source_sha256"]), "bad source clock")
    return a,b

def tools():
    return {"python_tool":digest(Path(__file__).resolve()),"worker":digest(HERE/"blender_worker.py"),
            "pinned_receipt_helper":digest(HELPER),"blender_binary":digest(exe("blender"))}

def init(root):
    with locked(root):
        spec_file = safe(root,"spec.json")
        spec = read(spec_file)
        clock = read(safe(root,spec["source_clock"]))
        a,b = profile(spec,clock)
        names = ["spec.json",spec["source_clock"],spec["native_blend"],*spec["dependencies"]]
        must(len(set(names))==len(names) and all(n not in {"job.json",".run.lock"} and
             not n.startswith(("chunks/","staging/","review/")) for n in names), "invalid or duplicate immutable input path")
        inventory = {n:digest(safe(root,n)) for n in names}
        job = {"schema":SCHEMA,"spec":spec,"files":inventory,"tools":tools(),
               "scope":"exact raw attempt lineage; art/physical QA is separate"}
        fresh(safe(root,"job.json"),job)
        return {"job_sha256":digest(root/"job.json"),"first":a,"last":b}

def load_job(root, verify_tools=True):
    j = read(safe(root,"job.json")); s = j["spec"]
    must(j["schema"]==SCHEMA, "unsupported job")
    for n,h in j["files"].items():
        must(digest(safe(root,n))==h, f"changed immutable input: {n}; create new attempt")
    must(read(safe(root,"spec.json"))==s, "spec differs from lock")
    profile(s,read(safe(root,s["source_clock"])))
    if verify_tools:
        must(j["tools"]==tools(), "renderer/worker/tool identity changed; no automatic resume")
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

def scan(root,job):
    lo,hi = job["spec"]["output_ordinals"]
    verified = {}
    chunks = safe(root,"chunks")
    if chunks.exists():
        for d in sorted(chunks.iterdir()):
            must(d.is_dir() and not d.is_symlink(), "unexpected non-directory in committed chunks")
            dpath = safe(root,d.relative_to(root).as_posix())
            r = read(safe(dpath,"receipt.json"))
            a,b=r["first"],r["last"]
            must(lo<=a<=b<=hi and re.fullmatch(rf"{a:08d}-{b:08d}-[0-9a-f]{{12}}",d.name), "invalid committed chunk range/name")
            files={f"render_{n:08d}.png" for n in range(a,b+1)}
            optional={"receipt.json","blender.log","carry-evidence.json"}
            must({x.name for x in d.iterdir()}-optional==files, "unexpected/absent chunk file")
            must(all(not x.is_symlink() and x.is_file() for x in d.iterdir()), "nonregular chunk content")
            receipt_call("verify",root,d,a,b)
            for n in range(a,b+1):
                must(n not in verified, f"duplicate committed ordinal {n}")
                row=r["frames"][str(n)]
                must([row["width"],row["height"]]==job["spec"]["resolution"], "frame dimensions differ from lock")
                verified[n]=(d/row["file"],row)
    return verified, sorted(set(range(lo,hi+1))-set(verified))

def plan(root):
    with locked(root):
        j=load_job(root); ok,miss=scan(root,j)
        return {"job_sha256":digest(root/"job.json"),"verified":len(ok),"missing":ranges(miss),"complete":not miss,
                "abandoned_staging_ignored":len(list(safe(root,"staging").glob("*")))}

def run_render(root,threads,limit):
    must(1<=threads<=64 and limit>=0, "invalid threads/limit")
    with locked(root):
        j=load_job(root); existing,miss=scan(root,j)
        batch=miss[:limit] if limit else miss
        if not batch:
            return {"rendered":0,"verified":len(existing),"missing":[]}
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
        load_job(root)  # any mid-render input change invalidates staged output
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
        return {"rendered":len(batch),"verified":len(existing)+len(batch),"missing":ranges(set(miss)-set(batch)),
                "seconds":round(time.monotonic()-started,3),"threads":threads,"committed":delivered}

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

def carry_plan(previous,current):
    # It is deliberately advisory: a machine can verify hashes, not whether a producer
    # evaluated every cast, lighting, scene and dependency influence on the pixels.
    must(previous!=current, "different attempts required")
    with contextlib.ExitStack() as es:
        for path in sorted([previous,current]): es.enter_context(locked(path))
        old,new=load_job(previous),load_job(current)
        ok,_=scan(previous,old); _,miss=scan(current,new)
        a,b=old["spec"],new["spec"]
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

def compose(roots,wav,out):
    must(len(set(roots))==len(roots) and not out.exists(),"unique scene jobs and new output dir required")
    must(all(not out.is_relative_to(p) for p in roots),"episode output separate from attempts")
    with contextlib.ExitStack() as e:
        for p in sorted(roots): e.enter_context(locked(p))
        jobs=[load_job(p) for p in roots]
        specs=[j["spec"] for j in jobs]
        must(len({s["episode"] for s in specs})==1 and len({s["scene"] for s in specs})==len(roots),"one episode, unique scenes required")
        key=jobs[0]["files"][specs[0]["source_clock"]]
        resolution=specs[0]["resolution"]
        end=-1; frames=[]
        for root,j,s in zip(roots,jobs,specs):
            a,b=s["output_ordinals"]
            must(a==end+1 and s["resolution"]==resolution and j["files"][s["source_clock"]]==key,"scene seam gap/overlap or clock mismatch")
            ok,miss=scan(root,j)
            must(not miss,"missing actual scene frames")
            frames.extend(ok[k][0] for k in range(a,b+1));end=b
        clock=read(safe(roots[0],specs[0]["source_clock"]))
        must(len(frames)==len(clock["output_to_source_ordinal"]),"episode does not cover the entire source mapping")
        import wave
        with wave.open(str(wav),"rb") as v:
            must(v.getnchannels()==2 and v.getframerate()==48000 and v.getnframes()==len(frames)*1600 and
                 v.getsampwidth() in {2,3},"mix must be exact-duration 48 kHz stereo PCM16/24 WAV")
        mix_hash=digest(wav)
        out.parent.mkdir(parents=True,exist_ok=True)
        stage=Path(tempfile.mkdtemp(prefix=".encode-",dir=out.parent))
        try:
            silent,av=(stage/"V1-mute.mp4",stage/"V1-AV.mp4")
            with (stage/"encode.log").open("wb") as log:
                p=subprocess.Popen(["ffmpeg","-hide_banner","-v","warning","-nostdin","-f","image2pipe","-framerate","30",
                    "-c:v","png","-i","-","-an","-c:v","libx264","-pix_fmt","yuv420p","-preset","fast","-crf","18",
                    "-threads","2","-video_track_timescale","30000","-movie_timescale","48000","-movflags","+faststart",str(silent)],
                    stdin=subprocess.PIPE,stdout=log,stderr=log)
                try:
                    with p.stdin:
                        for f in frames:
                            with f.open("rb") as b: shutil.copyfileobj(b,p.stdin)
                finally:
                    code=p.wait()
                must(code==0,"picture encode failed")
                subprocess.run(["ffmpeg","-v","warning","-nostdin","-i",str(silent),"-i",str(wav),"-map","0:v:0","-map","1:a:0",
                    "-c:v","copy","-c:a","aac","-b:a","192k","-video_track_timescale","30000","-movie_timescale","48000",
                    "-movflags","+faststart",str(av)],stdout=log,stderr=log,check=True)
            must(digest(wav)==mix_hash,"audio changed during encoding")
            receipt=media_audit(silent,av,len(frames),resolution)
            receipt.update({"mix_sha256":mix_hash,"job_sha256":[digest(p/"job.json") for p in roots],
                            "status":"technical preview only; visual/audio/story and rights review separate"})
            fresh(stage/"media-receipt.json",receipt)
            must(not out.exists(),"episode output appeared during encode")
            stage.rename(out)
            return receipt
        finally:
            if stage.exists(): shutil.rmtree(stage)

def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest="cmd",required=True)
    def args(name,*paths):
        q=sub.add_parser(name)
        for arg in paths: q.add_argument(arg,type=lambda s:Path(os.path.abspath(s)))
        return q
    args("source","video","out")
    args("init","job"); args("plan","job")
    q=args("render","job");q.add_argument("--threads",type=int,default=2);q.add_argument("--limit",type=int,default=0)
    args("carry-plan","previous","current")
    q=args("checkpoint","job","store");q.add_argument("snapshot")
    q=args("restore","store","destination");q.add_argument("snapshot");q.add_argument("manifest_sha256")
    q=args("compose","wav","out");q.add_argument("jobs",nargs="+",type=lambda s:Path(os.path.abspath(s)))
    a=p.parse_args()
    actions={"source":lambda:source(a.video,a.out),
             "init":lambda:init(a.job),"plan":lambda:plan(a.job),
             "render":lambda:run_render(a.job,a.threads,a.limit),
             "carry-plan":lambda:carry_plan(a.previous,a.current),
             "checkpoint":lambda:checkpoint(a.job,a.store,a.snapshot),
             "restore":lambda:restore(a.store,a.snapshot,a.destination,a.manifest_sha256),
             "compose":lambda:compose(a.jobs,a.wav,a.out)}
    print(json.dumps(actions[a.cmd](),indent=2,ensure_ascii=False))

if __name__=="__main__":
    try: main()
    except (ValueError,OSError,TypeError,KeyError,subprocess.SubprocessError,AttributeError) as e:
        print(f"FAIL: {e}",file=sys.stderr);sys.exit(2)
