"""Durable witness recovery only; no raster, protected input, stage, carry, or final approval."""
from pathlib import Path
import hashlib,json,os,re,shutil,sys,zipfile

W=(16,37,105,115)
NAME='ep02-r19-source-style-four-durable-generated-raw'
META=('runner-binding.json','runner-receipt.json','plan.json','runner-proof.json','job-provider-readback.json')
FILES=frozenset(META+tuple(v for n in W for v in (f'render_{n:08d}.png',f'receipt_{n:08d}.json')))

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def read(p):return json.loads(p.read_text())

def stage(job,proof,out):
    b=read(job/'runner-binding.json');seal=read(job/'runner-receipt.json')
    assert b['core']==[[n,n] for n in W] and seal['binding']==b and set(seal['frames'])=={str(n) for n in W}
    assert b['job_sha256']==sha(job/'job.json') and b['plan_sha256']==sha(proof/'plan.json')
    assert not b['fixture_test_only']
    run=b['run']
    for k,v in {'repository':os.environ['GITHUB_REPOSITORY'],'run_id':int(os.environ['GITHUB_RUN_ID']),'run_attempt':int(os.environ['GITHUB_RUN_ATTEMPT']),'workflow_commit':os.environ['GITHUB_SHA'],'job_key':'ep02-native'}.items():assert run[k]==v
    sources={n:(job if n.startswith('runner-') and n!='runner-proof.json' else proof)/n for n in META}
    for n in W:
        stem=f'{n:08d}';matches=list((job/'chunks').glob(f'{stem}-{stem}-*'))
        assert len(matches)==1 and re.fullmatch(rf'{stem}-{stem}-[0-9a-f]{{12}}',matches[0].name)
        d=matches[0];assert d.is_dir() and not d.is_symlink()
        png=d/f'render_{stem}.png';receipt=d/'receipt.json'
        r=read(receipt);p=r['frames'][str(n)];s=seal['frames'][str(n)]
        assert r['first']==r['last']==n and r['kind']=='raw' and r['lock_sha256']==b['job_sha256']
        assert [p['width'],p['height']]==[1080,1920] and p['file']==png.name and p['file_sha256']==s['file_sha256']==sha(png)
        assert p['decoded_rgb_sha256']==s['rgb_sha256']
        sources[png.name]=png;sources[f'receipt_{stem}.json']=receipt
    assert set(sources)==FILES and all(p.is_file() and not p.is_symlink() for p in sources.values())
    out.mkdir(parents=True,exist_ok=False)
    for n,p in sources.items():shutil.copyfile(p,out/n)
    assert frozenset(p.name for p in out.iterdir())==FILES

def verify_archive(raw,api,expected_files,digest_for,artifact_id,artifact_name,run_id,head_sha):
    assert api['id']==artifact_id and not api['expired'] and api['name']==artifact_name
    assert api['workflow_run']['id']==run_id and api['workflow_run']['head_sha']==head_sha
    assert api['digest']=='sha256:'+sha(raw)
    with zipfile.ZipFile(raw) as z:
        assert len(z.namelist())==len(expected_files) and set(z.namelist())==set(expected_files)
        for n in expected_files:
            assert 0<z.getinfo(n).file_size<30_000_000
            with z.open(n) as f:
                assert hashlib.file_digest(f,'sha256').hexdigest()==digest_for(n)
    print('Exact GitHub durable generated raw archive verified',artifact_id,len(expected_files),'files')

def main(argv):
    mode=argv[1]
    if mode=='stage':
        assert os.environ['GITHUB_ACTIONS']=='true' and os.environ['RUNNER_ENVIRONMENT']=='github-hosted'
        stage(*map(Path,argv[2:5]))
    elif mode=='readback':
        a,raw,api,out=Path(argv[2]),Path(argv[3]),Path(argv[4]),Path(argv[5])
        verify_archive(raw,read(api),FILES,lambda n:sha(out/n),int(str(a)),NAME,int(os.environ['GITHUB_RUN_ID']),os.environ['GITHUB_SHA'])
    else:raise ValueError(mode)
if __name__=='__main__':main(sys.argv)
