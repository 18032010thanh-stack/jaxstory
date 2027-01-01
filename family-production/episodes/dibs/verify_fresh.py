"""Reopen actual newly generated native, issue numeric testimony only; this cannot render or sign off."""
from pathlib import Path
import argparse,hashlib,json,subprocess as sp
P=Path(__file__).resolve().parent
def load(p):return json.loads(p.read_text())
def sha(v):return hashlib.sha256(v).hexdigest()
def canon(v):return sha(json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode())
def check(v,m):
 if not v:raise ValueError(m)
def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--stage',type=Path,required=True);a.add_argument('--blender',default='blender');x=a.parse_args();w=x.stage.resolve(strict=True);s=w/'scene';n=s/'native.blend';h=sha(n.read_bytes());snap=s/'native.json';b=s/'donor-native.json';snapshot=load(snap);check(snapshot['native_sha256']==h and snapshot['frame_range']==[0,113],'actual fresh native SHA/frame range invalid')
 for script,args in [('dibs_true_contact.py',[s/'fresh-true-contact.json']),('dibs_snapshot_audit.py',[snap,s/'fresh-snapshot-audit.json']),('check_composition.py',[]),('check_changed_fixtures.py',[]),('check_upper_window.py',[]),('full_aperture.py',[]),('typed_preflight.py',[]),('verify_visible_grip.py',[s/'actual-grip-span.json'])]:
  with (w/'logs'/(script+'.log')).open('wb') as log:r=sp.run([x.blender,'--disable-autoexec','-b',str(n),'-t','1','--python-exit-code','3','--python',str(P/'qa'/script),'--',*map(str,args)],stdout=log,stderr=sp.STDOUT)
  check(not r.returncode,'fresh geometry assessment failed')
 t=load(s/'fresh-true-contact.json');e=load(s/'fresh-snapshot-audit.json');check(t['native_sha']==h and len(t['rows'])==114 and e['actual_frames']==114,'fresh review did not cover actual native')
 check(all(z['head15'].get('Mom | Head',0)>=9 for z in t['rows'][78:]),'face occluded during reveal')
 check(all(all(g is not None and .001<g<.004 for g in z['lowest_sole_gap'].values()) for z in t['rows']),'support mismatch')
 check(all((z['grips']['Brother | Right Arm']['surface_overlap_pairs']>0)==(z['k']<88) and z['grips']['Redhead | Left Arm']['surface_overlap_pairs']>0 for z in t['rows']),'grip/release mismatch')
 groups=sorted([x['pair'],x['from_k'],x['to_k'],x['frame_count']]for x in e['intersection_groups'])
 # This immutable R16 is intentionally collected with the official stock collector first on GitHub.
 # Do not use an R02/R10 canonical diagnostic snapshot or authorize a new pair automatically.
 for aa in e['intersection_groups']:
  check(aa['frame_count']>0 and 0<=aa['from_k']<=aa['to_k']<114,'invalid actual canonical contact reporting')
 vis=load(s/'actual-grip-span.json');check(vis['native_sha256']==h and len(vis['rows'])==114,'endcap data not bound to actual native')
 for rx in vis['rows'][38:78]:
  check(rx['camera']=='C03_arguing_pair' and len(rx['first'])==81 and rx['continuous_through_center_ratio']>=.64,'remote has disconnected or buried middle in C03')
  c=rx['actual_contacts'];le=c['Redhead | Left Arm'];ri=c['Brother | Right Arm']
  check(le['polygon_overlaps']>0 and ri['polygon_overlaps']>0 and le['inside_receiver_long_axis'][0]>.75 and ri['inside_receiver_long_axis'][1]<.26 and max(le['max_palm_obb_depth'],ri['max_palm_obb_depth'])<.18,'true palm contacts not shallow and restricted to each correct end')
 measured=load(s/'composition-full-mesh.json');check(measured['native']==h,'mismatched source composition witness');f45=measured['measured']['45'];f95=measured['measured']['95'];v0,v1,w0,w1=f45['bounds']['remote']
 check(.19<v1-v0<.27 and .005<w1-w0<.028 and f45['bounds']['remote_axis_degrees']<3,'the contested remote needs a true thin horizontal silhouette')
 v0,v1,w0,w1=f95['bounds']['Mom'];check(0<=v0<.08 and .91<v1<=1 and .20<w0<.30 and .73<w1<.82,'full mother framing failed')
 sweep=load(s/'fresh-fixture-sweep.json');check(sweep['native']==h and sweep['native_poses']==114 and sweep['all_visible_pair_tests']>100000 and not sweep['residual_pairs'],'actor inside changed fixture')
 grid=load(s/'upper-grid-diagnostic.json');check(not any(n=='WORLD' for kk in grid.values()for row in kk.values()for n in row),'upper window escapes the authored exterior')
 ap=load(s/'full-aperture.json');check(ap['native']==h and len(ap['anchors'])==12 and sum(row['points']for row in ap['anchors'].values())==13284 and not any(row['misses']for row in ap['anchors'].values()),'source-fitted hall or outdoor aperture again opens to world')
 for part,hits in f95['rays'].items():check(hits.get(part,0)>=7 and not any(name.startswith(('Brother','Redhead','SharedRemote'))for name in hits),'mother authority reveal blocked')
 check( e['camera_near_geometry_frames']==e['camera_inside_solid_frames']==0,'collision/occlusion diagnostics changed')
 reference=load(P/'dibs/reference-state.json');actual=load(s/'typed-preflight.json');check(actual['native_sha256']==h and actual['frames']==114,'typed witness bound to wrong native')
 exp=reference['target']['fields'];current=actual['fields'];mism={'target_typed':sorted(k for k in exp.keys()|current.keys() if exp.get(k)!=current.get(k)),'baseline':['FIRST_OFFICIAL_CAPTURE_NEW_BASELINE'], 'target_stock':['FIRST_OFFICIAL_CAPTURE_NEW_TARGET']}
 check(sha((s/'native.blend').read_bytes())==snapshot['native_sha256'] and load(b)['frame_range']==[0,0],'actual official capture not bound')
 for name in ('Redhead','Mother','YoungerBrother'):
  previous=load(b)['actor_identities'][name];now=snapshot['actor_identities'][name]
  check(all(previous[k]==now[k]for k in ('rig','skin','hair','face')),'protected actor identity mismatch')
  check(all((previous[k]==now[k])==(name!='YoungerBrother')for k in ('wardrobe_design','wardrobe_appearance')),'protected costume mismatch')
 z=load(w/'preflight-numeric.json');z['fresh_independent_physics']={'source_sha':sha(snap.read_bytes()),'true_contact_sha':sha((s/'fresh-true-contact.json').read_bytes()),'snapshot_audit_sha':sha((s/'fresh-snapshot-audit.json').read_bytes()),'frames':114,'mom_reveal_frames':36,'young_first_released_ordinal':88,'classified_collision_pairs':sum('UNRESOLVED' not in v['classification']and 'CHECK_CLOCK' not in v['classification']for v in e['intersection_groups']),'canonical_reported_collision_pairs':len(groups),'unreviewed_new_official_pairs':len([v for v in e['intersection_groups'] if 'UNRESOLVED' in v['classification']or 'CHECK_CLOCK' in v['classification']]),'inside_near_frames':[0,0]};z['field_hash_disagreements']=mism;z['decision']='HOLD: root & QA must review this actual fresh state before any witness. No render performed.'
 (w/'preflight-numeric.json').write_text(json.dumps(z,indent=2,sort_keys=True)+'\n')
 print('Independent fresh tests complete. Differences:',json.dumps(mism,sort_keys=True),'; no release decision.')
if __name__=='__main__':main()
