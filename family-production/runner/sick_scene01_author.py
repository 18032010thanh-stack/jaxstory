"""Exact native source-adapter for WHOLE SICK production scenes 01–05. A caller with a scoped, verified temporary episode bank invokes prepare only on GitHub; prepare does not grant approval or dispatch by itself. It emits fully authored/native-collected scene and no pictures. V12 recheck is only called after the real complete V11 lock was validated and art finish applied."""
from pathlib import Path
import sys,os,subprocess,json,hashlib,shutil,argparse
S={'S01':(0,183,46,120),'S02':(184,408,266,380),'S03':(409,663,460,548),'S04':(664,906,673,872),'S05':(907,1040,930,984)}
BANK='e7972ef188ee7c35f41a95a87319b5f17c435f1f39e2d9babe1b50f11409f6c3';CON='b2c2bcb75cc4c92b7b750b3bb1b95ac4a74752e1d0670b655ba0a9c5c6064511';DON='ef70ea9fe0fc31d9f1b8cb8ede20726cf78caeb9c839e428f8ed636ad2bfcc3f';CLOCK='040e2721bb072458349a5e70c247be45fff8136ff1517daeadccc2ee4ff583f5';SRC='83d3294c50055bc69b656470f3f189dd805376127e070464fdddad441f42b17e';PREP='85bf153b73d9d1d884259429c552dcc559eddeef10b60c71b001f3b601d16435'
rd=lambda f:json.loads(f.read_text());h=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def need(v,s):
 if not v:raise ValueError(s)
def identity(J,scene):
 lo,hi,a,b=S[scene];sp=rd(J/'spec.json');need(sp['scene']==scene and sp['episode']=='SICK'and sp['stage']in {'V1.1','V1.2'} and sp['output_ordinals']==[lo,hi]and sp['resolution']==[720,1280]and sp['resolution_policy']=='family_four_owner_720_20270101','wrong source range or native policy')
 need(h(J/'contract.json')==CON and h(J/'source-clock.json')==CLOCK and h(J/'donor.json')==DON and rd(J/'contract.json')['source_sha256']==rd(J/'cinematic.json')['source_sha256']==SRC and set(rd(J/'inventory.json')['actors'])==set(rd(J/'contract.json')['targets']) and len(rd(J/'contract.json')['targets'])==10,'wrong clock, source roles or global contract')
 fixed=[sp['native_blend'],'spec.json',sp['source_clock'],*sp['dependencies']];need(len(fixed)==len(set(fixed)),'repeated immutable input name')
 for f in fixed:
  need(not Path(f).is_absolute()and not '..'in Path(f).parts and (J/f).resolve().is_relative_to(J.resolve()),'unsafe member')
 return sp
