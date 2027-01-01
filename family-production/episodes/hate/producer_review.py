"""Report actual fresh GH observations; never grant an automatic producer/QA/root pass. Every unclassified pair is an explicit hold."""
from pathlib import Path
import hashlib,argparse,json
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--job',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();r=a.job
 H=lambda n:hashlib.sha256((r/n).read_bytes()).hexdigest();J=lambda n:json.loads((r/n).read_bytes())
 s=J('native.json');d=J('donor.json');n=H('native.blend');h=H('native.json');phy=J('current-physics.json');opt=J('optical-measurements.json');ink=J('type-and-faces.json');ret=J('retinal-source-check.json');spec=J('spec.json');idx=spec['dependencies']
 assert n==s['native_sha256']==phy['native_sha256']==opt['native_sha256']==ink['native_sha256']==ret['sha']
 assert s['actor_identities']==d['actor_identities'] and len(s['frames'])==len(s['diagnostics'])==191 and s['frame_range']==[0,190] and s['inventory_sha256']==H('inventory.json') and spec['episode']=='DadGotHateComments'
 evidence=['current-physics.json','type-and-faces.json','optical-measurements.json','retinal-source-check.json','source-evidence-summary.json','source-camera-evidence.json','source-roles-evidence.json','vi-timebound-cue-map.json','canonical-donor-evidence.json'];assert all(nm in idx for nm in evidence)
 base=Path(__file__).resolve().parent;catalog=json.loads((base/'source-contact-dispositions.json').read_bytes());pairsbyname={tuple(sorted(c['pair'])):c for c in catalog['pairs']};blocks=[];ranges=[]
 if len(phy['rows'])!=191 or phy['actual_arms_to_desk_intersections'] or phy['thigh_chip'] or any(phy['torso_back']) or not phy['all_four_on_actual_floor']:blocks.append('Fresh foot/torso/hand true contact check failed')
 for v in ret['rows']:
  if v['geo'].startswith('Dad eye') and (v['visible_sample_count']<120 or set(v['hits'])!={'R6 | Head'}):blocks.append('Actual eye landmark obscured at '+str(v['k']))
 for v in ink['rows']:
  if (v['n'].startswith('Profile actual')or v['n']=='Real allegation words') and v['vis']!=v['total']:blocks.append('Diegetic plot word occluded at '+str(v['k'])+': '+v['n'])
 for low,hi,shot in [(0,54,'Older son at left/Dad targeted by hostile comments.'),(55,85,'Seated Dad points left-to-right at anonymous avatar; three profile rows must remain legible.'),(86,117,'Dad broadens arms across keyboard/wooden desktop; son and rust-draped garden window seen.'),(118,150,'PILLOWS accusation across chest under both visible eyes.'),(151,190,'Dad palpates opposite biceps. No older child visible in closing close-up.')]:
  pairs={}
  for k in range(low,hi+1):
   for an,art,count in s['diagnostics'][str(k)]['intersection_candidates']:
    if (an,art)not in pairs:pairs[an,art]=[k,k,count,count]
    row=pairs[an,art];row[1]=k;row[2]=min(row[2],count);row[3]=max(row[3],count)
  disp=[]
  for pair,obs in sorted(pairs.items()):
   known=pairsbyname.get(tuple(sorted(pair)));status=known['status']if known else'NEEDS_MANUAL_REVIEW';reason=known['basis']if known else'New remote pair absent from bounded private review, not accepted.';disp.append({'actor':pair[0],'art':pair[1],'status':status,'basis':reason,'observed_first_last_minmax':obs})
   if not known or status=='NEEDS_MANUAL_REVIEW':blocks.append('Review actual '+repr(pair)+' in '+str([low,hi]))
  why={'ground_support':'Both true Dad soles and both Redhead soles measured against physical oak on all 191 evaluated poses. Signed-off integer pose source pairing only, not an image.',
       'prop_contact_collision':'Actual arm/hand-to-keyboard, monitor, desktop and return tested across 191. True palm contacts opposite bicep progressively in close-up. No new positive pairs accepted automatically.',
       'environment_collision':'Native 3D room, real sofa joins, floor/desk/seat furniture and native view. New GH intersection candidates enumerated above; stock optical geometry also retained.',
       'frustum':'Five independent composition probes use exact same source-time targets; explicit intentional partial side heckles and closeups. Actual pixel gate pending.',
       'occlusion':'Actual cream/black face artwork and real ink sampled by true rays, plus avatar face/hand overlap and identifiable icon. No claim of final legibility without GH image.',
       'continuity':'191 consecutive local samples at original 30Hz pairing to every second input frame; 5 source-motivated camera views, no stage retime; adult/older-child identities persist.'}
  ranges.append({'range':[low,hi],'shot_semantics':shot,'checks':{k:{'status':'PRODUCER_MEASURED_PENDING_QA_ROOT','basis':v}for k,v in why.items()},'reviewed_intersections':disp})
 out={'status':'PROPOSAL_NOT_RENDER_AUTHORITY','method':'actual_loaded_native_review','stage':'V1.1','producer':'A2','unsigned_roles':['independent QA (A5)','Root'],'native_sha256':n,'snapshot_sha256':h,'ranges':ranges,'unresolved':sorted(set(blocks)),'evidence':[{'path':n,'sha256':H(n)}for n in evidence],'note':'Do not initialize/render on the basis of this file. Treat any unresolved item as a hold and obtain fresh three-role review of these exact bytes.'}
 a.out.write_text(json.dumps(out,indent=2,sort_keys=True,ensure_ascii=False)+'\n')
if __name__=='__main__':main()
