"""Only already-rendered, hash-verified silent pictures; the user reference never enters CI."""
import os,json,subprocess as sp,hashlib
from pathlib import Path as P
cfg=json.loads(P('stitch-sources.json').read_text());v=int(os.environ['V']);repo=os.environ['GITHUB_REPOSITORY'];temp=P(os.environ['RUNNER_TEMP']);root=temp/'stage';root.mkdir(exist_ok=True);sources=cfg['sources'];receipt=[];ff=['ffconcat version 1.0'];counts=[96,65,79,74,52,198,55,112]
for n,s in enumerate('ABCDEFGH'):
 lane=sources[s];run=int(lane['run_id']);expected=lane['sha'];group=lane['artifact'].format(v=v);directory=temp/('art-'+str(run)+'-'+group)
 if not directory.is_dir():
  runobj=json.loads(sp.check_output(['gh','api',f'repos/{repo}/actions/runs/{run}']));assert runobj['head_sha']==expected,(run,runobj['head_sha'],expected);directory.mkdir();sp.run(['gh','run','download',str(run),'-R',repo,'--name',group,'--dir',str(directory)],check=True)
 f=directory/f'TALL_{s}_V{v}_15fps.mp4';checks={line.split()[1].lstrip('*'):line.split()[0] for line in (directory/'pictures.sha256').read_text().splitlines() if line.strip()};h=hashlib.sha256(f.read_bytes()).hexdigest();assert checks[f.name]==h
 probe=json.loads((directory/f'{s}-clock.json').read_text())['streams'][0];assert (probe['width'],probe['height'],probe['avg_frame_rate'],int(probe['nb_read_frames']))==(270,480,'15/1',counts[n]),(s,probe)
 ff.append("file '"+str(f)+"'");ff.append('duration %.9f'%(counts[n]/15))
 receipt.append(dict(scene=s,run=run,source_commit=expected,artifact=group,sha256=h,decoded_frames=counts[n]))
(root/'edit.ffconcat').write_text('\n'.join(ff)+'\n');(root/'assembly_receipt.json').write_text(json.dumps(receipt,indent=2))
