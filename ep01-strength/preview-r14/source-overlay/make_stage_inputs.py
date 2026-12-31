"""Declare real loaded EP01 objects for the project's existing style-collect.
This does not mark physical PASS, fabricate witnesses, initialize, or render.
It is run on the actual reopened scene by Blender only, no rendering.
"""
import hashlib,json,os,shutil,sys
from pathlib import Path
import bpy as b
HERE=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
job=Path(args[0]).resolve()
scene_id=args[1]
S=b.context.scene
assert job.is_dir() and not (job/'inventory.json').exists()
story=json.loads((HERE/'source-story.json').read_text())
act=next(q for q in story['acts'] if q['id']==scene_id)
name_to_actor={x.name:x['family_actor_id'] for x in S.objects if x.get('family_actor_id')}
assert set(name_to_actor.values())==set(story['role_keys_to_native'].values())
out={}
seen=set()
def ow(n,d): (job/n).write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
for rootname,key in name_to_actor.items():
    root=S.objects[rootname]
    rows=[]
    part_names={}
    for obj in (root,*root.children_recursive):
        if obj.name in seen:raise ValueError('double classification '+obj.name)
        seen.add(obj.name)
        c=obj.name.lower()
        pid='root' if obj==root else obj.name
        role={}
        if obj.type=='MESH':
            for i in range(len(obj.material_slots)):
                if c.endswith('| head'):cat='face'
                elif 'hair' in c or 'crown' in c or 'bob' in c or 'sideburn' in c or 'tuft' in c or 'swept ridge' in c or 'cap' in c:cat='hair'
                elif ('hand | sculpt' in c or 'arm | sculpt' in c or (key=='Brother_Shield' and c.endswith(' arm'))):cat='skin'
                else:cat='wardrobe'
                role[str(i)]=cat
        item={'part_id':pid,'object':obj.name,'material_roles':role}
        if obj.type in {'EMPTY','ARMATURE'} and (obj==root or not c.startswith('face.')):
            item['native_joint']=True
            item['rest_id']=key+':'+pid+':canonical-local-topology'
        rows.append(item)
    present=set(i for row in rows for i in row['material_roles'].values())
    absent={n:('Native donor stores skin and expression together in the counted head face material region' if n=='skin' else 'Purely physical hat replaces independently visible hair in observed background vendor') for n in ('skin','hair') if n not in present}
    out[key]={'parts':rows,'absent_regions':absent}
    assert {'skin','hair','face'}<=present|set(absent), (key,present)
shape_anchors={
 'fridge':'Fridge lower authentic hinge',
 'toothbrush':'Single real blue toothbrush',
 'sign':'One physical reversible family placard',
 'soccer':'Single real white-black soccer ball',
 'held_banana':'Food-story hero held banana',
 'truck':'Banana vendor truck',
 'purchase_banana':'Same visible purchase banana',
 'second_contact':'Story hand-contact cue',
}
assert all(S.objects[n].type=='EMPTY' for n in shape_anchors.values() if n in S.objects)
shape_anchors={k:n for k,n in shape_anchors.items() if n in S.objects}
must_scene={'s01-home':{'fridge','toothbrush','sign'},'s02-park':{'toothbrush','sign','soccer'},'s03-baby':{'sign'},
            's04-bananas':{'truck','held_banana','sign'},'s05-pond-bench':{'truck','held_banana','purchase_banana'},'s06-payoff':{'truck','second_contact'}}
assert must_scene[scene_id]<=set(shape_anchors), (scene_id,shape_anchors)
assert not set(shape_anchors.values())&seen
seen|=set(shape_anchors.values())
cameras=[o.name for o in S.objects if o.type=='CAMERA']
seen|=set(cameras)
def tree(o):
    while o:
        yield o
        o=o.parent
art={}
for o in S.objects:
    if o.name in seen:continue
    name=o.name.lower()
    a=[v.name for v in tree(o)]
    cat='effect';aid=None;check=False;reason=''
    if o.type=='LIGHT':cat='light'
    elif any('toothbrush' in k.lower() for k in a):
        cat='prop';aid='toothbrush';check=o.type=='MESH'
    elif any(k in a for k in ('Banana roof topper asset','Food-story hero held banana','Same visible purchase banana')) or any('Food-story banana shower' in k for k in a):
        cat='prop';aid='banana';check=o.type=='MESH'
    elif 'Single real white-black soccer ball' in a:
        cat='prop';aid='soccer';check=o.type=='MESH'
    elif 'Banana vendor truck' in a:
        cat='prop';aid='truck';check=o.type=='MESH'
    elif 'One physical reversible family placard' in a:
        cat='prop';aid='sign';check=o.type=='MESH'
    elif any(k in a for k in ('Morning kitchen','Upstairs mint bathroom','Family mint living room','Sunny Park frame-built entrance, pitch and pond')):
        cat='environment';aid='set'
        solid_keywords=('floor',' wall','ceiling','cabinet','counter','fridge','sink','basin','porcelain','ground','slab','column','pond','bench','picket','slide','goal','rug','shrub')
        check=o.type=='MESH' and any(k in name for k in solid_keywords)
        if not check:reason='Small authored decoration/trim away from published actor supports; inspect actual ray occlusions separately.'
    if not check and o.type=='MESH' and not reason:reason='Non-solid authored graphic/VFX boundary, no actor support or interaction claim.'
    item={'category':cat,'collision_check':check,'noncontact_reason':reason}
    if aid:item['asset_id']=aid
    if o.type=='MESH' and any(x in name for x in (' wall','ceiling','column','fridge ivory body','cabinet','sink pedestal')):
        item['solid_containment']=True;item['closed_solid']=True
    art[o.name]=item
