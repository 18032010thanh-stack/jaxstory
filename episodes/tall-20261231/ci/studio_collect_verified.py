"""Pin and authenticate each original authored scene/retake artefact; assemble raw native-picture instructions, never concatenate bitstreams or run content from an artefact. No user footage or private assets."""
from pathlib import Path as P
import os,sys,json,subprocess as sp,hashlib,re
v=int(os.environ['V']);assert v in (1,2);cfg=json.loads(P('stitch-sources.json').read_text());assert cfg['revision']=='R10';root=P(os.environ['RUNNER_TEMP']);stage=root/'stage';stage.mkdir(parents=True,exist_ok=True);repo=os.environ['GITHUB_REPOSITORY'];assert repo=='18032010thanh-stack/jaxstory';cache={};local=os.getenv('STUDIO_OFFLINE_INVENTORY');index={i['name']:i for i in json.loads((P(local)/'official-producers.json').read_text())} if local else {};h=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def get(x):
 n=x['artifact'].format(v=v);rid=int(x['run_id']);sha=x['sha'];assert re.fullmatch(r'Tall-[A-Za-z0-9-]+',n) and re.fullmatch(r'[a-f0-9]{40}',sha)
 if n in cache:return cache[n]
 if local:
  obj=index[n];assert obj['origin']['id']==rid and obj['origin']['head_sha']==sha and obj['origin']['head_branch']=='episode/20261231-tall-v1-v2';folder=P(local)/str(obj['artifact'])
 else:
  authority=json.loads(sp.check_output(['gh','api',f'repos/{repo}/actions/runs/{rid}']));assert authority['head_sha']==sha and authority['head_branch']=='episode/20261231-tall-v1-v2';folder=root/f'original-{rid}-{n}';folder.mkdir(exist_ok=True);sp.run(['gh','run','download',str(rid),'-R',repo,'--name',n,'--dir',str(folder)],check=True)
 for l in (folder/'pictures.sha256').read_text().splitlines():
  hh,name=l.split();name=name.lstrip('*');assert name==P(name).name and h(folder/name)==hh
 cache[n]=(n,rid,sha,folder);return cache[n]
def row(x,movie,count,lo,hi):
 name,run,commit,folder=get(x);p=folder/movie;assert p.is_file() and movie==P(movie).name and 0<=lo<hi<=count;dg=h(p);assert any(l.split()[1].lstrip('*')==movie and l.split()[0]==dg for l in (folder/'pictures.sha256').read_text().splitlines())
 return dict(path=str(p.resolve()),file=movie,source_total=count,take=[lo,hi],sha256=dg,source_run=run,source_commit=commit,artifact=name)
scene=[];receipt=[]
for s,n in zip('ABCDEFGH',[96,65,79,74,52,198,55,112]):
 base=cfg['sources'][s];mv=f'TALL_{s}_V{v}_15fps.mp4';parts=[row(base,mv,n,0,n)]
 if s=='C':parts=[row(base,mv,n,0,64),row(cfg['c_tail'],f'TALL_C_CURB_V{v}_15fps.mp4',15,0,15)]
 for p in cfg['bounded'].get(str(v),[]):
  if p['scene']!=s:continue
  a,l=p['first_sample'],p['samples'];assert s in ('F','G') and (a,l)==((36,33) if s=='F' else (0,16));parts=([row(base,mv,n,0,a)] if a else [])+[row(p,p['filename'].format(v=v),l,0,l)]+([row(base,mv,n,a+l,n)] if a+l<n else [])
 assert sum(z['take'][1]-z['take'][0] for z in parts)==n;scene.append(dict(scene=s,records=parts));receipt.append(dict(scene=s,decoded_frames=n,source_slices=[{k:t for k,t in z.items() if k!='path'} for z in parts]))
(stage/'canonical-edit.json').write_text(json.dumps(scene,indent=1));(stage/'assembly_receipt.json').write_text(json.dumps(receipt,indent=1))
