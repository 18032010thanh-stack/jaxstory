"""GitHub-only production render admission and exact shard allocation/provenance.
No automatic dispatch, capacity claim, billing or provider identity attestation.
"""
import hashlib,json,os,re
from pathlib import Path

def need(c,m):
    if not c:raise ValueError(m)
SHA=re.compile(r"[0-9a-f]{64}")
COMMIT=re.compile(r"[0-9a-f]{40}")
REPO=re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")
def sha(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
    return h.hexdigest()
def read(p):return json.loads(p.read_text())
def ref(root,r):
    n=r["path"];p=root
    need(n and Path(n).as_posix()==n and not Path(n).is_absolute() and ".." not in Path(n).parts,"unsafe provider proof path")
    for t in Path(n).parts:
        p=p/t;need(not p.is_symlink(),"provider proof symlink")
    need(p.is_file() and sha(p)==r["sha256"],"missing/different provider proof")
    return p
def ranges(nums):
    out=[]
    for n in sorted(nums):
        if out and n==out[-1][1]+1:out[-1][1]=n
        else:out.append([n,n])
    return out
def expand(rr):
    out=set()
    for a,b in rr:
        need(type(a) is int and type(b) is int and 0<=a<=b,"invalid runner range")
        x=set(range(a,b+1));need(not x&out,"overlapping runner ordinal");out|=x
    return out

def make_plan(job_sha,scope,missing,cap_path,workers,fixture_test=False,only=None):
    c=read(cap_path)
    need(c["schema"]==1 and c["fixture_test_only"] is fixture_test and c["backend"]=="github_actions" and
         c["free_authorized"] is True and c["capacity_verified"] is True and c["checked_at_utc"] and c["root_id"],
         "GitHub free capacity/authorization unavailable; stop, ask coordinator; no cloud fallback")
    need(REPO.fullmatch(c["repository"]) and COMMIT.fullmatch(c["workflow_commit"]) and str(c["run_id"]).isdigit() and int(c["run_id"])>0 and int(c["run_attempt"])>0,
         "actual GitHub run identity required")
    ref(cap_path.parent,c["provider_capacity_evidence"]);ref(cap_path.parent,c["authorization_evidence"])
    need(type(workers) is int and 1<=workers<=int(c["max_free_parallel_jobs"]),"requested lanes exceed verified free GitHub runner capacity")
    wanted=set(missing) if only is None else expand(only)
    need(wanted and wanted<=set(missing) and wanted<=expand([scope]) and workers<=len(wanted),"runner plan must cover missing nonempty scope only")
    xs=sorted(wanted);anchor=xs[0];shards={}
    for k in range(workers):
        group=xs[(len(xs)*k)//workers:(len(xs)*(k+1))//workers]
        shards[f"shard-{k+1:02d}"]={"core":ranges(group),"anchor":anchor}
    return {"schema":1,"backend":"github_actions","fixture_test_only":fixture_test,"job_sha256":job_sha,"scene_scope":scope,
            "core":ranges(xs),"shards":shards,"capacity":{"sha256":sha(cap_path),"repository":c["repository"],"workflow_commit":c["workflow_commit"],
             "run_id":int(c["run_id"]),"run_attempt":int(c["run_attempt"]),"max_free_parallel_jobs":c["max_free_parallel_jobs"],
             "root_id":c["root_id"],"checked_at_utc":c["checked_at_utc"],"capacity_evidence_sha256":c["provider_capacity_evidence"]["sha256"],
             "authorization_sha256":c["authorization_evidence"]["sha256"]},
            "status":"authorized partition only; not execution or provider verification"}
def check_plan(p,job_sha,scope,fixture_test):
    need(p["schema"]==1 and p["backend"]=="github_actions" and p["fixture_test_only"] is fixture_test and
         p["job_sha256"]==job_sha and p["scene_scope"]==scope,"runner plan not bound to current immutable job or wrong mode")
    c=p["capacity"]
    need(REPO.fullmatch(c["repository"]) and COMMIT.fullmatch(c["workflow_commit"]) and c["run_id"]>0 and c["run_attempt"]>0 and
         SHA.fullmatch(c["sha256"]) and SHA.fullmatch(c["capacity_evidence_sha256"]) and SHA.fullmatch(c["authorization_sha256"]),"runner plan capacity proof incomplete")
    wanted=expand(p["core"]);seen=set();anchors=set()
    need(wanted and wanted<=expand([scope]) and 1<=len(p["shards"])<=c["max_free_parallel_jobs"],"invalid authorized partition scope/capacity")
    for k,v in p["shards"].items():
        rr=expand(v["core"]);need(rr and not seen&rr,"duplicate/overlapping shard cores")
        seen|=rr;anchors.add(v["anchor"])
    need(seen==wanted and len(anchors)==1 and anchors<=wanted,"missing shard coverage or incompatible common witness")
    return wanted

def binding(plan_path,shard,proof_path,job_sha,scope,fixture_test,env=None):
    p=read(plan_path);check_plan(p,job_sha,scope,fixture_test);c=p["capacity"]
    need(shard in p["shards"],"unallocated shard")
    q=read(proof_path);need(q["fixture_test_only"] is fixture_test and q["shard"]==shard and q["plan_sha256"]==sha(plan_path),"runner proof wrong allocation")
    for k in ("repository","workflow_commit","run_id","run_attempt"):
        need(q[k]==c[k],"runner proof differs from preapproved GitHub run")
    need(q["provider"]=="github_actions" and int(q["job_id"])>0 and q["job_key"] and q["runner_name"] and q["status"] in {"in_progress","completed"},
         "actual GitHub job identification missing")
    ref(proof_path.parent,q["job_evidence"])
    # Never infer production execution from a local CPU render or a hand-written ID.
    if not fixture_test:
        e=os.environ if env is None else env
        expect={"GITHUB_ACTIONS":"true","GITHUB_REPOSITORY":q["repository"],"GITHUB_SHA":q["workflow_commit"],
                "GITHUB_RUN_ID":str(q["run_id"]),"GITHUB_RUN_ATTEMPT":str(q["run_attempt"]),"GITHUB_JOB":q["job_key"],"RUNNER_NAME":q["runner_name"]}
        need(all(e.get(k)==v for k,v in expect.items()),"production render not running in authorized GitHub Actions context; no cloud fallback")
    b={"schema":1,"fixture_test_only":fixture_test,"job_sha256":job_sha,"plan_sha256":sha(plan_path),"shard":shard,
       "run":{k:q[k] for k in ("repository","workflow_commit","run_id","run_attempt","job_id","job_key","runner_name")},
       "job_evidence_sha256":q["job_evidence"]["sha256"],"proof_sha256":sha(proof_path),
       "core":p["shards"][shard]["core"],"anchor":p["shards"][shard]["anchor"]}
    return b,expand(b["core"])|{b["anchor"]}

def seal(binding,frames):
    required=expand(binding["core"])|{binding["anchor"]}
    need(set(frames)==required,"shard incomplete/extra ordinals")
    return {"schema":1,"binding":binding,"status":"fixture_only" if binding["fixture_test_only"] else "runner_output_pending_external_provider_verification",
            "frames":{str(n):{"file_sha256":r["file_sha256"],"rgb_sha256":r["decoded_rgb_sha256"]} for n,r in sorted(frames.items())}}

def verify_provider_results(plan_path,results_path,receipts,job_sha,scope,fixture_test):
    p=read(plan_path);wanted=check_plan(p,job_sha,scope,fixture_test);v=read(results_path)
    need(v["schema"]==1 and v["fixture_test_only"] is fixture_test and v["plan_sha256"]==sha(plan_path) and v["root_id"]==p["capacity"]["root_id"],"provider results not bound to exact plan")
    jobs=v["jobs"]
    need(set(jobs)==set(receipts)==set(p["shards"]),"missing/duplicate independent GitHub shard results")
    ids=set();runners=set();common=set();owner={};origins={}
    for name,r in receipts.items():
        b=r["binding"];q=jobs[name]
        need(b["fixture_test_only"] is fixture_test and b["job_sha256"]==job_sha and b["plan_sha256"]==sha(plan_path) and b["shard"]==name and
             b["core"]==p["shards"][name]["core"] and b["anchor"]==p["shards"][name]["anchor"],"returned shard identity mismatch")
        ctx=b["run"]
        for k in ("repository","workflow_commit","run_id","run_attempt"):
            need(ctx[k]==p["capacity"][k],"returned job from wrong run")
        need(q["provider"]=="github_actions" and q["status"]=="completed" and q["conclusion"]=="success" and
             q["run"]==ctx and q["receipt_sha256"]==r["receipt_sha256"],"provider job not actually verified completed/current receipt")
        ref(results_path.parent,q["provider_readback_evidence"]);ref(results_path.parent,q["artifact_readback_evidence"])
        identity=(ctx["run_id"],ctx["run_attempt"],ctx["job_id"])
        need(identity not in ids and ctx["runner_name"] not in runners,"duplicate/non-independent GitHub job or runner")
        ids.add(identity);runners.add(ctx["runner_name"])
        core=expand(b["core"]);fr={int(k):val for k,val in r["frames"].items()}
        need(set(fr)==core|{b["anchor"]},"shard result missing or unexpected frames")
        common.add(fr[b["anchor"]]["rgb_sha256"])
        for n in core:
            need(n not in owner,"overlapping result assignment")
            owner[n]=name
            origins[n]={"provider":"github_actions","fixture_test_only":fixture_test,"original_job_sha256":job_sha,
                "plan_sha256":sha(plan_path),"provider_results_sha256":sha(results_path),"runner_receipt_sha256":q["receipt_sha256"],
                "run":ctx,"raw_sha256":fr[n]["file_sha256"],"common_rgb_witness":fr[b["anchor"]]["rgb_sha256"],
                "provider_readback_sha256":q["provider_readback_evidence"]["sha256"],"artifact_readback_sha256":q["artifact_readback_evidence"]["sha256"]}
    need(set(owner)==wanted and len(common)==1,"incomplete shard union or unequal actual RGB witness; do not mix runner outputs")
    return owner,origins