def actual_proof(J,scene,official=True):
 sp=identity(J,scene);n=h(J/'native.blend');lo,hi,a,b=S[scene];N=hi-lo+1;files=[]
 def doc(f,k=None):
  files.append(f);d=rd(J/f)
  if k:need(d[k]==n,'stale real geometry '+f)
  return d
 if scene=='S01':
  d=doc('source-184.json','native_sha256');y=doc('all184-actor-fixture.json','native');need(len(d['frames'])==len(y['rows'])==N and all(not v['between_actors']for v in y['rows']) and all(min(v['palms'])>0 and not v['pillow_torso']for v in d['frames']if 103<=v['k']<=140),'pillow/actor actual surface')
  lap=doc('sickbed-152.json','native');v=doc('source-surface-two.json','native_sha256');need([z['ordinal']for z in lap['rows']]==list(range(32,184))and sum(z['total_leg_samples']for z in lap['rows'])>15000 and all(not any(z['leg_visual_samples_without_bedding_cover'].values())and not any(z['arm_quilt'])and not any(z['actual_legs_touching_top'])and not any(q for k,q in z['arm_body_joins_or_wrong'].items()if 'Torso' not in k)for z in lap['rows']),'source lap and wrist contact')
  need(set(v['staged_frames'])=={'46','120'}and all('Mom | Left Leg' not in t and 'Mom | Right Leg' not in t and t['SICK real fabric ice bag'][0]>0 and t['Mom | Head'][0]>0 for t in v['staged_frames'].values())and v['staged_frames']['120']['Dad ivory duvet pillow'][0]>300,'source visible objects')
  room=doc('source-room-full-152.json','native');wall=doc('source-wall-thermo.json','native');need([v['k']for v in room['rows']]==list(range(32,184)) and room['room_rays_per_frame']==299 and not any(v['uncovered_camera_rays']for v in room['rows']) and all(v['gaps'] and .003<v['gaps'][0]<.015 and v['gaps'][1]<.035 and not v['uncovered_sole_samples'] for t in room['rows']for v in t['physical_sole'].values()),'actual source floor and enclosure')
  need(len(wall['rows'])==123 and not any('wall' in n or 'thermometer' in n for t in wall['rows'] for n in t['contacts']) and len(wall['source_thermometer_visible'])==184 and all(len(v)==(7 if 32<=int(k)<103 else 0)for k,v in wall['source_thermometer_visible'].items()),'actual hard wall clearance and source thermometer cut')
 else:
  body=doc('actual-scene-actor-pairs.json','native');need(body['poses']==N and body['between']==[],'actor crossings')
  if scene=='S02':
   d=doc('staging-pile-money-contacts.json','native_sha256');need([r['n']for r in d['rows']]==list(range(lo,hi+1))and all(.003<r['baby_sole_gap']<.007 for r in d['rows']if r['n']<259),'blanket soles mismatch')
  elif scene=='S03':
   d=doc('source-contact-and-camera-review.json','native_hash');need([r['ordinal']for r in d['frames']]==list(range(lo,hi+1)),'source action range')
  elif scene=='S04':
   stand=doc('actual-all-role-room-ground.json','real_basis');fruit=doc('true-42-custody.json','native_sha');room=doc('interior-enclosure.json');need(len(stand['rows'])==243 and not any(r['fixtures']or r['cast_crossings']for r in stand['rows'])and len(fruit['observed'])==42 and not any(r['intrusions']for r in fruit['observed'])and room['all_casts']==72657 and not room['uncovered'],'source fruit custody, room or fixtures')
  else:
   motion=doc('current-46-rigid-stance.json','native');surf=doc('surface-contacts.json');hall=doc('physical-gallery-all-actors-verify.json','native_sha256');proj=doc('source-geometry-r13.json','native');need(len(motion['all46'])==46 and len(surf)==len(proj['rows'])==134 and len(hall['rows'])==32 and all(.00398<r['legs'][r['stance']]['gap']<.00402 for r in motion['all46']),'stair gait, surface, room')
 if official:
  snap=rd(J/'native.json');need(snap['frame_range']==[lo,hi]and len(snap['frames'])==N and snap['native_sha256']==n and set(snap['actor_identities'])==set(rd(J/'contract.json')['targets']) and snap['resolution']==[720,1280],'wrong whole provider native capture')
 return {'scene':scene,'stage':sp['stage'],'output_ordinals':[lo,hi],'frame_count':N,'resolution':[720,1280],'roles':10,'mandatory_v11_source_pairs':[[a,2*a],[b,2*b]],'native_sha256':n,'contract_sha256':CON,'source_clock_sha256':CLOCK,'global_donor_sha256':DON,'snapshot_sha256':h(J/'native.json')if official else None,'spec_sha256':h(J/'spec.json'),'current_proof_digests':[h(J/f)for f in files],'scope':'source-native evidence only; independent producer/QA/root, stock immutable restore, actual motion and visual decisions still required'}
def invoke(log,args):
 with log.open('ab') as z:rc=subprocess.run(list(map(str,args)),stdout=z,stderr=subprocess.STDOUT).returncode
 need(rc==0,'whole native source step failed: '+str(Path(args[1]).name))
def prep(sid,ep,one,nxt,shared,repo,tools,w):
 rt=Path(os.environ['RUNNER_TEMP']).resolve();need(os.environ.get('GITHUB_ACTIONS')=='true' and os.environ['GITHUB_REPOSITORY']=='18032010thanh-stack/jaxstory'and ep.resolve().is_relative_to(rt)and w.resolve().is_relative_to(rt),'authorized GitHub runner scope only');os.umask(0o077);need(sid in S and not w.exists()and h(ep/'scene/native.blend')==PREP and h(ep/'episode-global-lock/contract.json')==CON and h(ep/'scene/episode_global/acting-bank.blend')==BANK,'wrong current source bank')
 w.mkdir();a=w/'authored';z=w/'prepare.log';sc=sys.executable;F=ep/'episode-global-lock'
 if sid=='S01':invoke(z,[sc,one/'from_frozen_episode.py','--episode-prep',ep,'--shared-code',shared,'--stage',a,'--tools',tools]);j=a/'authored/raw'
 elif sid in {'S02','S03'}:
  invoke(z,[sc,nxt/'prepare_next_shared.py','--prep',ep,'--stage',a,'--scene-code',nxt/sid.lower(),'--source01',one,'--shared-code',shared,'--scene',sid]);invoke(z,[sc,nxt/'finalize_episode_scene.py','--work',a,'--final',a/'final','--frozen',F,'--shared-code',shared,'--tools',tools,'--scene',sid]);j=a/'raw'
 else:
  args=[sc,nxt/('prepare_'+sid.lower()+'_from_same_global.py'),'--prep',ep,'--stage',a,'--source01',one];invoke(z,args+(['--repo',repo]if sid=='S04'else []));invoke(z,[sc,nxt/'finalize_late.py','--work',a,'--frozen',F,'--shared-code',shared,'--tools',tools,'--scene',sid]);j=a/'author'/('base'if sid=='S04'else'job')
 out=w/'scene';j.rename(out);shutil.copytree(F,w/'episode-global-lock');proof=actual_proof(out,sid);(w/'source-prep-receipt.json').write_text(json.dumps(proof,sort_keys=True));return proof
