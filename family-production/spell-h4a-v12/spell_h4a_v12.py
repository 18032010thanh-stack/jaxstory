"""Actual scoped Family SPELL H4a V1.2 production from authenticated completed V1.1. Public source code only.
Private current native input arrives as the exact encrypted closure; no plaintext source media or rigs in repository.
"""
import os,sys,zipfile,io,json,time,re,stat,urllib.request,urllib.error
from pathlib import Path
import public_v11_runner as r
import transport_probe as c
REPO='18032010thanh-stack/jaxstory'
BRANCH='jax-family-four-spelling-20261231'
RANGE=[540,563]
PLANNED={'native.json','physical.json','physical-evidence.json','qa-native-proof.json','root-native-proof.json'}
def need(x,msg):
    if not x:raise RuntimeError(msg)
def pinned(f):
    g=r.read(f)
    need(g['schema']==1 and g['repository']==REPO and g['branch']==BRANCH and g['output_ordinals']==RANGE and g['witness_ordinals']==[540,563],'exact admitted scene required')
    for k in ('source_input_artifact_sha256','source_witness_artifact_sha256','v11_job_sha256','v11_native_sha256','stock_v11_lock_sha256','v11_fixed_sha256','contract_sha256','source_clock_sha256','donor_snapshot_sha256','v12_native_sha256','v12_art_delta_sha256','closure_zip_sha256','closure_manifest_sha256'):
        need(re.fullmatch('[0-9a-f]{64}',g[k]),'digest admission invalid')
    need(0<g['closure_zip_bytes']<128*1024*1024 and g['closure_entries']<250 and 0<g['closure_raw_bytes']<300000000,'input size bound')
    return g
def environment():
    e=r.ctx();need(os.environ.get('GITHUB_ACTIONS')=='true'and e['repository']==REPO and e['job']=='scene-production-v12'and int(e['run_attempt'])==1 and os.environ.get('GITHUB_REF')=='refs/heads/'+BRANCH,'authorized exact GitHub branch/job only');return e
def key(a,w):
    g=pinned(a);e=environment();w.mkdir(mode=0o700,parents=True,exist_ok=False);p=w/'public';p.mkdir(mode=0o700);fp=c.keygen(w/'private.pem',p/'runner-public.pem');ctx={**e,'challenge':os.urandom(32).hex(),'admission_sha256':r.digest(a),'package_sha256':g['closure_zip_sha256']};r.record(p/'context.json',{'context':ctx,'fingerprint':fp})
def gh(path):
    req=urllib.request.Request('https://api.github.com/repos/'+REPO+'/actions/'+path,headers={'Authorization':'Bearer '+os.environ['GITHUB_TOKEN'],'Accept':'application/vnd.github+json','User-Agent':'jax-spell-h4a-native'})
    with urllib.request.urlopen(req,timeout=25)as resp:return json.load(resp)
def prior(g):
    run=gh('runs/'+str(g['source_run_id']));job=gh('jobs/'+str(g['source_job_id']))
    need(run['id']==g['source_run_id']and run['head_branch']==BRANCH and run['head_sha']==g['source_workflow_commit']and run['status']=='completed'and run['conclusion']=='success'and job['id']==g['source_job_id']and job['run_id']==run['id']and job['status']=='completed'and job['conclusion']=='success','prior completed current V1.1 not verified')
    for typ,name in [('input','input-lock-private'),('witness','witness-private')]:
        a=gh('artifacts/'+str(g['source_'+typ+'_artifact_id']));need(a['id']==g['source_'+typ+'_artifact_id']and a['workflow_run']['id']==run['id']and not a['expired']and a['digest']=='sha256:'+g['source_'+typ+'_artifact_sha256']and a['name']=='jax-spell-h4a-720-'+name+'-'+str(run['id']),'prior exact authorized provider artifact digest/name mismatch')
def get(base,name,maxsize):
    req=urllib.request.Request(base+'/'+name+'?q='+str(time.time_ns()),headers={'Cache-Control':'no-cache','User-Agent':'jax-spell-h4a-v12'})
    with urllib.request.urlopen(req,timeout=45)as resp:x=resp.read(maxsize+1)
    need(len(x)<=maxsize,'payload size limit');return x
