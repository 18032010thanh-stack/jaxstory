"""Read-only recovery inventory; cannot authorize or start jobs. Insists on exact SHA and nonexpired upload, then proposes MISSING-ONLY scene ranges."""
import json,sys,os,math
from pathlib import Path as P
counts={'A':383,'B':261,'C':315,'D':297,'E':207,'F':792,'G':221,'H':448}
def inventory(artifacts,run_id,sha):
 names={};rejected=[]
 for x in artifacts:
  tag=x.get('name','');producer=x.get('workflow_run') or {};status=(not x.get('expired',False) and int(producer.get('id',run_id))==int(run_id) and producer.get('head_sha',sha)==sha)
  if tag.startswith('Tall-True60-') and status:
   if tag in names:rejected.append([tag,'ambiguous duplicate, must verify first']);names[tag]=None
   else:names[tag]={'artifact_id':x['id'],'bytes':x.get('size_in_bytes'),'digest':x.get('digest'),'reference_commit':sha}
 need=[];ready=[]
 for v in [1,2]:
  for scene,n in counts.items():
   parts=[]
   for k in range(math.ceil(n/120)):
    name=f'Tall-True60-{scene}-V{v}-chunk{k}';r=names.get(name)
    if r:ready.append(dict(v=v,scene=scene,k=k,name=name,**r))
    else:parts.append(dict(k=k,native=[k*120+1,min(n,(k+1)*120)]))
   if parts:
    kept=[r['k'] for r in ready if r['scene']==scene and r['v']==v];need.append(dict(v=v,scene=scene,missing=parts,retained=kept,overlap_policy='recover entire intentionally missing scene on one authorized machine' if not kept else 'check marked same native/renderer/settings and at least two edge/drift RGB fingerprints against retained actual lossless source before mixing'))
 return {'run_id':run_id,'source_sha':sha,'native_frames_per_film':2924,'necessary_artifacts':sum(math.ceil(n/120)*2 for n in counts.values()),'ready':ready,'missing_groups':need,'ambiguities':rejected,'warning':'Availability only. Before reuse verify checksum manifest, all expected source ordinals, native signatures, compatible RGB proof, and full stream decode. Never infer artistic PASS or encode 15Hz review as substitute.'}
if __name__=='__main__':
 # Input is authenticated connector's paginated JSON array, not an unauthenticated status search. No network access or mutation inside this script.
 if len(sys.argv)!=5:raise SystemExit('recovery_plan.py input.json producing-run-id producing-commit output.json')
 raw=json.load(open(sys.argv[1]));a=raw if isinstance(raw,list) else raw['artifacts'];out=inventory(a,int(sys.argv[2]),sys.argv[3]);P(sys.argv[4]).write_text(json.dumps(out,indent=1));print('expected',out['necessary_artifacts'],'present',len(out['ready']),'missing scenes',len(out['missing_groups']))
