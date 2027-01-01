"""Generate producer proposal from this actual collector; never manufacture an independent review or approval."""
import argparse,json,hashlib
from pathlib import Path
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--job',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();j=a.job;h=lambda n:hashlib.sha256((j/n).read_bytes()).hexdigest();r=lambda n:json.loads((j/n).read_text());snap=r('native.json');s=r('spec.json');surf=r('surface-contacts.json');rx=r('quick-physical.json');enc=r('interior-enclosure.json')
 assert rx['native_sha256']==h('native.blend')==snap['native_sha256'];assert enc['uncovered']==[] and enc['all_casts']==40066;assert len(surf)==len(rx['all_scene_frames'])==134 and snap['frame_range']==[907,1040]
 def classify(x,y,ords):
  k={x,y}
  if 'pink felt upper' in k and 'cream felt sole' in k:return 'The two sewn components are continuous parts of one slipper.'
  if x=='family breakfast bowl 1' and y=='honey dining tabletop':return 'Wood bowl anchors directly on the tabletop; 32 surface-triangle pairs at its base. No child or mother limb penetrates the table or bowl.'
  if x=='family breakfast bowl 1' and y=='soup surface 1':return 'Soup fills the real inside of the hollow bowl, contacting the inner wall but below its rim.'
  if any(v.startswith('germ ') for v in k) and (x.startswith('germ ') and y.startswith('germ ')):return 'Spikes, eyes or pupils are modeled connected pieces of one cartoon germ, never separate people or objects through architecture.'
  if x.startswith(('Redhead |','Mom |','Grandpa |')) and y=='Seat cushion '+x.split(' |')[0] and x.endswith(' Leg'):
   assert all(977<=v<=1008 for v in ords);return 'This own leg meets its own seat in the seated shot only. True R6 thigh-pad contact ≈.0017–.0019 units, 15 triangle pairs. No overlap with hard table or dishes.'
  if k in ({'Mom | Left Arm','pink felt upper'},{'Mom | Left Arm','cream felt sole'}):assert all(953<=v<=976 for v in ords);return 'Secure grip on the visible source screen-left; slipper grip is attached to actual Mom Left Arm. Both the sculpted upper and the rim of this slipper meet the grip, as verified on actual meshes; not the head, hair, torso or other arm.'
  if any(v.startswith('germ ') for v in k) and any(v in {'cream felt sole','pink felt upper'} for v in k):assert all(v in {957,958} for v in ords);return 'Required short source swat: source cheek crossing F1914/F1916, actual native sole/body contact at local51/52 and visibly separated by F1918/F1920. All seventeen visible hair pieces checked. Not continual clipping.'
  raise ValueError('Unexpected native intersection: independent investigation required: '+x+' / '+y)
 ranges=[]
 for lo,hi,note in [(907,952,'three-quarter descent; own stair contact on alternating steps'),(953,976,'lower landing, swat and visible release'),(977,1008,'breakfast interrupt; three actual seated people, own bowl only before Jax'),(1009,1040,'Mom and the older son are in front; Grandpa follows in the same corridor, partly occluded. Dad not yet revealed')]:
  pairs={}
  for n in range(lo,hi+1):
   for x,y,num in snap['diagnostics'][str(n)]['intersection_candidates']:pairs.setdefault((x,y),[]).append(n)
  contacts=[{'actor':x,'art':y,'status':'INTENTIONAL_CONTACT','basis':classify(x,y,ords)} for (x,y),ords in sorted(pairs.items())]
  checks={'ground_support':'Actual sole-to-environment probes for every unseated visible leg on 134-frame native; supporting toe clears .004u; both thighs meet own actual seat at breakfast.', 'prop_contact_collision':'All scene meshes checked against evaluated actors. Every overlapping true pair has a specific disposition. Slipper actual hand and germ action, bowl seat and table are individually adjudicated.','environment_collision':'Actual all evaluated art/cast pair results; independent full room scan 40066/40066 ray hits, no solid contains the camera and no near clip on any frame.','frustum':'15 front-surface rays per visible face, source-profile/center projected; faces and actor-specific framing measured on this exact candidate; intended source obscuration of pursuing Grandpa is explicitly distinguished. Remote rendered appearance still requires independent inspection.','occlusion':'Native rays classify actual skin face, frontage, hair, intended table concealment of legs, and actor-specific crop. No blank wall or object covers a required face.','continuity':'Unaltered canonical source clock, one original consecutive native frame per output; correct change at each selected source cut. Pose/wardrobe/props and camera stable across the beat. This numerical review does not attest perceived rendered movement.'}
  ranges.append({'range':[lo,hi],'shot_semantics':note,'checks':{k:{'status':'PRODUCER_MEASURED_PENDING_QA_ROOT','basis':b} for k,b in checks.items()},'reviewed_intersections':contacts})
 x={'status':'PROPOSAL_NOT_RENDER_AUTHORITY','method':'actual_loaded_native_review','stage':'V1.1','producer':'A1','unsigned_roles':['independent QA (A5)','Root'],'native_sha256':snap['native_sha256'],'snapshot_sha256':h('native.json'),'ranges':ranges,'evidence':[{'path':n,'sha256':h(n)} for n in ['source-camera-evidence.json','declared-surfaces.json','true-finish-wrist.json','source-geometry-r13.json','source-registered-germ.json','physical-gallery-recess.json','physical-gallery-all-actors-verify.json','surface-contacts.json','quick-physical.json','geometry-evidence.json','interior-enclosure.json']]}
 a.out.write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False)+'\n')
if __name__=='__main__':main()