def v12_recheck(J,sid,one,nxt,tools,log,blender='blender'):
 need(os.environ.get('GITHUB_ACTIONS')=='true'and rd(J/'spec.json')['stage']=='V1.2'and rd(J/'v11-lock.json')['status']=='LOCKED','need real stock staging lock');lo,hi,_,_=S[sid];tmp=Path(os.environ['RUNNER_TEMP']).resolve();need(J.resolve().is_relative_to(tmp),'ephemeral runner workspace only');n=lambda label,p,*v:invoke(log,[blender,'--disable-autoexec','-b',J/'native.blend','-t','4','--python-exit-code','7','-P',p,'--',*v]);n('art finish',one/'finish_scene_v12.py' if sid=='S01'else (nxt/'finish_scene_v12.py'if sid in {'S02','S03'}else nxt/'late/finish_scene_v12.py'))
 if sid=='S01':
  n('pillow surface',one/'s01/measure_held_scene.py',J/'source-184.json');n('exact props',one/'s01/s01_every_actor_prop.py',J/'members.json');n('actual cover',one/'s01/source_full_lap.py',J/'sickbed-152.json');n('actual camera',one/'s01/actual_s01_source_surface.py',J/'source-surface-two.json')
  n('actual whole source enclosure foot support',one/'s01/source_room_full_03.py',J/'source-room-full-152.json');n('actual hard contact chronology',one/'s01/source_wall_and_thermo_check.py',J/'source-wall-thermo.json')
 else:
  n('between roles',nxt/'s03/check_candidate_body_pairs.py',J/'members.json',lo,J/'actual-scene-actor-pairs.json');n('registered native',nxt/'source_dependency_audit.py',J)
  if sid in {'S02','S03'}:n('source staging',nxt/sid.lower()/'probe.py')
  elif sid=='S04':
   for f,v in [('s04_all_source_supports.py',[J/'members.json']),('s04_fast_custody.py',[]),('complete_room_grid.py',[])]:n('source props',nxt/'s04/s04'/f,*v)
  else:
   for f,v in [('full_s05_geom_r13.py',[J/'inventory.json',J/'source-geometry-r13.json']),('check_surface_contacts.py',[]),('verify_gallery_clearance.py',[])]:n('whole native',nxt/'s05/scene'/f,*v)
   n('actual gait',nxt/'late/read_gait.py')
  if sid in {'S04','S05'}:n('source optics',nxt/'optical_preflight.py',J,tools,J/'source-optical-data.json')
 return actual_proof(J,sid,official=False)
if __name__=='__main__':
 q=argparse.ArgumentParser();m=q.add_subparsers(dest='op',required=True);k=m.add_parser('prepare');k.add_argument('--scene',required=True,choices=list(S));p=m.add_parser('receipt');p.add_argument('--scene',required=True,choices=list(S));p.add_argument('--job',required=True,type=Path);p.add_argument('--pre-provider-data-only',action='store_true')
 for n in ('episode-prep','source01','next','source06','repo','tools','work'):k.add_argument('--'+n,type=Path,required=True)
 a=q.parse_args();d=prep(a.scene,a.episode_prep.resolve(),a.source01.resolve(),a.next.resolve(),a.source06.resolve(),a.repo.resolve(),a.tools.resolve(),a.work.resolve()) if a.op=='prepare'else actual_proof(a.job,a.scene,not a.pre_provider_data_only);print(json.dumps(d,sort_keys=True))
