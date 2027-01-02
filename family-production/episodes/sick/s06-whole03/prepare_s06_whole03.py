"""Apply SICK S06 fixes to the exact previously authenticated native on a temporary GitHub runner, reusing only its scene/ten-role bank. No historical approvals carried. Run one official full stock collector only on GitHub. Pure geometry data rehearsal available without producing pictures."""
from pathlib import Path
import argparse,sys,shutil,os,subprocess,hashlib,json
q=argparse.ArgumentParser()
for i in ('prior','source06','tools','stage'):q.add_argument('--'+i,type=Path,required=True)
q.add_argument('--structural-only',action='store_true');q.add_argument('--blender',default='blender');a=q.parse_args();P,H,T,W=[p.resolve()for p in (a.prior,a.source06,a.tools,a.stage)];B=Path(__file__).resolve().parent;h=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();rd=lambda f:json.loads(f.read_text());wr=lambda f,x:f.write_text(json.dumps(x,sort_keys=True,indent=1,ensure_ascii=False)+'\n')
assert h(P/'scene/native.blend')=='85bf153b73d9d1d884259429c552dcc559eddeef10b60c71b001f3b601d16435'and h(P/'scene/native.json')=='d57c11a62a974d7ae3f8fe61b3c92874ad2f571ce738e33ea597aa3bf58b9426'and h(P/'scene/contract.json')==h(P/'episode-global-lock/contract.json')=='b2c2bcb75cc4c92b7b750b3bb1b95ac4a74752e1d0670b655ba0a9c5c6064511'and h(P/'scene/cinematic.json')=='37c5fa7bcc874b4cefbe7adf272d5bf85080b2cca2488dd0824d98db858e14fe'and h(T/'v1.py')=='ae05a347258de55684742e950a62dec594409f8aa6d64f6ccffe1e962d0ea077'
if not a.structural_only:assert os.environ.get('GITHUB_ACTIONS')=='true'and os.environ['GITHUB_REPOSITORY']=='18032010thanh-stack/jaxstory'and P.is_relative_to(Path(os.environ['RUNNER_TEMP']).resolve())and W.is_relative_to(Path(os.environ['RUNNER_TEMP']).resolve())
os.umask(0o077);W.mkdir(exist_ok=False,parents=True);J=W/'scene';G=J/'episode_global';logs=W/'private-native-logs';logs.mkdir();shutil.copytree(P/'scene',J);shutil.copytree(P/'episode-global-lock',W/'episode-global-lock')
for f in ('native.json','physical.json','root-native-proof.json','qa-native-proof.json','source-pose-ranges.json','actual-cross-actors.json','actual-sign-window.json','source-face-cues.json','whole-166-physical.json'):
 (J/f).unlink(missing_ok=True)
def run(n,cmd):
 with (logs/(n+'.log')).open('wb')as f:z=subprocess.run(list(map(str,cmd)),stdout=f,stderr=subprocess.STDOUT).returncode
 if z:raise ValueError('S06 whole source native failure: '+n)
def step(n,native,p,*xs):run(n,[a.blender,'-b',native,'--disable-autoexec','-t','2','--python-exit-code','7','-P',p,'--',*xs])
last=J/'native.blend'
for i,n in enumerate(['correct_s06_whole.py','source_chin_reaction.py','opening_window11.py','source_quilt12.py','right_bell13.py','top_fold_solver14.py','porch_clearance15.py','midfold_clearance16.py']):
 dest=W/('source-step-'+str(i+1));step(n,last,B/n,dest);last=dest/'native.blend'
step('return-bound-to-current-scene',last,B/'return_to_author_job.py',J)
step('ten-role-inventory-current',J/'native.blend',H/'global/native_inventory.py',G,J,'S06')
# Explicit correct categorization of newly visible pre-existing authored props, not just shelf geometry.
iv=rd(J/'inventory.json');assets=rd(J/'assets.json');art=iv['art'];assert 'Front portrait source softbox'in art and all('stack stitched stripe'not in n for n in art)
for n,r in art.items():
 if n.startswith('Dad couch stack folded'):r.update(category='prop',asset_id='blankets')
 if n in ('pink felt upper','cream felt sole','Mom holds familiar slipper'):r.update(category='prop',asset_id='slipper')
 if n in ('soft ice bottle on Dad','ice bottle cork','Dad ice relief band'):r.update(category='prop',asset_id='cold')
