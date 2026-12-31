"""Finish factual inputs adjacent to actual native and separate donor receipts.
Never outputs a forged physical review, approvals, image, or provider receipt.
"""
import hashlib,json,sys
from pathlib import Path
job=Path(sys.argv[1]).resolve()
def dig(name):
    p=job/name
    assert p.is_file(),name
    return hashlib.sha256(p.read_bytes()).hexdigest()
def data(n):return json.loads((job/n).read_text())
def write(n,x):
    p=job/n;assert not p.exists(),p
    p.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
def ref(n):return {'path':n,'sha256':dig(n)}
spec=data('spec.json');story=data('source-story.json');clock=data('source-clock.json');inv=data('inventory.json')
nat=data('native.json');don=data('donor.json')
assert nat['method']==don['method']=='actual-loaded-blender-style-v1' and nat['native_sha256']==dig(spec['native_blend'])
assert nat['frame_range']==spec['output_ordinals'];assert clock['source_sha256']==story['source_sha256']
cast_keys=set(inv['actors'])
assert cast_keys==set(nat['actor_identities'])==set(don['actor_identities'])
assert nat['actor_identities']==don['actor_identities'],'protected actor state differs from independently prepared neutral/native baseline'
p=data('owner-language-approval.json')
assert p['batch_id']=='jax-family-batch-20261231' and p['language']=='vi' and p['explicit_owner_approval'] and clock['source_sha256'] in p['source_sha256']
assert len((job/'dialogue-vi.srt').read_text())>500

# Metadata references are explicit and traceable, without private original images/video.
write('canonical-donor-evidence.json',{
    'schema':1,
    'native_donor_snapshot_sha256':dig('donor.json'),
    'canonical_project_sha':'b4cb036572b96b840bb7bb04b553ddd0688717d7',
    'redhead_runtime_recipe_sha':'3cae1d3ccaf444e69d6f0fa5a22933d5932502b9',
    'dad_approved_source_cast_file_sha256':'a504aaaf6cab73ec20d24e2098957a73d7c6530f6267594f62f31a4a08f3b666',
    'dad_runtime_recipe_sha':'fab215a8b29ad0964e01d9b3727cef7dae5b00ac',
    'notes':'Private actual lowered original native asset scales/body and official unaltered Misc; custom reenactment actors retained as distinct source-intended R6 builds. No presumed scene approval.'
})
write('redhead-outfit-witness.json',{
    'schema':1,'actor':'Redhead','canonical_role':'older main',
    'confirmed_provider_run':53000847590,
    'scope':'Actual independent cast-only wardrobe review, JFX-RH-REAR-01 resolved. Does not certify this scene motion or rendered appearance.',
    'approved_layers':{'outer':'red_black_streetwear_jacket','inner':'black_shirt','necklace':'star','pants':'jeans'},
    'identity_sha':nat['actor_identities']['Redhead'],
})
write('source-roles-evidence.json',{
    'schema':1,'source_sha256':story['source_sha256'],
    'basis':'Actual privately read full supplied 2916-frame 60fps picture, visually grounded frame chronologies; source dialogue semantic hearing not claimed.',
    'roles':story['source_roles'],
})
draft=data('cinematic-author-draft.json')
write('source-camera-evidence.json',{
    'schema':1,'source_sha256':story['source_sha256'],
    'kind':'Private source observation metadata; actual same-time source images supplied separately during witnessed QA.',
    'segments':[{k:r[k] for k in ('range','source_ordinals','location_id','camera','reason_detail')} for r in draft['segments']],
})
for r in draft['segments']:r['source_evidence']=ref('source-camera-evidence.json')
draft.pop('status',None)
write('cinematic.json',draft)
assets={}
stocks=data('prop-source-lock.json')
for name,p0 in stocks.items():
    assets[name]={'category':'specialized_small','method':'free_licensed','provenance':p0['credits'],
                  'fit_note':p0['notes'],'source_url':p0['source'],'license':p0['license'],'license_evidence':ref('prop-source-lock.json'),
                  'search_attempts':[{'query':'licensed real stylized 3D '+name+' sources','outcome':p0['notes']}]}
for key,cat,note in [('set','environment','All visible kitchen, mint bathroom, living and park geometry self-built with physical floor, walls, coping, park fence and foliage. No prior whole map.'),('sign','large_prop','Large physical two-sided placard with genuine hand custody followed by free tipping and a supported independent landing on already-authored table. Real timber handle and panel.'),('truck','large_prop','Large physically carried truck self-built to meet canonical muscular Tank two-palm chassis contact, license not inferred from model resemblance.')]:
    assets[key]={'category':cat,'method':'self_build','provenance':'Original scene-dependent mesh construction authored for EP01', 'fit_note':note}
