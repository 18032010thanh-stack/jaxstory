"""Direct actual SPELL H4b owner720 scene input. Restricted native never plaintext in GitHub."""
from pathlib import Path
import os,sys,json,hashlib,zipfile,io,time,urllib.request,urllib.error,re,stat
import transport_probe as c
import public_v11_runner as r
EXPECTED='3eee1c3d37066d1cf79bc6b119a313fcb9a22aec2dabbe122fec84d4d144bb82'
NATIVE='935470ba15a4f11a5a68696d8d5f840aa49e004b3447b8e19af3b8f32ef6af15'
REPO='18032010thanh-stack/jaxstory'
BRANCH='jax-family-four-spelling-20261231'
def need(x,m):
 if not x:raise RuntimeError(m)
def key(w):
 need(os.environ.get('GITHUB_ACTIONS')=='true'and os.environ.get('GITHUB_REF')=='refs/heads/'+BRANCH and r.ctx()['repository']==REPO and r.ctx()['job']=='scene-production-v11','authorized exact current scene');w=Path(w);w.mkdir(mode=0o700,parents=True,exist_ok=False);p=w/'public';p.mkdir(mode=0o700);fp=c.keygen(w/'private.pem',p/'runner-public.pem');ctx={**r.ctx(),'challenge':os.urandom(32).hex(),'package_sha256':EXPECTED};r.record(p/'context.json',{'context':ctx,'fingerprint':fp})
def get(url,maxbytes):
 req=urllib.request.Request(url+'?v='+str(time.time_ns()),headers={'Cache-Control':'no-cache','User-Agent':'jax-scene-private'})
 with urllib.request.urlopen(req,timeout=45) as f:return f.read(maxbytes+1)
def receive(w,stage,url,tool,rootpub,out):
 w,stage,out=map(Path,(w,stage,out));ticket=r.read(w/'public/context.json');ctx=ticket['context'];need(all(ctx[k]==v for k,v in r.ctx().items()),'actual runner context');deadline=time.monotonic()+1800;manifest=None
 while time.monotonic()<deadline:
  try:
   raw=get(url+'/input-manifest.json',500000);manifest=json.loads(raw);break
  except (OSError,ValueError,urllib.error.HTTPError):time.sleep(5)
 need(manifest is not None and manifest['context']==ctx and manifest['package_sha256']==EXPECTED,'missing or wrong input manifest');pieces=manifest['chunks'];need(1<=len(pieces)<=128,'chunk count');parts=[]
 for i,x in enumerate(pieces):
  name=f'input-{i:03d}.enc';need(x['name']==name and 0<x['bytes']<=2097152 and re.fullmatch('[0-9a-f]{64}',x['sha256']),'chunk manifest');data=get(url+'/'+name,x['bytes']);need(len(data)==x['bytes'] and c.digest(data)==x['sha256'],'ciphertext chunk digest mismatch');parts.append(data)
 blob=b''.join(parts);need(c.digest(blob)==manifest['ciphertext_sha256'],'ciphertext digest');raw=c.decrypt(w/'private.pem',blob,{**ctx,'direction':'scene-input'});need(len(raw)==52465814 and c.digest(raw)==EXPECTED,'exact approved input ZIP mismatch');(w/'private.pem').unlink();stage.mkdir(mode=0o700,parents=True,exist_ok=False);out.mkdir(mode=0o700,parents=True,exist_ok=False)
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  files=z.infolist();need(len(files)==131 and sum(f.file_size for f in files)==96255971 and len(set(f.filename for f in files))==131,'wrong archive closure')
  for f in files:
   p=Path(f.filename);need(p.parts[0]=='scene' and not p.is_absolute() and '..' not in p.parts and '\\' not in f.filename and not f.is_dir() and stat.S_IFMT(f.external_attr>>16) in (0,stat.S_IFREG) and p.suffix.lower() not in {'.key','.pem','.mp4','.wav','.mp3'},'unsafe input member');dest=stage/p;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(z.read(f))
 job=stage/'scene';need(r.digest(job/'MANIFEST.json')=='7f25b01dee3f8747a9d42816ce7b16b7d462845884608fbcc2f24d23e0c5d7c1','exact source native manifest changed');M=r.read(job/'MANIFEST.json');need(set(M['files'])=={str(q.relative_to(job))for q in job.rglob('*')if q.is_file()}-{'MANIFEST.json'},'unmanifested source payload');need(all((job/n).stat().st_size==x['bytes']and r.digest(job/n)==x['sha256']for n,x in M['files'].items()),'exact manifest native file digest');s=r.read(job/'spec.json');need(s['episode']=='family-spelling' and s['scene']=='scene-H4b' and s['attempt']=='v11-nine-roles-s17-720-source-motion-expression-r04' and s['stage']=='V1.1' and s['resolution']==[720,1280] and s['resolution_policy']=='family_four_owner_720_20270101' and s['output_ordinals']==[564,600],'wrong scene scope');need(r.digest(job/'native.blend')==NATIVE,'native mismatch');r.run(stage/'collect.log',[sys.executable,tool,'style-collect',job,job/'native.json','--threads','4']);native=r.read(job/'native.json');need(native['frame_range']==[564,600] and native['resolution']==[720,1280] and native['native_sha256']==r.digest(job/'native.blend'),'collector mismatch');r.record(out/'preflight-public.json',{'context':r.ctx(),'native_sha256':r.digest(job/'native.blend'),'snapshot_sha256':r.digest(job/'native.json'),'frames':37,'resolution':[720,1280],'package_sha256':EXPECTED,'status':'actual source-bound native production gate; no visual approval'});r.encrypt_checkpoint(stage,out/'prep-private.enc',rootpub,'prep-private',lambda p:p.parts[0]=='scene' or p.name=='collect.log')
def main():
 op=sys.argv[1]
 if op=='key':key(sys.argv[2])
 elif op=='receive':receive(*sys.argv[2:])
 else:raise ValueError('invalid operation')
if __name__=='__main__':main()
