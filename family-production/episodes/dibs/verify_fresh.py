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
 for script,args in [('dibs_true_contact.py',[s/'fresh-true-contact.json']),('dibs_snapshot_audit.py',[snap,s/'fresh-snapshot-audit.json'])]:
  with (w/'logs'/(script+'.log')).open('wb') as log:r=sp.run([x.blender,'--disable-autoexec','-b',str(n),'-t','1','--python-exit-code','3','--python',str(P/'qa'/script),'--',*map(str,args)],stdout=log,stderr=sp.STDOUT)
  check(not r.returncode,'fresh geometry assessment failed')
 t=load(s/'fresh-true-contact.json');e=load(s/'fresh-snapshot-audit.json');check(t['native_sha']==h and len(t['rows'])==114 and e['actual_frames']==114,'fresh review did not cover actual native')
 check(all(z['head15'].get('Mom | Head',0)>=9 for z in t['rows'][78:]),'face occluded during reveal')
 check(all(all(g is not None and .001<g<.004 for g in z['lowest_sole_gap'].values()) for z in t['rows']),'support mismatch')
 check(all((z['grips']['Brother | Right Arm']['surface_overlap_pairs']>0)==(z['k']<88) and z['grips']['Redhead | Left Arm']['surface_overlap_pairs']>0 for z in t['rows']),'grip/release mismatch')
 check(len(e['intersection_groups'])==17 and e['camera_near_geometry_frames']==e['camera_inside_solid_frames']==0,'collision/occlusion diagnostics changed')
 expected=load(P/'dibs/reference-state.json');mism={}
 for which,q in [('target',snapshot),('baseline',load(b))]:
  exp=expected[which];actual={k:canon(v) for k,v in q.items() if k!='native_sha256'};mism[which]=sorted(k for k in exp.keys()|actual.keys() if exp.get(k)!=actual.get(k))
 z=load(w/'preflight-numeric.json');z['fresh_independent_physics']={'source_sha':sha(snap.read_bytes()),'true_contact_sha':sha((s/'fresh-true-contact.json').read_bytes()),'snapshot_audit_sha':sha((s/'fresh-snapshot-audit.json').read_bytes()),'frames':114,'mom_reveal_frames':36,'young_first_released_ordinal':88,'classified_collision_pairs':17,'inside_near_frames':[0,0]};z['field_hash_disagreements']=mism;z['decision']='HOLD: root & QA must review this actual fresh state before any witness. No render performed.'
 (w/'preflight-numeric.json').write_text(json.dumps(z,indent=2,sort_keys=True)+'\n')
 print('Independent fresh tests complete. Differences:',json.dumps(mism,sort_keys=True),'; no release decision.')
if __name__=='__main__':main()
