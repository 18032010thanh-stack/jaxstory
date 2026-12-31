"""Only already-rendered, hash-verified silent pictures; the user reference never enters CI."""
import os,json,subprocess as sp,hashlib
from pathlib import Path as P
from curb_splice import splice
from range_splice import bounded
cfg=json.loads(P('stitch-sources.json').read_text());v=int(os.environ['V']);repo=os.environ['GITHUB_REPOSITORY'];temp=P(os.environ['RUNNER_TEMP']);root=temp/'stage';root.mkdir(exist_ok=True);sources=cfg['sources'];receipt=[];ff=['ffconcat version 1.0'];counts=[96,65,79,74,52,198,55,112]
for n,s in enumerate('ABCDEFGH'):
 lane=sources[s];run=int(lane['run_id']);expected=lane['sha'];group=lane['artifact'].format(v=v);directory=temp/('art-'+str(run)+'-'+group)
 if not directory.is_dir():
  runobj=json.loads(sp.check_output(['gh','api',f'repos/{repo}/actions/runs/{run}']));assert runobj['head_sha']==expected,(run,runobj['head_sha'],expected);directory.mkdir();sp.run(['gh','run','download',str(run),'-R',repo,'--name',group,'--dir',str(directory)],check=True)
 f=directory/f'TALL_{s}_V{v}_15fps.mp4';checks={line.split()[1].lstrip('*'):line.split()[0] for line in (directory/'pictures.sha256').read_text().splitlines() if line.strip()};h=hashlib.sha256(f.read_bytes()).hexdigest();assert checks[f.name]==h
 probe=json.loads((directory/f'{s}-clock.json').read_text())['streams'][0];assert (probe['width'],probe['height'],probe['avg_frame_rate'],int(probe['nb_read_frames']))==(270,480,'15/1',counts[n]),(s,probe)
 cum=None
 if s=='C' and cfg.get('c_tail'):
  add=cfg['c_tail'];arun=int(add['run_id']);aexpected=add['sha'];aname=add['artifact'].format(v=v);az=temp/('art-'+str(arun)+'-'+aname);az.mkdir(exist_ok=True)
  ao=json.loads(sp.check_output(['gh','api',f'repos/{repo}/actions/runs/{arun}']));assert ao['head_sha']==aexpected
  sp.run(['gh','run','download',str(arun),'-R',repo,'--name',aname,'--dir',str(az)],check=True);sp.run(['sha256sum','-c','pictures.sha256'],cwd=az,check=True)
  tail=az/f'TALL_C_CURB_V{v}_15fps.mp4';cf=root/f'TALL_C_V{v}_cut.mp4';cum=splice(f,tail,cf);cum.update(run_id=arun,head_sha=aexpected);f=cf
 for pb in cfg.get('bounded',{}).get(str(v),[]):
  if pb['scene']!=s:continue
  prun=int(pb['run_id']);psha=pb['sha'];pname=pb['artifact'].format(v=v)
  aa=json.loads(sp.check_output(['gh','api',f'repos/{repo}/actions/runs/{prun}']));assert aa['head_sha']==psha
  ad=temp/(f'bounded-{prun}-'+pname);ad.mkdir(exist_ok=True);sp.run(['gh','run','download',str(prun),'-R',repo,'--name',pname,'--dir',str(ad)],check=True);sp.run(['sha256sum','-c','pictures.sha256'],cwd=ad,check=True)
  artifact=ad/pb['filename'].format(v=v);repl=root/f'TALL_{s}_V{v}_bounded.mp4';cum=bounded(f,artifact,repl,pb['first_sample'],pb['samples'],counts[n]);cum.update(run_id=prun,head_sha=psha);f=repl;(root/'NORMALIZE').touch()
 ff.append("file '"+str(f)+"'");ff.append('duration %.9f'%(counts[n]/15))
 receipt.append(dict(scene=s,run=run,source_commit=expected,artifact=group,sha256=h,decoded_frames=counts[n],verified_curb_patch=cum))
(root/'edit.ffconcat').write_text('\n'.join(ff)+'\n');(root/'assembly_receipt.json').write_text(json.dumps(receipt,indent=2))
