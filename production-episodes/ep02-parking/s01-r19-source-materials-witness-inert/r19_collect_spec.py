"""Build truthful collect-only official job skeleton. Does not certify approval.
The same work dir is completed with real donor evidence and QA after collection."""
from pathlib import Path
from math import ceil
import argparse, json, hashlib, re
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text())
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('job',type=Path);ap.add_argument('--native',default='Parking_v11.blend')
 ap.add_argument('--part',type=int,default=0,help='0: all source; 1..8: narrative scene number')
 ap.add_argument('--candidate',action='store_true',required=True,help='Fresh actual 1080 stock source-style four witness preflight only')
 ns=ap.parse_args();p=ns.job.resolve();m=p/ns.native
 src=load(p/'source-clock.json');rep=load(m.with_suffix('.native.json'))
 if src['source_sha256']!='4dfc9cb5da47a6c7f92a0f93cca27656bcc2e17a1633163c1e08c6e2124db555':raise ValueError('Wrong supplied source bytes')
 assert len(src['output_to_source_ordinal'])==rep['frames']==1386
 assert all(a==2*i for i,a in enumerate(src['output_to_source_ordinal']))
 cameras=rep['cameras'];sections=['01','02','03','04','05','06','07','08']
 assert ns.part in range(9)
 chosen=[r for r in cameras if ns.part==0 or r['id'].startswith(sections[ns.part-1])]
 a,z=chosen[0]['frames'][0]-1,chosen[-1]['frames'][1]-1
 scene=f's{ns.part:02}' if ns.part else 'full'
 ref=lambda n:{'path':n,'sha256':sha(p/n)}
 asset_ref=ref('ASSET_PROVENANCE.md')
 assets={
 'original-plaza':{'category':'architecture','method':'self_build','provenance':'Original authored geometry; no ready set or T1','fit_note':'Coherent stalls, storefront sightlines, true slope/support and adjacent camera space.'},
 'story-props':{'category':'other','method':'self_build','provenance':'Individual authored clock, signs and physical license card','fit_note':'Stable unchanged prop anchors; text printed on geometry.'},
 'toy-car':{'category':'specialized_small','method':'self_build','provenance':'Original nonbranded hand-authored real bubble-car mesh','fit_note':'Holds tiny native baby, open ivory roof, properly grounded wheels and red actual horn button.',
    'search_attempts':[{'query':'downloadable free CC0 or CC BY toddler cozy coupe pink wraparound ivory roof model','outcome':'Sketchfab exact candidate has no verified free download; 3D swing car rights clear but not roof or shape.'},{'query':'site:mint.gg pink toy convertible collectible 3D CC0','outcome':'Real full-size convertible lacks toddler canopy/face; no matching design/size.'}],
    'fallback_reason':'No appropriately free specialty open cabin license+fit asset found; accurate independent shape required.'},
 'pickup':{'category':'specialized_small','method':'free_licensed','provenance':'Carve Arcade Garage & More pickup base, verified GLB content','fit_note':'Original mesh resized to truck scale; authored open roof and lift following actual role.',
    'source_url':'https://www.getcarve.app/assets/collections/arcade-garage-more','license':'CC0','license_evidence':asset_ref,
    'search_attempts':[{'query':'Carve free CC0 stylized pickup GLB with original wheel pivots','outcome':'Selected pinned official pickup source.'}]},
 'cart':{'category':'specialized_small','method':'free_licensed','provenance':'Carve Mini Market cart GLB; 200 actual object instances','fit_note':'Original standard pocket cart shape, nested mechanical arrangement, launch and bed stack.',
    'source_url':'https://www.getcarve.app/assets/collections/mini-market','license':'CC0','license_evidence':asset_ref,
    'search_attempts':[{'query':'Carve Mini Market shopping-cart CC0 GLB high clarity wheels','outcome':'Selected pinned official cart source.'}]},
 'source-licensed-sedan':{'category':'other','method':'free_licensed','provenance':'Kenney Car Kit base, exact hashed pinned public-domain mirror transport','fit_note':'Real source geometry, paint variation and distinct actual blue vacating car.',
    'source_url':'https://www.kenney.nl/assets/car-kit','license':'CC0','license_evidence':asset_ref}}
 (p/'assets.json').write_text(json.dumps({'schema':1,'assets':assets},indent=2)+'\n')
 numeric_name=m.with_suffix('.native.json').name
 stale=load(p/'locked-paths.json')
 subjects=sorted(set(stale))
 deps=['inventory.json','native.json','donor.json','donor-provenance.json','contract.json','story.json','assets.json','physical.json','cinematic.json',
   'build_parking.py','collector-runtime.json','parking.vi.srt','language-policy-approval.json','role-source-evidence.json','canonical-donor-evidence.json',
   'canonical-outfit-evidence.json','ASSET_PROVENANCE.md','camera-source-intents.json',numeric_name,'locked-paths.json','s01-targeted-physical.json','s01-face-preflight.json','r14-occupancy-full-sweep.json',*subjects]
 assert ns.part==1 and [a,z]==[0,146] and m.name=='Parking_R19_Stock1080_Witness.blend'
 deps.extend(['r14-motion-basis.json','r15-authored-motion.json','r15-authoring-source-admission.json','r15-actual-world-ground.json','r15-actual-whole-optics.json','r15-actual-whole-props.json','r19-current-source-style-binding.json','r17-style-native-plan.json','r17_source_bright_cartoon_recipe.json','r19-actual-stock1080-opto-numerics.json','r18_E115_recipe.json','r18-targeted-driver-face-native.json','r19-full1080-native-basis.json','r19-full1080-current-front-face.json','r19-accepted-local-native-basis.json','r19_source_materials_recipe.json','r19-source-materials-native-proof.json','r19-current-material-world-probe.json'])
 deps=list(dict.fromkeys(deps))
 spec={'schema':1,'workflow':'stylized_stages','stage':'V1.1','episode':'ep02-parking','scene':scene,'attempt':'a2-r14-live-material-occupied-lot-face-fill',
   'backend':'github-actions-ubuntu-24-cycles-cpu-blender-4.3.2','source_clock':'source-clock.json','native_blend':m.name,
   'style_contract':'contract.json','inventory':'inventory.json','native_evidence':'native.json','donor_snapshot':'donor.json',
   'story_lock':'story.json','asset_ledger':'assets.json','physical_review':'physical.json','cinematic_plan':'cinematic.json',
   'dependencies':deps,'output_ordinals':[a,z],'blender_first_frame':a+1,'resolution':[1080,1920],'engine':'CYCLES','execution_policy':'github_actions_only'}
 spec.update(production_trial_kind='ep02_s01_r19_stock1080_source_style_4witness_only',attempt='a2-r19-stock1080-source-materials-sparse-witness',preview_only=False,style_witness_only=True,resolution=[1080,1920])
 (p/'spec.json').write_text(json.dumps(spec,indent=2)+'\n')
 print(json.dumps({'collect_only':True,'scene':scene,'ordinals':[a,z],'dependency_count':len(deps),'await_exact_review':True}))
if __name__=='__main__':main()
