"""Independent true stock cast-only native for same-runtime official identity proof.
No episode native loaded, no episode choreography played, no render, no target
digest used to generate any declaration. The same exact canonical rehydrators
are used; only approved numeric output may be published.
"""
import argparse,json,subprocess,sys,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import prepare_parking as locked
HERE=Path(__file__).resolve().parent
NEUTRAL_POINT='# Vehicle paths use stage width and independently measured contact/clearance anchors.'
NEUTRAL_ONLY="""
# This neutral sample is made from independently rehydrated approved inputs,
# before any actor/vehicle pose or timeline/camera work. Never read production scene.
roles=[red,dad,baby,karen]
for name in ('BabySister Left Arm','BabySister Right Arm'):
 b.data.objects[name].rotation_mode='QUATERNION'
keep={o for r in roles for o in [r,*r.children_recursive]}
for r in roles:r.parent=None
for o in tuple(S.objects):
 if o not in keep:b.data.objects.remove(o,do_unlink=True)
for i,r in enumerate(roles):
 r.location=((i-1.5)*6.0,0,3*r.scale.z if r.type=='EMPTY' else r.location.z)
 r.rotation_euler=(0,0,0)
d0=b.data.cameras.new('DONOR neutral collection camera')
camera=b.data.objects.new('DONOR neutral collection camera',d0);ROOT.objects.link(camera);camera.location=(0,-35,8)
camera.rotation_euler=(V((0,0,3))-camera.location).to_track_quat('-Z','Y').to_euler()
S.camera=camera;S['semantic_anchors_json']='{}';S.frame_set(1);b.context.view_layer.update()
OUT.parent.mkdir(parents=True,exist_ok=True)
private=OUT.parent/'packed-locked-inputs';private.mkdir(exist_ok=True,mode=0o700)
for im in tuple(b.data.images):
 if im.source!='FILE' or not im.packed_file:continue
 data=bytes(im.packed_file.data)
 ext=Path(im.filepath).suffix or '.png'
 if len(ext)>8:ext='.png'
 q=private/(hashlib.sha256(data).hexdigest()+ext.lower())
 if not q.exists():q.write_bytes(data)
 im.unpack(method='REMOVE');im.filepath_raw=str(q);im.pack()
b.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True,relative_remap=True)
raise SystemExit(0)
"""
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('job',type=Path);p.add_argument('--common-cast',type=Path,required=True)
 p.add_argument('--blender',default='blender');p.add_argument('--threads',type=int,default=3)
 a=p.parse_args();root=a.job.resolve();root.mkdir(exist_ok=False,mode=0o700);up=root/'upstream'
 def row(x):
  dst=up/x['path'];dst.parent.mkdir(exist_ok=True,parents=True)
  data=locked.pull(x['url'],x['bytes'])
  assert len(data)==x['bytes'] and locked.digest(data,x['verified'])==x['verified']
  dst.write_bytes(data)
 with ThreadPoolExecutor(max_workers=8) as pool:list(pool.map(row,json.loads((HERE/'inputs.json').read_text())))
 common=root/'common';dad=root/'dad-approved';misc=common/'Misc'
 subprocess.run([sys.executable,str(a.common_cast.resolve()/'prepare_redhead.py'),str(common),'--blender',a.blender],check=True)
 subprocess.run([sys.executable,str(HERE/'prepare_dad_approved.py'),str(dad),str(misc),'--blender',a.blender],check=True)
 builder=HERE/'build_parking.py';source=builder.read_text()
 assert source.count(NEUTRAL_POINT)==1
 stage=root/'actual_neutral_builder.py';stage.write_text(source.split(NEUTRAL_POINT)[0]+NEUTRAL_ONLY+'\n')
 native=root/'Authorized_Cast_Only.blend'
 cmd=[a.blender,'-b','--disable-autoexec','-t',str(a.threads),'--python-exit-code','23','--python']
 subprocess.run(cmd+[str(stage),'--',str(up),str(common/'Redhead_JaxFamily_Donor.blend'),
   str(dad/'DadTank_JaxFamily_ApprovedSlipperE.blend'),str(misc),'v11',str(native)],check=True)
 invsrc=(HERE/'stage_inventory.py').read_text()
 key="movers={'car control':s.objects['Blue sedan'].name,'truck control':s.objects['Karen pickup'].name}"
 assert invsrc.count(key)==1
 inv=root/'cast_neutral_inventory.py';inv.write_text(invsrc.replace(key,'movers={}'))
 exe=[a.blender,'-b',str(native),'--disable-autoexec','-t',str(a.threads),'--python-exit-code','23','--python']
 subprocess.run(exe+[str(inv),'--',str(root)],check=True)
 subprocess.run(exe+[str(HERE/'locking_inputs.py'),'--',str(root),str(root/'locked-paths.json')],check=True)
 deps=list(json.loads((root/'locked-paths.json').read_text()))
 (root/'source-clock.json').write_bytes((HERE/'source-clock.json').read_bytes())
 spec={'schema':1,'workflow':'stylized_stages','stage':'V1.1','episode':'ep02-parking','scene':'donor-neutral',
 'attempt':'genuine-independent-approved-neutral','backend':'github-actions-ubuntu-24-cycles-cpu-blender-4.3.2',
 'source_clock':'source-clock.json','native_blend':native.name,'inventory':'inventory.json',
 'dependencies':['inventory.json',*deps], 'output_ordinals':[0,0],'blender_first_frame':1,'resolution':[1080,1920],'engine':'CYCLES'}
 (root/'spec.json').write_text(json.dumps(spec,indent=2)+'\n')
 print('Neutral cast prepped and clean-reopened; no episode pose or render.')
if __name__=='__main__':main()