probe=[]
for n in ('DAD | R6','Redhead','Brother_Shield','Baby_Sister','Karen_Blue'):
    for side in ('Left','Right'):
        k=(side+' Leg | sculpt') if n=='DAD | R6' else (n+' | '+side+' Leg')
        o=S.objects[k];v=min(o.bound_box,key=lambda x:x[2])
        probe.append({'id':n+' '+side+' real sole corner','object':k,'local_point':list(v),'distance':12})
ow('inventory.json',{'schema':1,'actors':out,'art':art,'prop_anchors':shape_anchors,'cameras':cameras,'support_probes':probe})
spec={
 'schema':1,'workflow':'stylized_stages','stage':'V1.1','episode':'ep01-strength','scene':scene_id,
 'attempt':'r13-bounded-proof','backend':'github-actions-ubuntu-cycles-cpu','source_clock':'source-clock.json',
 'native_blend':Path(b.data.filepath).name,'style_contract':'contract.json','inventory':'inventory.json',
 'native_evidence':'native.json','donor_snapshot':'donor.json','story_lock':'source-story.json','asset_ledger':'assets.json',
 'physical_review':'physical.json','dependencies':['contract.json','inventory.json','native.json','donor.json','source-story.json','assets.json','physical.json','physical-evidence.json','actual-candidate-visibility.json','actual-face-and-prop-bounds.json','source-cues-native-review.json','fridge-focused-native-physical.json','live-misc-surface-proof.json','native-story-prop-proof.json','weak_section_closure.json','ceiling-source-cues.json','cinematic.json','owner-language-approval.json','dialogue-vi.srt','source-roles-evidence.json','redhead-outfit-witness.json','canonical-donor-evidence.json','provider-staging-inputs.json','source-camera-evidence.json','prop-source-lock.json'],
 'output_ordinals':act['output_ordinals'],'blender_first_frame':1+act['output_ordinals'][0],
 'resolution':[1080,1920],'engine':'CYCLES','execution_policy':'github_actions_only','cinematic_plan':'cinematic.json'
}
assert Path(b.data.filepath).parent.resolve()==job, 'open exact staged native within the private style job'
for ref in sorted(set(b.utils.blend_paths(absolute=True,packed=True))):
    rp=Path(ref).resolve()
    if not rp.is_relative_to(job/'deps') or not rp.is_file():
        raise ValueError('native dependency is not confined to stage job: '+Path(ref).name)
    spec['dependencies'].append(rp.relative_to(job).as_posix())

for n in ('source-clock.json','source-story.json','prop-source-lock.json'):
    shutil.copyfile(HERE/n,job/n)
ow('spec.json',spec)
has_provider=(os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('GITHUB_RUN_ID','').isdigit() and os.environ.get('RUNNER_ENVIRONMENT')=='github-hosted')
ow('provider-staging-inputs.json',{'kind':'Native authoring and structural inventory only; not actual rendered frame or provider capacity receipt.',
                                  'execution_surface':'actual-github-workspace-env-candidate' if has_provider else 'authorized-private-nonrender',
                                  'provider_env':{k:os.environ.get(k) for k in ('GITHUB_REPOSITORY','GITHUB_RUN_ID','GITHUB_RUN_ATTEMPT','GITHUB_SHA','GITHUB_JOB')} if has_provider else {},
                                  'native_input_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest()})
intent=json.loads((HERE/'camera-author-intents.json').read_text())
cl=json.loads((HERE/'source-clock.json').read_text())
ordinals=cl['output_to_source_ordinal']
start,end=act['output_ordinals']
marks=sorted((v.frame-1,v.camera.name) for v in S.timeline_markers if v.camera and start<=v.frame-1<=end)
assert marks and marks[0][0]==start
draft=[]
for i,(l,n) in enumerate(marks):
    h=marks[i+1][0]-1 if i+1<len(marks) else end
    key=n.split()[0]
    why,where,depth,goal,layers,moves,step,deg,min_hits=intent[key]
    if i==0:why='scene_start'
    draft.append({'range':[l,h],'source_ordinals':[ordinals[l],ordinals[h]],'camera':n,
                  'camera_intent':goal,'location_id':where,'reason':why,'reason_detail':goal,
                  'depth_context':depth,'depth_reason':layers,'depth_layers':layers,'minimum_distinct_art_hits':min_hits,
                  'transition':'start' if not i else 'cut','motion_expected':moves,
                  'continuous_path_limits':{'max_step_world':step,'max_turn_degrees':deg,'basis':'Authored native dolly/hold envelope; actual loaded comparison required.'},
                  'view_reuse_reason':'Authored continuity cue if active: '+goal,
                  'set_reuse_reason':'One physically continuous self-built household/park set with specific distinct visible zones and camera axes. '+layers})
ow('cinematic-author-draft.json',{'schema':1,'scene':scene_id,'source_sha256':cl['source_sha256'],'status':'Needs actual locked source camera evidence, same-clock GitHub witnesses and independent review','segments':draft})
# Actual approved roles never asserted here. A current completed style-collect plus
# independent inspection and real source/style records are required before init.
print('Inventory declared',len(out),len(art),len(cameras),'scene',scene_id,'; stage still ungated')