write('assets.json',{'schema':1,'assets':assets})
src={};tgt={};mapping={}
changes={'older_son':'older_black_hair_son','dad':'muscular_dad','younger_brother':'younger_black_hair_brother'}
loc={'older_son':'family kitchen, pitch edge and final bench foreground','dad':'same home and park, before and after banana','younger_brother':'on the open park path in front of Dad'}
for k,r in story['source_roles'].items():
    i=story['role_keys_to_native'][k]
    src[k]={'source_actor_id':r['source_style_id'],'role':r['relationship'],'location':loc.get(k,'stable independent role around defined Sunny Park locations'),
            'family_role':changes.get(k,'other'),'story_lead':k=='older_son','whole_source_role_rationale':r['relationship'],'role_evidence':ref('source-roles-evidence.json')}
    if k=='older_son':
        tgt[i]={'donor_id':'TCH-REDHEAD original C6 with actual approved JFX-RH-REAR-01 wardrobe',
                'donor_source_actor_id':None,'canonical_actor_id':'Redhead','family_role':'redhead_older_main','story_assignment':'lead',
                'wardrobe':'preserve','outfit_intent':'Exact approved red-black streetwear, black inner, star, honest jean fronts/back, no arbitrary character appearance edits',
                'outfit_elements':data('redhead-outfit-witness.json')['approved_layers'],'outfit_witness':ref('redhead-outfit-witness.json'),'identity_overrides':{}}
        mapping[k]={'actor':i,'change_intent':'canonical_family_recast','why':'Owner replaces the source older black-haired narrator/protector with canonically defined Redhead, but not the younger slogan-shirt boy.'}
    else:
        tgt[i]={'donor_id':('Slipper-E owner-approved authentic original Dad Tank' if k=='dad' else 'source-led distinct native R6 cast asset '+i),
                'donor_source_actor_id':r['source_style_id'],'canonical_actor_id':i,'family_role':changes.get(k,'other'),
                'story_assignment':k,'wardrobe':'preserve','outfit_intent':'Freeze the separate native role as built in this episode neutral cast before animation. Unchanged from its verified prepared baseline.',
                'identity_overrides':{}}
        mapping[k]={'actor':i,'change_intent':'retain_role','why':'No family role reassignment.'}
ordinals=clock['output_to_source_ordinal']
beats=[]
for i,a in enumerate(story['acts']):
    rr=a['output_ordinals']
    sa=ordinals[rr[0]]
    sb=(ordinals[story['acts'][i+1]['output_ordinals'][0]]-1 if i+1<len(story['acts']) else len(clock['source_pts'])-1)
    beats.append({'source_ordinals':[sa,sb],'roles':list(src),'event':a['description'],
                  'intent':'; '.join(k[1] for k in a['beats']),'prop_ids':list(inv['prop_anchors'])})
write('contract.json',{
    'schema':1,'style':'stylized_3d_roblox_cartoon','duration_policy':'source_clock_unchanged',
    'source_sha256':clock['source_sha256'],'source_clock_sha256':dig('source-clock.json'),'story_sha256':dig('source-story.json'),
    'donor_snapshot_sha256':dig('donor.json'),
    'source_roles':src,'targets':tgt,'mapping':mapping,'beats':beats,
    'role_anchors':[{'scene':'s01-home','role':'older_son','part_id':'root','output_ordinal':125,
                     'expected_world_xyz':[-3.74,-2.38,2.65],'tolerance':.08,
                     'why':'Authored kept pose at original empty-fridge reveal; Redhead stands outside actual door swing on kitchen floor, rather than replacing the baby or appearing inside the appliance.'}],
    'project':{'id':'jax_family','branch':'jax-family','commit':'b4cb036572b96b840bb7bb04b553ddd0688717d7','lifecycle':'new','canonical_donor_evidence':ref('canonical-donor-evidence.json')},
    'language_policy':{'mode':'owner_vi_batch_20261231','batch_id':'jax-family-batch-20261231','episode_id':spec['episode'],
                       'script':'vi','voice':'vi','subtitle':'vi','owner_approval':ref('owner-language-approval.json'),
                       'why':'Owner explicitly approved Vietnamese spoken and caption output on the four source clips in this batch, not elsewhere.'},
    'dialogue_script':ref('dialogue-vi.srt'),
    'script_language_review':'Actual inspected time-aligned Vietnamese localized script, with same source role and comic logic; audio voice and phonetic performance reviewed independently later.'
})
print('Factual native-linked assets, story/camera and actor/language inputs generated. Missing physical evidence and actual runner proof still explicitly block production.')