def receive(a,k,w,base,tool,pub):
    g=pinned(a);e=environment();t=r.read(k/'public/context.json')['context'];need(all(t[n]==v for n,v in e.items()),'fresh runner context mismatch');prior(g)
    deadline=time.monotonic()+1800;mi=None
    while time.monotonic()<deadline:
        try:mi=json.loads(get(base,'input-manifest.json',524288));break
        except(OSError,ValueError):time.sleep(4)
    need(mi is not None and mi['context']==t and mi['package_sha256']==g['closure_zip_sha256'],'wrong current encrypted input');pieces=mi['chunks'];need(1<=len(pieces)<=128,'chunk bound');parts=[]
    for i,x in enumerate(pieces):
        n=f'input-{i:03d}.enc';need(x['name']==n and 0<x['bytes']<=2097152 and re.fullmatch('[0-9a-f]{64}',x['sha256']),'chunk admission');b=get(base,n,x['bytes']);need(len(b)==x['bytes']and c.digest(b)==x['sha256'],'ciphertext digest/frame');parts.append(b)
    blob=b''.join(parts);need(c.digest(blob)==mi['ciphertext_sha256'],'ciphertext mismatch');raw=c.decrypt(k/'private.pem',blob,{**t,'direction':'scene-input'});need(len(raw)==g['closure_zip_bytes']and c.digest(raw)==g['closure_zip_sha256'],'actual approved private ZIP mismatch');(k/'private.pem').unlink()
    w.mkdir(mode=0o700,parents=True,exist_ok=False);ctrl=w/'controller';ctrl.mkdir(mode=0o700);out=w/'output';out.mkdir(mode=0o700)
    with zipfile.ZipFile(io.BytesIO(raw))as z:
        li=z.infolist();need(len(li)==g['closure_entries']and sum(x.file_size for x in li)==g['closure_raw_bytes']and len({x.filename for x in li})==len(li),'exact closure entries/bytes')
        for x in li:
            n=x.filename;q=Path(n);need(len(q.parts)>=2 and q.parts[0]=='scene'and not q.is_absolute()and '..'not in q.parts and '\\'not in n and not x.is_dir()and stat.S_IFMT(x.external_attr>>16)in(0,stat.S_IFREG)and q.suffix.lower()in{'.json','.jsonl','.py','.txt','.srt','.blend','.png','.dat'}and q.name not in {'source.png','modified.png','job.json'}and not any(a.startswith('PRIVATE')or a in {'chunks','v11-review'}for a in q.parts),'unexpected private media/input member')
            dest=w/q;dest.parent.mkdir(mode=0o700,parents=True,exist_ok=True);dest.write_bytes(z.read(x))
    d=w/'scene';m=d/'MANIFEST.json';need(r.digest(m)==g['closure_manifest_sha256'],'manifest changed');z=r.read(m);need(set(z['runtime_paths_not_yet_present'])==PLANNED and set(z['files'])=={str(x.relative_to(d))for x in d.rglob('*')if x.is_file()}-{'MANIFEST.json'},'unbound private scene file closure')
    for n,v in z['files'].items():need((d/n).stat().st_size==v['bytes']and r.digest(d/n)==v['sha256'],'private closure file digest')
    s=r.read(d/'spec.json');expected={'episode':'family-spelling','scene':'scene-H4a','attempt':'v12-nine-roles-s16-720-bright-entry','stage':'V1.2','output_ordinals':RANGE,'resolution':[720,1280],'resolution_policy':'family_four_owner_720_20270101','execution_policy':'github_actions_only','native_blend':'native.blend','v11_lock':'v11-lock.json'}
    need(all(s.get(n)==v for n,v in expected.items())and PLANNED<=set(s['dependencies'])and all(not(d/n).exists()for n in PLANNED),'actual stage/profile/fresh evidence scope differs')
    for n,v in [('native.blend','v12_native_sha256'),('v11-lock.json','stock_v11_lock_sha256'),('contract.json','contract_sha256'),('source-clock.json','source_clock_sha256'),('donor.json','donor_snapshot_sha256'),('art-delta-receipt.json','v12_art_delta_sha256')]:need(r.digest(d/n)==g[v],'actual stage dependency digest mismatch')
    lock=r.read(d/'v11-lock.json');art=r.read(d/'art-delta-receipt.json');need(lock['schema']==1 and lock['stage']=='V1.1'and lock['status']=='LOCKED'and lock['job_sha256']==g['v11_job_sha256']and lock['fixed_sha256']==g['v11_fixed_sha256']and set(x['output_ordinal']for x in lock['witness_metadata'])=={540,563}and art['basis_native_sha256']==g['v11_native_sha256']and art['v11_lock_sha256']==g['stock_v11_lock_sha256']and art['actual_new_native_sha256']==g['v12_native_sha256'],'current stock lock/art continuation differs')
    log=ctrl/'v12-stage.log';r.run(log,[sys.executable,tool,'style-collect',d,d/'native.json','--threads','4'])
    sn=r.read(d/'native.json');need(sn['native_sha256']==g['v12_native_sha256']and sn['frame_range']==RANGE and sn['resolution']==[720,1280]and len(sn['frames'])==24,'actual current capture differs')
    # Preserve all stock fixed keys, not just pose count. Full official style.init after actual three-role physical gate.
    sys.path.insert(0,str(tool.parent.resolve()));import v1
    C=r.read(d/'contract.json')
    fixed={'contract_sha256':r.digest(d/'contract.json'),'story_sha256':C['story_sha256'],'clock_sha256':C['source_clock_sha256'],'range':RANGE,'blender_first_frame':s['blender_first_frame'],'fps':sn['fps'],'resolution':sn['resolution'],'camera_render_mapping':sn['camera_render_mapping'],'cinematic_plan_sha256':r.digest(d/'cinematic.json'),'role_inventory':sn['roles'],'cameras':sn['cameras'],'prop_anchors':sn['prop_anchors'],'actor_identities':sn['actor_identities'],'frame_fixed':{k:f['fixed']for k,f in sn['frames'].items()}}
    need(fixed==lock['fixed']and v1.style.hashval(fixed)==lock['fixed_sha256'],'V1.2 fixed state changed; reopen V1.1, never relax')
    need(v1.style.hashval({k:f['art']for k,f in sn['frames'].items()})!=lock['art_sha256'],'no actual source art delta')
    r.record(out/'v12-prep-public.json',{'context':e,'source_artifact_id':g['source_input_artifact_id'],'v11_lock_sha256':g['stock_v11_lock_sha256'],'job_sha256':g['v11_job_sha256'],'native_sha256':sn['native_sha256'],'snapshot_sha256':r.digest(d/'native.json'),'fixed_sha256':lock['fixed_sha256'],'frames':24,'resolution':[720,1280],'package_sha256':g['closure_zip_sha256'],'status':'actual full V1.2 fixed-state native captured; explicit independent/root/producer physical QA pending'})
    r.encrypt_checkpoint(w,out/'v12-prep-private.enc',pub,'v12-prep-private',lambda p:p.parts[0]=='scene')
