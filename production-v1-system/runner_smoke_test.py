"""Offline sharding/provenance fixture, using already-rendered test PNGs.
No GitHub runner dispatched, no authorization/capacity claim, no production render.
"""
import argparse,copy,json,shutil,sys
from pathlib import Path
import v1,runner_policy as rp
from style_smoke_test import cli,result,write,obj,ref,sha

def expect_fail(fn,needle):
    try:fn()
    except (ValueError,KeyError) as e:
        assert needle in str(e),(needle,str(e))
    else:raise AssertionError("expected failure "+needle)

def copy_job(src,dst):
    dst.mkdir()
    record=obj(src/"job.json")
    for name in ["job.json",*record["files"]]:
        p=dst/name;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src/name,p)

def main(base,source):
    base.mkdir()
    j=base/"aggregate";copy_job(source,j)
    lock=obj(j/"job.json");assert lock["spec"]["synthetic_fixture"] and lock["spec"]["resolution"]==[96,160]
    original,_=v1.scan(source,lock,deep=True)
    assert set(original)=={0,1,2,3}
    note=base/"fixture-provider-evidence.txt";note.write_text("SIMULATED provider evidence, test-only numeric identities. Not a live GitHub Actions job or authorization.\n")
    cap={"schema":1,"fixture_test_only":True,"backend":"github_actions","free_authorized":True,"capacity_verified":True,
         "checked_at_utc":"fixture","root_id":"fixture-root","repository":"fixture/test","workflow_commit":"f"*40,"run_id":1,"run_attempt":1,
         "max_free_parallel_jobs":2,"provider_capacity_evidence":ref(base,note),"authorization_evidence":ref(base,note)}
    c=base/"capacity.json";write(c,cap)
    cli("runner-partition",j,c,base/"too-many.json","--workers",3,fail="exceed verified free")
    bad=copy.deepcopy(cap);bad["free_authorized"]=False;write(base/"blocked-cap.json",bad)
    cli("runner-partition",j,base/"blocked-cap.json",base/"blocked.json","--workers",2,fail="capacity/authorization unavailable")
    plan=base/"plan.json";result("runner-partition",j,c,plan,"--workers",2);p=obj(plan)
    bad=copy.deepcopy(p);bad["shards"]["shard-02"]["core"]=[[1,3]];write(base/"overlap.json",bad)
    expect_fail(lambda:rp.check_plan(bad,sha(j/"job.json"),[0,3],True),"overlapping shard")
    def worker(name,d,wrong_anchor=False):
        copy_job(source,d)
        num=int(name[-2:]);q={"fixture_test_only":True,"provider":"github_actions","shard":name,"plan_sha256":sha(plan),
             "repository":cap["repository"],"workflow_commit":cap["workflow_commit"],"run_id":1,"run_attempt":1,
             "job_id":num,"job_key":"simulated-matrix","runner_name":f"fixture-synthetic-{num}","status":"completed","job_evidence":ref(base,note)}
        proof=base/f"{d.name}-proof.json";write(proof,q)
        bind,want=rp.binding(plan,name,proof,sha(j/"job.json"),[0,3],True)
        v1.fresh(d/"runner-binding.json",bind);(d/"chunks").mkdir()
        for a,b in v1.ranges(want):
            x=d/"chunks"/f"{a:08d}-{b:08d}-abcdefabcdef";x.mkdir()
            for i in range(a,b+1):
                src,rr=original[1 if wrong_anchor and i==bind["anchor"] else i]
                v1.copy_verified(src,x/f"render_{i:08d}.png",rr["file_sha256"])
            v1.receipt_call("record",d,x,a,b)
        rows,_=v1.scan(d,lock,deep=True);v1.seal_runner(d,bind,rows)
        rr=d/"runner-receipt.json"
        receipt={**obj(rr),"receipt_sha256":sha(rr)}
        readback={"provider":"github_actions","status":"completed","conclusion":"success","run":bind["run"],"receipt_sha256":sha(rr),
                  "provider_readback_evidence":ref(base,note),"artifact_readback_evidence":ref(base,note)}
        return receipt,readback,proof
    d1,d2,dwrong=base/"shard01",base/"shard02",base/"bad-shard02"
    rr1,q1,pr1=worker("shard-01",d1)
    rr2,q2,_=worker("shard-02",d2)
    rrwrong,qwrong,_=worker("shard-02",dwrong,True)
    # A claimed production context with no actual GH environment fails admission.
    pp=copy.deepcopy(p);pp["fixture_test_only"]=False;prod_plan=base/"prod-sim-plan.json";write(prod_plan,pp)
    prod=obj(pr1);prod["fixture_test_only"]=False;prod["plan_sha256"]=sha(prod_plan);prod_proof=base/"prod-sim-proof.json";write(prod_proof,prod)
    expect_fail(lambda:rp.binding(prod_plan,"shard-01",prod_proof,sha(j/"job.json"),[0,3],False,env={}),"not running in authorized GitHub Actions")
    v={"schema":1,"fixture_test_only":True,"root_id":"fixture-root","plan_sha256":sha(plan),"jobs":{"shard-01":q1,"shard-02":q2}}
    prov=base/"provider-results.json";write(prov,v)
    bad=copy.deepcopy(v);bad["jobs"].pop("shard-02");write(base/"missing-result.json",bad)
    cli("runner-aggregate",j,plan,base/"missing-result.json",d1,d2,fail="missing/duplicate independent")
    bad=copy.deepcopy(v);bad["jobs"]["shard-02"]=qwrong;write(base/"wrong-result.json",bad)
    cli("runner-aggregate",j,plan,base/"wrong-result.json",d1,dwrong,fail="unequal actual RGB witness")
    bad=copy.deepcopy(v);badrec=copy.deepcopy(rr2);badrec["binding"]["run"]["job_id"]=rr1["binding"]["run"]["job_id"];badrec["binding"]["run"]["runner_name"]=rr1["binding"]["run"]["runner_name"];bad["jobs"]["shard-02"]["run"]=badrec["binding"]["run"];write(base/"duplicate-result.json",bad)
    expect_fail(lambda:rp.verify_provider_results(plan,base/"duplicate-result.json",{"shard-01":rr1,"shard-02":badrec},sha(j/"job.json"),[0,3],True),"duplicate/non-independent")
    out=result("runner-aggregate",j,plan,prov,d1,d2);assert out["aggregated"]==4 and out["missing"]==[]
    verified,_=v1.scan(j,lock,deep=True)
    assert all(verified[i][1]["decoded_rgb_sha256"]==original[i][1]["decoded_rgb_sha256"] for i in original)
    cli("runner-aggregate",j,plan,prov,d1,d2,fail="already committed")
    print({"fixture_test_only":True,"actual_fixture_frames":4,"synthetic_shards":2,"replicated_exact_common_rgb_witness":True,
           "negatives":["unapproved capacity","over capacity","overlapping core","missing actual Github context","missing provider result","different actual RGB witness","duplicate independent job","duplicate committed output"],
           "no_actual_runner_dispatched":True})

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("output",type=Path);p.add_argument("fixture_job",type=Path)
    a=p.parse_args();main(a.output.resolve(),a.fixture_job.resolve())
