"""Exercise the exact official input validation in read-only mode; NEVER creates a production lock or fakes GitHub context."""
from pathlib import Path
import sys,json,hashlib,argparse,importlib.util
def sha(p):
 h=hashlib.sha256()
 with p.open('rb')as f:
  for t in iter(lambda:f.read(1024*1024),b''):h.update(t)
 return h.hexdigest()
def main():
 t=argparse.ArgumentParser();t.add_argument('--tools',required=True,type=Path,help='Complete pinned official tools directory with the episode-authorized VI policy');t.add_argument('--scene',required=True,type=Path);t.add_argument('--numeric-only',action='store_true');a=t.parse_args();r=a.scene.resolve(strict=True);x=a.tools.resolve(strict=True);sys.path.insert(0,str(x));import v1,style_guard,cinematic_guard,family_policy
 s=json.loads((r/'spec.json').read_bytes());cl=json.loads((r/s['source_clock']).read_bytes());assert s['episode']=='DadGotHateComments' and s['stage']=='V1.1' and s['output_ordinals']==[0,190]
 assert v1.profile(s,cl)==(0,190)
 all_names=['spec.json',s['source_clock'],s['native_blend'],*s['dependencies']];assert len(set(all_names))==len(all_names) and all(n not in {'job.json','.run.lock'} and not n.startswith(('chunks/','staging/','review/'))for n in all_names),'duplicate/reserved immutable name'
 for n in all_names:v1.safe(r,n).resolve(strict=True)
 for k in ('style_contract','inventory','native_evidence','donor_snapshot','story_lock','asset_ledger','cinematic_plan'):assert s[k]in s['dependencies'],(k,'unlocked')
 c=json.loads((r/s['style_contract']).read_bytes());n=json.loads((r/s['native_evidence']).read_bytes());d=json.loads((r/s['donor_snapshot']).read_bytes());inv=json.loads((r/s['inventory']).read_bytes());ex={str(f)for f in range(191)}
 assert n['native_sha256']==sha(r/s['native_blend']) and n['inventory_sha256']==sha(r/s['inventory']) and set(n['frames'])==set(n['diagnostics'])==set(n['cinematic'])==ex
 assert d['actor_identities']==n['actor_identities'] and c['donor_snapshot_sha256']==sha(r/s['donor_snapshot'])
 assert family_policy.language(r,c,s,set(s['dependencies']))['delivery_language']=='vi';family_policy.family_roles(r,c,s,set(s['dependencies']));style_guard.asset_checks(r,inv,json.loads((r/s['asset_ledger']).read_bytes()))
 camera=cinematic_guard.assess(r,s,cl,json.loads((r/s['cinematic_plan']).read_bytes()),n,set(s['dependencies']))
 report={'numeric_evidence':sha(r/s['native_evidence']),'native':sha(r/s['native_blend']),'frame_count':len(n['frames']),'authentic_visible_separate_wardrobe':d['actor_identities']['Redhead']['wardrobe_design'],'real_camera_segments':len(camera['segments']),'distinct_dependency_count':len(all_names),'scope':'numeric only; no actual GitHub input lock or render consent'}
 if not a.numeric_only:
  assert s['physical_review']in s['dependencies'] and (r/s['physical_review']).is_file()
  j=style_guard.validate(r,s,cl);report['full_pure_style_guard']=j['fixed_sha256'];report['scope']='Pure inputs & full official style guard only; actual production input lock still must be made on authorized GitHub runner'
 print(json.dumps(report,ensure_ascii=False,sort_keys=True))
if __name__=='__main__':main()
