"""Produce the two compact, silent native-picture masters only. Authenticated artifacts are this exact episode/run/revision.
No source reference, local native, faces, soundtrack, captions, or user credentials are copied into outputs.
"""
from pathlib import Path
import os,sys,json,zipfile,tempfile,hashlib,urllib.request,urllib.parse,subprocess as sp,shutil,re
REPO='18032010thanh-stack/jaxstory';BRANCH='jax/dad-strength-20261231';v=os.environ['DAD_VER'];assert v in ['V1','V2'] and os.environ.get('GITHUB_REPOSITORY')==REPO
cfg=json.loads(Path(sys.argv[1]).read_text());runs=cfg['runs'];assert set(runs)=={'base','pond','detail','hedge','counter','rebound'}
for a in runs.values():assert isinstance(a['id'],int) and a['id']>0 and re.fullmatch('[0-9a-f]{40}',a['sha'])
W=Path(os.environ['RUNNER_TEMP'])/('dad-edit-'+v);W.mkdir(exist_ok=True);PUB=Path(os.environ['RUNNER_TEMP'])/('dad-master-'+v);PUB.mkdir(exist_ok=True);parts=W/'segments';parts.mkdir(exist_ok=True);report={};token=os.environ['GH_TOKEN'];assert token;api='https://api.github.com/repos/'+REPO
class Redirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,headers,newurl):
  t=super().redirect_request(req,fp,code,msg,headers,newurl)
  if t:
   # GitHub authorizes the initial API request; signed blob hosts must never see the Actions token.
   if urllib.parse.urlparse(newurl).scheme!='https':raise RuntimeError('non-TLS redirect rejected')
   if urllib.parse.urlparse(newurl).hostname!='api.github.com':
    t.remove_header('Authorization');t.remove_header('X-Github-Api-Version')
  return t
opener=urllib.request.build_opener(Redirect)
def request(url):
 assert url.startswith(api+'/');return opener.open(urllib.request.Request(url,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'native-episode-editor'}),timeout=180)
def get(path):
 with request(api+path) as r:return json.load(r)
assets={}
for name,IDs in runs.items():
 a=get('/actions/runs/'+str(IDs['id']));assert a['head_sha']==IDs['sha'] and a['head_branch']==BRANCH and a['head_repository']['full_name']==REPO and a['status']=='completed' and a['conclusion']=='success',(name,a['status'],a['conclusion'])
 ls=get('/actions/runs/'+str(IDs['id'])+'/artifacts?per_page=100')['artifacts'];assets[name]={t['name']:t for t in ls if not t['expired']};assert len(assets[name])<=64
