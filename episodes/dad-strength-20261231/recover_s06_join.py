"""Join only the one missing original-native V2 1482..1961. Authoring source cafc7ec04d7b61be3b37a60b1780324dca56967f, no additional animation work on valid ranges."""
from pathlib import Path
import hashlib,json,os,urllib.request as ur,urllib.parse as up,subprocess as sp,zipfile,tempfile,shutil,re,time
repo='18032010thanh-stack/jaxstory';branch='jax/dad-strength-20261231';native='cafc7ec04d7b61be3b37a60b1780324dca56967f'
assert os.environ['GITHUB_REPOSITORY']==repo and os.environ['GITHUB_REF_NAME']==branch
rt=Path(os.environ['RUNNER_TEMP']);W=rt/'repairs-intermediate';W.mkdir();out=rt/'dad-recovered-rendered';rgb=rt/'dad-recovered-rgb';out.mkdir();rgb.mkdir();pref='DAD-V2-1482-1961'
def H(p):
 h=hashlib.sha256()
 with p.open('rb') as t:
  while b:=t.read(2*1024*1024):h.update(b)
 return h.hexdigest()
class Redirect(ur.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,headers,newurl):
  t=super().redirect_request(req,fp,code,msg,headers,newurl)
  if t:
   assert up.urlparse(newurl).scheme=='https'
   if up.urlparse(newurl).hostname!='api.github.com':t.remove_header('Authorization');t.remove_header('X-GitHub-Api-Version')
  return t
openr=ur.build_opener(Redirect);api='https://api.github.com/repos/'+repo
def get(s):
 return openr.open(ur.Request(api+s,headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'User-Agent':'verify-own-native-renders','Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28'}),timeout=180)
ID=int(os.environ['GITHUB_RUN_ID']);bo=[(1482,1601),(1602,1721),(1722,1841),(1842,1961)]; names={f'dad-S06-native-part-{a}' for a,z in bo}
for attempt in range(8):
 with get('/actions/runs/'+str(ID)+'/artifacts?per_page=100') as r:assets={t['name']:t for t in json.load(r)['artifacts'] if t['name'] in names}
 if set(assets)==names:break
 time.sleep(4)
assert set(assets)==names
combined=[];mdall=[];lines=[];ms=[];F=['ffmpeg','-v','error','-nostdin','-y']
for a,z in bo:
 item=assets[f'dad-S06-native-part-{a}'];f=item['workflow_run'];assert (f['id'],f['head_branch'],f['head_sha'],item['expired'])==(ID,branch,os.environ['GITHUB_SHA'],False);sub=W/str(a);sub.mkdir();pr=f'DAD-V2-{a}-{z}';ref={pr+s for s in ['.mp4','-lineage.txt','-frames.jsonl','-sha256.txt','-rgb.mkv','-ffv1-rgb-framemd5.txt']};q=sub/'zip.tmp'
 with get('/actions/artifacts/'+str(item['id'])+'/zip') as r,q.open('wb') as g:shutil.copyfileobj(r,g,2*1024*1024)
 assert 'sha256:'+H(q)==item['digest']
 with zipfile.ZipFile(q) as zz:
  assert len(zz.infolist())==len(ref) and {Path(n.filename).name for n in zz.infolist()}==ref
  for t in zz.infolist():
   with zz.open(t) as r,(sub/Path(t.filename).name).open('wb') as g:shutil.copyfileobj(r,g,2*1024*1024)
 q.unlink();assert H(sub/(pr+'.mp4'))==(sub/(pr+'-sha256.txt')).read_text().strip()
 rr=[json.loads(l) for l in (sub/(pr+'-frames.jsonl')).read_text().splitlines()];assert [x['ordinal'] for x in rr]==list(range(a,z+1)) and all(x['samples']==4 and x['render_size']==[1080,1920] for x in rr);combined+=rr
 md=(sub/(pr+'-ffv1-rgb-framemd5.txt')).read_text().splitlines();mm=[l.rsplit(',',1)[-1].strip() for l in md if l and not l.startswith('#')];assert len(mm)==120 and all(re.fullmatch('[a-f0-9]{32}',x) for x in mm);mdall+=mm
 L={};lin=(sub/(pr+'-lineage.txt')).read_text().strip().splitlines()
 for l in lin:
  g,h,k=l.split();L[(int(g),k)]=h
 assert set(L)=={(a,'internal'),(z,'internal'),(a-1,'adjacent'),(z+1,'adjacent')}
 lines.append(L);ms.append(sub/(pr+'-rgb.mkv'))
for j in range(1,4):
 cut=bo[j][0];assert lines[j-1][(cut,'adjacent')]==lines[j][(cut,'internal')] and lines[j-1][(cut-1,'internal')]==lines[j][(cut-1,'adjacent')],('cross-runner RGB mismatch',cut)
order=W/'ffconcat';order.write_text(''.join("file '"+str(f)+"'\n" for f in ms));roll=rgb/(pref+'-rgb.mkv');sp.run(F+['-f','concat','-safe','0','-i',str(order),'-map','0:v','-c:v','copy','-an',str(roll)],check=True)
sums=rgb/(pref+'-ffv1-rgb-framemd5.txt');sp.run(F+['-threads','2','-i',str(roll),'-pix_fmt','rgb24','-f','framemd5',str(sums)],check=True)
assert [t.rsplit(',',1)[-1].strip() for t in sums.read_text().splitlines() if t and not t.startswith('#')]==mdall
p=out/(pref+'.mp4');sp.run(F+['-threads','2','-i',str(roll),'-map','0:v','-c:v','libx264','-preset','fast','-threads','3','-crf','15','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-r','60','-an','-movflags','+faststart',str(p)],check=True)
probe=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=width,height,codec_name,nb_frames,r_frame_rate','-of','json',str(p)]));v=probe['streams'][0];assert len(probe['streams'])==1 and (v['width'],v['height'],v['codec_name'],v['nb_frames'],v['r_frame_rate'])==(1080,1920,'h264','480','60/1')
(out/(pref+'-sha256.txt')).write_text(H(p)+'\n');(out/(pref+'-frames.jsonl')).write_text(''.join(json.dumps(dict(x,original_codec_source=native,recovery_run_id=ID))+'\n' for x in combined))
ext=[(1482,'internal',0),(1961,'internal',3),(1481,'adjacent',0),(1962,'adjacent',3)];(out/(pref+'-lineage.txt')).write_text(''.join(f'{g} {lines[j][(g,k)]} {k}\n' for g,k,j in ext));print('Only absent base-V2 S06: all480 original-native RGB hashes and 6 cross-shard witnesses verified',H(p),flush=True)