def freeze(w,base,tool,pub):
    environment();d=w/'scene';ct=w/'controller';out=w/'output';basis={'native_sha256':r.digest(d/'native.blend'),'snapshot_sha256':r.digest(d/'native.json'),'v11_lock_sha256':r.digest(d/'v11-lock.json')};g=r.wait_control(base,'v12-preflight-approved',basis,maxwait=1800)
    jfiles=PLANNED-{'native.json'}
    need(g['decision']=='freeze_exact_v12_after_three_role_physical_review'and set(g['files'])==set(g['sha256'])==jfiles,'actual current three-role physical packet required')
    for n,st in g['files'].items():
        raw=st.encode();need(c.digest(raw)==g['sha256'][n]and len(raw)<=1500000,'physical gate input digest');(d/n).write_bytes(raw)
    log=ct/'v12-stage.log';r.run(log,[sys.executable,tool,'init',d]);r.run(log,[sys.executable,tool,'checkpoint',d,w/'v12-store','v12-input']);m=w/'v12-store/snapshots/v12-input.json';r.run(log,[sys.executable,tool,'restore',w/'v12-store',w/'restored','v12-input',r.digest(m)]);r.run(log,[sys.executable,tool,'plan',w/'restored','--deep'])
    r.record(out/'v12-input-public.json',{'context':r.ctx(),'manifest_sha256':r.digest(m),'job_sha256':r.digest(d/'job.json'),'v11_lock_sha256':basis['v11_lock_sha256'],'frames':24,'status':'actual current V1.2 input frozen, clean restored; external restore gate before entire scene'})
    r.encrypt_checkpoint(w,out/'v12-input-private.enc',pub,'v12-input-private',lambda p:p.parts[0]=='v12-store')
if __name__=='__main__':
    os.umask(0o077);cmd=sys.argv[1];a=sys.argv[2:]
    if cmd=='key':key(Path(a[0]),Path(a[1]))
    elif cmd=='prepare':receive(*[Path(a[i])if i!=3 else a[i] for i in range(6)])
    elif cmd=='freeze':freeze(Path(a[0]),a[1],Path(a[2]),Path(a[3]))
    else:raise ValueError('unknown stage operation')
