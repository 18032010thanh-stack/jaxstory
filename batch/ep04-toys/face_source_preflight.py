"""Verify actual cycles Material Output selects one approved live Misc bitmap.
All native geometry, complexion and shade chain remain canon. Evidence only, no render.
"""
import bpy as b,sys,json,re,hashlib
from pathlib import Path
from array import array
S=b.context.scene
case,plan_p,facedir,out=map(str,sys.argv[sys.argv.index('--')+1:])
assert case in {'episode','opening','neutral'}
plan_p,facedir,out=map(lambda x:Path(x).resolve(),[plan_p,facedir,out])
plan=json.loads(plan_p.read_text())
assert plan['schema']==1 and plan['episode']=='EP04'
source_native=Path(b.data.filepath).resolve()
face_inputs={}
for actor,steps in plan['actors'].items():
 assert actor in S.objects and steps[0]['blender_frame']==1
 assert [q['blender_frame'] for q in steps]==sorted(set(q['blender_frame'] for q in steps))
 for mid in {q['misc_id'] for q in steps}:
  x=facedir/('texture.%04d.png'%mid)
  assert x.is_file(),(actor,mid)
  face_inputs[mid]=hashlib.sha256(x.read_bytes()).hexdigest()
checked=[1] if case=='neutral' else range(1,(219 if case=='opening' else 1200)+1)
cache={}
last_states={}
actual_anchors={}
changes={actor:[] for actor in plan['actors']}
def true(face,frame,ev):
 head=S.objects[face].evaluated_get(ev)
 assert {p.material_index for p in head.data.polygons}=={0}
 mat=head.material_slots[0].material;n=mat.node_tree
 outs=[o for o in n.nodes if o.type=='OUTPUT_MATERIAL' and o.is_active_output and o.target in {'ALL','CYCLES'}]
 assert len(outs)==1 and len(outs[0].inputs['Surface'].links)==1,(face,'no single active Surface')
 surf=outs[0].inputs['Surface'].links[0].from_node
 links={}
 selected=[]
 def walk(node,trail):
  p=(*trail,node.name)
  assert len(p)<=len(n.nodes),(face,'cyclic native face tree')
  if node.type=='TEX_IMAGE' and node.image:links[node.name]=(node,p)
  if (q:=re.fullmatch(r'Misc(\d{4})',node.name)):
   i=int(q[1]);s=node.inputs[0];path=s.path_from_id('default_value')
   a=n.animation_data.action;fc=a.fcurves.find(path)
   assert fc is not None and all(k.interpolation=='CONSTANT' for k in fc.keyframe_points),(face,i,'selector no exact stepped clock')
   assert abs(s.default_value-fc.evaluate(frame))<1e-6,(face,frame,i,'actual current shader differs from its keyed selector')
   branch=node.inputs[2 if s.default_value>.5 else 1]
   assert len(branch.links)==1,(face,frame,i,'selected live arm not singly linked')
   if s.default_value>.5:selected.append(i)
   walk(branch.links[0].from_node,p)
  else:
   for q in node.inputs:
    for k in q.links:walk(k.from_node,p)
 walk(outs[0],())
 assert len(selected)==1,(face,frame,selected,'no unique reachable authorized expression')
 i=selected[0];ts=[(t,p) for t,p in links.values() if t.label.startswith('Verified original Misc ')]
 assert len(ts)==1 and ts[0][0].label=='Verified original Misc '+str(i),(face,frame,selected,list(links))
 assert all(t.image.name!='Redhead Misc 18' for t,p in links.values()),(face,frame,'stale baked expression reachable')
 node,path=ts[0];im=node.image;assert im.packed_file and im.name.startswith('texture.%04d.png'%i)
 if face=='Redhead | Head':
  assert surf.type=='EMISSION' and any('Hue/Saturation' in q for q in path),(face,frame,path)
 else:assert surf.type=='BSDF_PRINCIPLED',(face,frame,surf.type)
 if im.name not in cache:
  p=hashlib.sha256(bytes(im.packed_file.data)).hexdigest()
  assert p==face_inputs[i],(face,i,'packed bitmap differs from original verified Misc source')
  px=array('f',[0.0])*len(im.pixels);im.pixels.foreach_get(px)
  cache[im.name]={'packed_official_bytes_sha256':p,'decoded_texture_rgba32_sha256':hashlib.sha256(px.tobytes()).hexdigest(),
                  'width':im.size[0],'height':im.size[1]}
 return {'misc_id':i,'active_surface':surf.type,'directly_selected_source':im.name,'texture_path_from_output':path,
         **cache[im.name]}
map_expected={}
for name,seq in plan['actors'].items():
 i=0;x={}
 for f in checked:
  while i+1<len(seq) and seq[i+1]['blender_frame']<=f:i+=1
  x[f]=seq[i]['misc_id']
 map_expected[name]=x
intent_at={q['blender_frame']:q for q in plan['opening_witness_intent']}
for o,q in intent_at.items():
 assert q['source_ordinal']==2*q['output_ordinal'] and o==q['output_ordinal']+1
 assert set(q['expected_actual_ids'])==set(plan['actors'])
 # Compare independently authored source-frame intent to the exact timeline plan.
 for a,w in q['expected_actual_ids'].items():
  if o in map_expected[a]:assert map_expected[a][o]==w,(o,a,w)
for f in checked:
 S.frame_set(f);ev=b.context.evaluated_depsgraph_get()
 if f in intent_at:actual_anchors[str(f)]={'source_ordinal':intent_at[f]['source_ordinal'],'rendered_actor_texture_ids':{}}
 for actor in plan['actors']:
  hit=true(actor,f,ev);want=map_expected[actor][f]
  if f in intent_at:actual_anchors[str(f)]['rendered_actor_texture_ids'][actor]=hit['misc_id']
  assert hit['misc_id']==want,(actor,f,want,hit)
  if last_states.get(actor)!=want:
   changes[actor].append({'blender_frame':f,'source_ordinal':2*(f-1),'actual':hit,'intended_misc_id':want})
   last_states[actor]=want
result={'schema':1,'mode':case,'native_sha256':hashlib.sha256(source_native.read_bytes()).hexdigest(),
        'plan_sha256':hashlib.sha256(plan_p.read_bytes()).hexdigest(),
        'native_frame_span':[min(checked),max(checked)],'total_verified_native_frames':len(checked),
        'actual_main_actor_role_transitions':changes,'source_intent_checkpoints':actual_anchors,'unchanged_original_face_contract':'exact original bitmap source and actual native output graph, no rerig'}
out.write_text(json.dumps(result,indent=2)+'\n')
print('Actual shader chain and authentic selected texture',case,len(checked),{k:len(v) for k,v in changes.items()},flush=True)