def H(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  while b:=f.read(4*1024*1024):h.update(b)
 return h.hexdigest()
def fetch(kind,a,z,rgb=False):
 suf='RGB-archive' if rgb else 'rendered';lookup='dad-'+v+f'-{a}-{z}-'+suf;item=assets[kind][lookup];id=int(item['id']);prefix=f'DAD-{v}-{a}-{z}';dest=W/str(id);dest.mkdir(exist_ok=True);expected=[prefix+h for h in (['-rgb.mkv','-ffv1-rgb-framemd5.txt'] if rgb else ['.mp4','-frames.jsonl','-lineage.txt','-sha256.txt'])];p=dest/(prefix+('-rgb.mkv' if rgb else '.mp4'))
 if not p.exists():
  with tempfile.NamedTemporaryFile(dir=W) as tt:
   with request(api+'/actions/artifacts/'+str(id)+'/zip') as r:shutil.copyfileobj(r,tt,2*1024*1024)
   tt.flush()
   with zipfile.ZipFile(tt.name) as Z:
    assert sorted(Z.namelist())==sorted(expected),(id,Z.namelist())
    for fi in Z.infolist():
     assert len(Path(fi.filename).parts)==1
     with Z.open(fi) as inf,(dest/fi.filename).open('wb') as of:shutil.copyfileobj(inf,of,2*1024*1024)
 if rgb:
  d=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,pix_fmt','-of','json',str(p)]))['streams'][0];assert (d['width'],d['height'],d['codec_name'],d['pix_fmt'])==(1080,1920,'ffv1','bgr0')
  m=(dest/(prefix+'-ffv1-rgb-framemd5.txt')).read_text().splitlines();md=[t.rsplit(',',1)[-1].strip() for t in m if t and not t.startswith('#')];assert len(md)==z-a+1
 else:
  assert H(p)==(dest/(prefix+'-sha256.txt')).read_text().strip()
  receipt=[json.loads(q) for q in (dest/(prefix+'-frames.jsonl')).read_text().splitlines()];assert [j['ordinal'] for j in receipt]==list(range(a,z+1));assert all(j['samples']==4 and j['render_size']==[1080,1920] for j in receipt)
 return p,id
FF=['ffmpeg','-v','error','-nostdin','-y'];S=[(0,296),(297,536),(537,860),(861,1226),(1227,1481),(1482,1961),(1962,2402),(2403,2915)];patches={1:('hedge',(474,613),[474,477,479]),2:('hedge',(474,613),[608,610,613]),4:('pond',(1420,1481),[1420,1424,1428,1430,1431]),5:('detail',(1618,1723),[1618,1621,1623,1718,1720,1723]),6:('counter',(2340,2402),[2340,2342,2345]),7:('detail',(2642,2817),[2642,2647,2653,2810,2813,2817])}
def probe(p,n):
 v0=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,codec_type,width,height,r_frame_rate,nb_frames,time_base','-of','json',str(p)]))['streams'];assert len(v0)==1 and (v0[0]['codec_name'],v0[0]['width'],v0[0]['height'],v0[0]['r_frame_rate'],int(v0[0]['nb_frames']))==('h264',1080,1920,'60/1',n),(p,v0);return v0[0]
def guards(p,first,ts):
 f='select='+'+'.join('eq(n\\,'+str(t-first)+')' for t in ts)
 cp=sp.Popen(FF+['-threads','2','-i',str(p),'-vf',f,'-fps_mode','vfr','-frames:v',str(len(ts)),'-f','rawvideo','-pix_fmt','rgb24','pipe:1'],stdout=sp.PIPE);out={};n=1080*1920*3
 for t in ts:
  raw=cp.stdout.read(n);assert len(raw)==n;out[t]=hashlib.sha256(raw).hexdigest()
 assert len(cp.stdout.read())==0 and cp.wait()==0;return out
for i,(a,z) in enumerate(S):
 src,id=fetch('base',a,z);probe(src,z-a+1);out=parts/f'S{i+1:02}.mp4';row={'base_rendered_id':id,'source_ordinals':[a,z],'generated_frames':z-a+1}
 if i==7:
  # Three native sources: full base, the verified upper-body recoil/pain pickup and the already-good standing/shadow pickup.
  # The two pickups intentionally overlap the first six genuine shadow frames. No old incorrect wrist frame is reused.
  s9,id9=fetch('detail',2642,2817);s13,id13=fetch('rebound',2551,2659);probe(s9,176);probe(s13,109);base,rb=fetch('base',2403,2915,True);sh,rs=fetch('detail',2642,2817,True);hit,rh=fetch('rebound',2551,2659,True);proofmap={}
  for pg,origin,ls in [(hit,2551,[2551,2554,2556]),(sh,2642,[2642,2647,2653,2810,2813,2817])]:
   bb=guards(base,2403,ls);nn=guards(pg,origin,ls);assert bb==nn,('INDEPENDENT_NATIVE_BASE_MISMATCH',v,ls);proofmap.update(bb)
  ga=[2654,2656,2659];gg=guards(sh,2642,ga);nn=guards(hit,2551,ga);assert gg==nn,('NATIVE_REBOUND_SHADOW_OVERLAP_MISMATCH',v,ga)
  lin=next(s13.parent.glob('*-lineage.txt'));adj={int(q.split()[0]):q.split()[1] for q in lin.read_text().splitlines() if q.endswith(' adjacent')}
  x=guards(base,2403,[2550]);y=guards(sh,2642,[2660]);assert x[2550]==adj[2550] and y[2660]==adj[2660];proofmap.update(x);gg.update(y)
  fl='[0:v]split=2[first][last];[first]trim=start_frame=0:end_frame=148,setpts=PTS-STARTPTS[A];[1:v]trim=start_frame=0:end_frame=103,setpts=PTS-STARTPTS[B];[2:v]trim=start_frame=12:end_frame=176,setpts=PTS-STARTPTS[C];[last]trim=start_frame=415:end_frame=513,setpts=PTS-STARTPTS[D];[A][B][C][D]concat=n=4:v=1:a=0[o]'
  sp.run(FF+['-threads','2','-i',str(base),'-threads','2','-i',str(hit),'-threads','2','-i',str(sh),'-filter_complex',fl,'-map','[o]','-c:v','libx264','-threads','3','-preset','fast','-crf','15','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-an','-movflags','+faststart',str(out)],check=True)
  row.update({'bounded_retakes':[[2551,2659],[2642,2817]],'verified_original_RGB_overlap':proofmap,'verified_rebound_shadow_join':gg,'base_lossless':rb,'shadow_lossless':rs,'rebound_lossless':rh,'shadow_rendered':id9,'rebound_rendered':id13,'kept_absolute_ranges':[[2403,2550],[2551,2653],[2654,2817],[2818,2915]]});shutil.copy2(out,PUB/f'DAD_{v}_S08_NATIVE_CORRECTED.mp4');base.unlink();hit.unlink();sh.unlink()
 elif i not in patches:shutil.copy2(src,out)
 else:
  kind,(aa,zz),g=patches[i];ret,rd=fetch(kind,aa,zz);probe(ret,zz-aa+1);base,rb=fetch('base',a,z,True);patch,rp=fetch(kind,aa,zz,True)
  # Decode guard RGBs rather than comparing PNG bytes or trusting dimensions/count.
  gs=guards(base,a,g);gt=guards(patch,aa,g);assert gs==gt,('INDEPENDENT_RENDER_GUARD_MISMATCH',v,i+1,[t for t in g if gs[t]!=gt[t]])
  exterior=1419 if i==4 else 473 if i==1 else 614 if i==2 else 2339 if i==6 else None
  if exterior is not None:
   lin=next(ret.parent.glob('*-lineage.txt'));ext={int(q.split()[0]):q.split()[1] for q in lin.read_text().splitlines() if q.endswith(' adjacent')};before=guards(base,a,[exterior]);assert before[exterior]==ext[exterior];gs.update(before)
  if i==6:
   nextfile,_=fetch('base',2403,2915);nextline=next(nextfile.parent.glob('*-lineage.txt'));line=next(ret.parent.glob('*-lineage.txt'));nexts={int(k.split()[0]):k.split()[1] for k in nextline.read_text().splitlines() if k.endswith(' internal')};ret_adjacent={int(k.split()[0]):k.split()[1] for k in line.read_text().splitlines() if k.endswith(' adjacent')};assert nexts[2403]==ret_adjacent[2403];gs[2403]=nexts[2403]
  lo,hi=max(a,aa),min(z,zz);before=lo>a;after=hi<z;chunks=[];op=[]
  if before and after:op.append('[0:v]split=2[bs][be]');left,right='[bs]','[be]'
  else:left=right='[0:v]'
  if before:op.append(left+f'trim=start_frame=0:end_frame={lo-a},setpts=PTS-STARTPTS[A]');chunks.append('[A]')
  op.append(f'[1:v]trim=start_frame={lo-aa}:end_frame={hi-aa+1},setpts=PTS-STARTPTS[B]');chunks.append('[B]')
  if after:op.append(right+f'trim=start_frame={hi-a+1}:end_frame={z-a+1},setpts=PTS-STARTPTS[C]');chunks.append('[C]')
  op.append(''.join(chunks)+f'concat=n={len(chunks)}:v=1:a=0[o]');fl=';'.join(op)
  sp.run(FF+['-threads','2','-i',str(base),'-threads','2','-i',str(patch),'-filter_complex',fl,'-map','[o]','-c:v','libx264','-threads','3','-preset','fast','-crf','15','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-an','-movflags','+faststart',str(out)],check=True);row.update({'bounded_retake':[aa,zz],'verified_original_RGB_overlap':gs,'base_lossless':rb,'bounded_lossless':rp,'bounded_rendered':rd});shutil.copy2(out,PUB/f'DAD_{v}_S{i+1:02}_NATIVE_CORRECTED.mp4')
  # These are our own ephemeral verified RGB extractions; remote archives remain untouched.
  base.unlink();patch.unlink()
 probe(out,z-a+1);row['physical_scene_sha256']=H(out);report[f'S{i+1:02}']=row;print('Finished genuine full scene',v,i+1,z-a+1,flush=True)
listing=W/'parts.txt';listing.write_text(''.join("file '"+str((parts/f'S{i+1:02}.mp4').resolve())+"'\n" for i in range(8)));out=PUB/f'DAD_{v}_FULL_1080_SILENT.mp4';sp.run(FF+['-f','concat','-safe','0','-i',str(listing),'-map','0:v:0','-c:v','copy','-an','-movflags','+faststart',str(out)],check=True);probe(out,2916);sp.run(FF+['-threads','2','-i',str(out),'-f','null','-'],check=True);pts=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_frames','-show_entries','frame=best_effort_timestamp','-of','csv=p=0',str(out)],text=True).splitlines();pts=[int(t.split(',')[0]) for t in pts if t.strip() and t.split(',')[0].isdigit()];assert len(pts)==2916 and pts[0]==0 and len({b-a for a,b in zip(pts,pts[1:])})==1;(PUB/'picture-verification.json').write_text(json.dumps({'version':v,'scope':'silent generated native picture only; full narration/optional caption private; no artistic release claim','run_bindings':runs,'scene_artifacts':report,'raw_timeline_count':len(pts),'pts_tick':pts[1]-pts[0],'h264_sha256':H(out),'bytes':out.stat().st_size},indent=2));print('TRUE COMPLETE SILENT EPISODE',v,2916,H(out),flush=True)