assets['assets']['slipper']={'category':'other','method':'self_build','provenance':'Existing episode S06 native closed front felt slipper with separate pink rounded upper and cream base; present on the same original mother through the source reaction, not a stock animation.','fit_note':'Reoriented in her original native hand to show pink upper, not the near-beige sole alone. Real contact verified on every 54 foreground poses.'}
assets['assets']['blankets']['fit_note']='Nine separately modeled colored folds supported on the stack, upper roll about .75 of source picture width; woven bright cyan/yellow/orange/red/green/pink/blue fabric and two pale bands across the rounded front, no foreground boot protrusions.';wr(J/'inventory.json',iv);wr(J/'assets.json',assets)
sp=rd(J/'spec.json');sp['attempt']='whole-03';newnames={'source-optical-and-custody.json','all-160-quilt-neighbor-clearance.json','dependency-source-audit.json','actual-floor-and-walls.json'};sp['dependencies']=sorted(set(sp['dependencies'])|newnames);wr(J/'spec.json',sp)
step('freeze-inputs-and-pack-art',J/'native.blend',H/'global/pack_temp.py');step('closure',J/'native.blend',B/'source_dependency_audit.py',J)
for n,src,xs in [('range','s06_true_bell_neighbors.py',[J/'source-pose-ranges.json']),('actual_source_physical','source_physics.py',[J/'whole-166-physical.json']),('actual_sign_and_window','true_active_sign.py',[J/'actual-sign-window.json']),('all_active_body_pairs','cross_actors.py',[J/'members.json',J/'actual-cross-actors.json']),('actual_source_faces','verify_source_faces.py',[J/'source-face-cues.json'])]:step(n,J/'native.blend',H/'s06'/src,*xs)
step('whole_geometry_visibility_and_grip',J/'native.blend',B/'probe.py',J/'source-optical-and-custody.json');step('all_160_actors_props_quilt_and_window',J/'native.blend',B/'blanket_contact.py',J/'all-160-quilt-neighbor-clearance.json')
step('actual_complete_floor_and_walls',J/'native.blend',B/'actual_floor_and_walls.py',J/'actual-floor-and-walls.json')
nat=h(J/'native.blend');r=rd(J/'source-optical-and-custody.json');assert r['native']==nat;rows=r['rows'];assert len(rows)==166 and all(x['bell']>0 and x['bell_brass']==0 for x in rows[:160])and all(x['sign']>0 and x['sign_hair']==0 for x in rows[76:160]);assert all(x['slipper_grip']>0 and not x['slipper_torso']and not x['shoe_inside_head']for x in rows[106:160]);assert rd(J/'actual-cross-actors.json')['between_actors']=={}
q=rd(J/'all-160-quilt-neighbor-clearance.json');assert q['native']==nat and len(q['rows'])==160 and all(not z['quilt']and not z['observers']for z in q['rows']),'true whole actor/prop penetration'
source_bg=rows[45]['camera'];rx=rows[143]['camera'];assert source_bg['old-boot-sites']==['quilt','quilt'] and all(source_bg.get(w,[0])[0]>=12 for w in ['OldStarNeighbor:face','StripeNeighborKid:face','PolkaNeighbor:face','NightStripeFather:face']) and source_bg['soft ice bottle on Dad'][0]>=100 and source_bg['Left Hand | sculpt'][0]>=14 and 'Left Leg | sculpt'not in source_bg and 'Right Leg | sculpt'not in source_bg and rx['pink felt upper'][0]>=100 and rx['Mom:face'][0]>=125,'reference matching not yet met'
signrows=rd(J/'actual-sign-window.json')['rows'];assert len(signrows)==166 and all(y['bell']>0 and not y['brass']for y in signrows[:160])and all(y['sign']>0 and not y['wrong']for y in signrows[76:160])and all(not y['left_arm_window']for y in signrows[34:160])
sys.path.insert(0,str(B));from check_current import check;check(J)
sys.path.insert(0,str(T));import style_guard;style_guard.asset_checks(J,iv,assets)
if not a.structural_only:
 run('official_full_current_source_collector',[sys.executable,T/'v1.py','style-collect',J,J/'native.json','--threads','4']);sn=rd(J/'native.json');assert sn['native_sha256']==nat and sn['frame_range']==[1041,1206]and sn['resolution']==[720,1280]and len(sn['frames'])==166
 for w,vals in sn['actor_identities'].items():
  old=rd(J/'donor.json')['actor_identities'][w];assert {k for k,x in vals.items()if old[k]!=x}==({'wardrobe_appearance','wardrobe_design'}if w=='Mom'else set())
wr(W/'producer-scoped-source-receipt.json',{'scene':'S06','attempt':'whole-03','native':nat,'contract_sha256':h(J/'contract.json'),'true_source_custody_sha256':h(J/'source-optical-and-custody.json'),'real_blanket_window_clearance_sha256':h(J/'all-160-quilt-neighbor-clearance.json'),'native_control_sha256':h(J/'whole-166-physical.json'),'frames':166,'output_ordinals':[1041,1206],'truly_official_current_collector':not a.structural_only,'approval':'none from this program: fresh provider reviews and stock locks required'})
