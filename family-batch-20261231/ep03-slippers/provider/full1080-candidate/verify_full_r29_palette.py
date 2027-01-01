"""R29 owner-approved, non-render art palette. Real R28 geometry, source poses,
actual area-light keys, canonical actor materials and source clock unchanged.
Apply full-size then validate same actual source after phone-only derivative.
"""
import bpy as b,hashlib,json,sys
from pathlib import Path
S=b.context.scene
ROOTS=('Redhead','Mom','Brother','Grandma','DAD | R6','stranger','neighborA','neighborB','neighborC')
# Explicit art only: saturated source-compatible Christmas color families,
# not recoloring copyrighted or donor textures. The foreground remains the
# existing physical rug, authored warm terracotta, not mislabeled as wood.
P={
'Fir green wall plaster':('0B5417',.035,.76),
'Mustard wallpaper lower rail':('DE9B19',.035,.76),
'Cream joinery':('FFF0D5',.02,.66),'Linen ceiling':('FFF2DD',.02,.82),
'Lounge deep midnight rug':('963918',.025,.91),
'Hand dark wood':('74301B',.025,.65),'Cabinet medium opened wood':('B66F32',.02,.69),
'Restful navy porch door':('193A62',.025,.65),
'Blue sage neighborhood siding':('438E85',.022,.67),
'Bright teal standing seam roof':('178DB0',.03,None),
'Neighbor muted burgundy wood trim':('A43C31',.025,.65),
'Summer short grass':('38992E',.028,.89),
'Pale rolled front sidewalk':('CFDACE',.015,.82),
'Warm linen sofa texture':('E9CE9F',.015,.82),'Sofa self-bound edge':('D0B486',.015,.82),
'Gift wrap Carmine':('D91F24',.035,.61),'Gift wrap Evergreen':('219E35',.025,.61),
'Gift wrap Cobalt':('145CCB',.035,.61),'Gift wrap Purple':('9227B2',.023,.61),
'Gift wrap Copper':('F39B17',.025,.61),
'Satin ribbon Gold':('F6B91D',.04,.48),'Satin ribbon Light cream':('FFE3A5',.025,.48),
'Satin ribbon Carmine':('D51C27',.03,.48),'Satin ribbon Silver':('DBE6E7',.02,.48),
'Off-white calendar stock':('FFE8B9',.025,.78),'Neutral deep ink':('18161A',0,.7),
'Warm gold tree star':('F5BC28',.045,None),
'Original rear winter green lawn':('41973A',.018,.88),
'Rear garden original gray-green privacy wall':('609A65',.015,.9),
'Rear garden original capped cedar trim':('56783D',.012,.9),
'Rear garden original pale stone pillars':('BFBF97',.012,.9),
}
for i,h in enumerate(('A43B1A','B04420','9D3217','BC4F25','953018','AD3E1D')):
 P['Honey plank series '+str(i)]=(h,.025,.69)
for i,h in enumerate(('17632B','2A8D37','237733')):P['Fir needles '+str(i)]=(h,.025,.81)
shared_required_original={'Gift wrap Carmine':'C72939','Gift wrap Cobalt':'1C49AF','Satin ribbon Gold':'E9AE39','Off-white calendar stock':'FAE8CE','Neutral deep ink':'242126'}
required={'Fir green wall plaster','Mustard wallpaper lower rail','Cream joinery','Linen ceiling','Lounge deep midnight rug','Hand dark wood','Gift wrap Carmine','Gift wrap Cobalt','Satin ribbon Gold','Off-white calendar stock','Neutral deep ink'}
def rawsha(v):return hashlib.sha256(v).hexdigest()
def sha(p):return rawsha(Path(p).read_bytes())
def H(v):return rawsha(json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode())
def val(x):
 if isinstance(x,(str,bool,int,float)) or x is None:return x
 try:return [float(q) for q in x]
 except (TypeError,ValueError):return str(x)
def sig(m):
 t=m.node_tree
 q={'diffuse':list(m.diffuse_color),'use_nodes':m.use_nodes,'nodes':[],'links':[]}
 if t:
  for n in sorted(t.nodes,key=lambda n:n.name):
   z={'name':n.name,'type':n.bl_idname,'mute':bool(n.mute),'inputs':[[x.identifier,val(x.default_value)]for x in n.inputs if hasattr(x,'default_value')]}
   if hasattr(n,'image') and n.image:
    z['image']=[n.image.name_full,rawsha(n.image.packed_file.data) if n.image.packed_file else None]
   q['nodes'].append(z)
  q['links']=sorted([l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier]for l in t.links)
 return H(q)
def protected():
 names=set()
 for root in ROOTS:
  o=S.objects[root];names.update(x.name for x in [o,*o.children_recursive])
 return names
def material_map():
 actions=protected();a={};s={}
 for o in S.objects:
  for slot in o.material_slots:
   if slot.material:
    q=a if o.name in actions else s
    q.setdefault(slot.material.name,set()).add(o.name)
 return a,s
def sigset(names):return {n:sig(b.data.materials[n]) for n in sorted(names)}
def geometry_structure():
 # Stable source object structure and real mesh connectivity/coords, before
 # and after style; excludes material property values and view/world.
 objs=[]
 for o in sorted(S.objects,key=lambda o:o.name):
  row=[o.name,o.type,o.parent.name if o.parent else None,o.data.name if o.data else None,
       list(o.location),list(o.rotation_euler),list(o.scale),bool(o.hide_render),
       [x.material.name if x.material else None for x in o.material_slots]]
  if o.type=='MESH':
   m=o.data; row.append(H([[list(v.co) for v in m.vertices],[list(p.vertices)for p in m.polygons]]))
  objs.append(row)
 return H(objs)
def scene_state():
 bg=S.world.node_tree.nodes['Background']
 return {'view_transform':S.view_settings.view_transform,'look':S.view_settings.look,
         'exposure':S.view_settings.exposure,'gamma':S.view_settings.gamma,
         'world_color':list(bg.inputs['Color'].default_value),'world_strength':bg.inputs['Strength'].default_value,
         'keyed_lights':{o.name:[o.data.energy,list(o.data.color)]for o in S.objects if o.type=='LIGHT'}}
def rgb(s):
 v=[int(s[i:i+2],16)/255 for i in (0,2,4)]
 return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v)+(1.,)
def loaded_art():
 a,art=material_map()
 assert required<=set(art),('Missing actual source art', sorted(required-set(art)))
 return a,art
def apply(out,proof):
 prior=Path(b.data.filepath);assert out.parent.resolve()==prior.parent.resolve()
 assert not out.exists() and not proof.exists()
 S.frame_set(0);b.context.view_layer.update()
 a,art=loaded_art();before_canonical=sigset(a);before_geometry=geometry_structure();before=scene_state()
 changed={}; skipped={};shared_verified={}
 for n,(color,em,rough) in P.items():
  if n not in art:
   skipped[n]='not used by current scoped actual art';continue
  if n in a:
   # Actual R29 provider caught a material shared with protected actor
   # descendants. Preserve it exactly; do not rename slots/recolor donors.
   # Required shared materials can keep only their exact known original
   # authored source colors. Standard view affects actual raster, not donor.
   if n in required:
    assert n in shared_required_original,('Required structural art unexpectedly shares canonical actor material',n)
    m=b.data.materials[n];bs=m.node_tree.nodes.get('Principled BSDF')
    assert bs and not bs.inputs['Base Color'].is_linked
    actual=list(bs.inputs['Base Color'].default_value);expected=rgb(shared_required_original[n])
    assert all(abs(x-y)<.000002 for x,y in zip(actual,expected)),('Unexpected original shared material color',n,actual,expected)
    shared_verified[n]={'original_authored_srgb':shared_required_original[n],'actual_source_linear_rgba':actual,
     'canonical_and_art_material_sha256':sig(m),'actual_art_object_count':len(art[n]),'actual_protected_object_count':len(a[n]),
     'preserved_original_color_no_slot_change':True}
   skipped[n]='canonical shared material preserved';continue
  m=b.data.materials[n];bs=m.node_tree.nodes.get('Principled BSDF')
  assert bs and not bs.inputs['Base Color'].is_linked,('Linked source art not safe to recolor',n)
  prior_hash=sig(m);old=list(bs.inputs['Base Color'].default_value)
  m.diffuse_color=rgb(color);bs.inputs['Base Color'].default_value=rgb(color)
  bs.inputs['Emission Color'].default_value=rgb(color);bs.inputs['Emission Strength'].default_value=em
  if rough is not None:bs.inputs['Roughness'].default_value=rough
  changed[n]={'source_srgb':color,'before_linear_rgba':old,'after_linear_rgba':list(bs.inputs['Base Color'].default_value),
              'emission_strength':em,'roughness':bs.inputs['Roughness'].default_value,'before_sha256':prior_hash,'after_sha256':sig(m),
              'actual_art_object_count':len(art[n])}
 assert required<=(set(changed)|set(shared_verified)) and all(v['before_sha256']!=v['after_sha256'] for v in changed.values())
 assert set(changed).isdisjoint(shared_verified)
 # Standard retains crisp saturated color, not AgX compressed cinema.
 # Slight exposure reduction protects original light mint/pale cast.
 S.view_settings.view_transform='Standard';S.view_settings.look='None';S.view_settings.exposure=-.18;S.view_settings.gamma=1.
 bg=S.world.node_tree.nodes['Background'];bg.inputs['Color'].default_value=(.43,.40,.35,1);bg.inputs['Strength'].default_value=.36
 assert sigset(a)==before_canonical and geometry_structure()==before_geometry
 after=scene_state();assert after['keyed_lights']==before['keyed_lights']
 b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True,relative_remap=False)
 q={'status':'R29 source art candidate; no render or stage approval','before_native_sha256':sha(prior),'styled_full_native_sha256':sha(out),
 'approved_scope':'owner bright colorful 3D cartoon, no photoreal/dim mood','actual_geometry_structure_sha256':before_geometry,
 'canonical_actor_material_signature':before_canonical,'actual_canonical_actor_materials_unchanged':True,
 'actual_existing_area_lights_unchanged_here':True,'before_view_world':before,'after_view_world':after,
 'palette_art_materials':changed,'canonical_shared_required_art_preserved_exact':shared_verified,'nonessential_materials_preserved':skipped,
 'actual_required_art_materials_complete':True,'authorized_preview_only_witness_ordinals':[0,49,90,148]}
 proof.write_text(json.dumps(q,indent=2)+'\n')
 print('R29 real source art materials styled',len(changed), 'exact original shared required art',len(shared_verified),'canonical protected materials',len(before_canonical),'no render',flush=True)
def verify(author,resolution,proof):
 q=json.loads(author.read_text());r=json.loads(resolution.read_text())
 assert r['source_full1080_native_sha256']==q['styled_full_native_sha256']==sha(b.data.filepath)
 assert (S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage)==(1080,1920,100)
 S.frame_set(0);b.context.view_layer.update();a,art=loaded_art()
 assert geometry_structure()==q['actual_geometry_structure_sha256']
 assert sigset(a)==q['canonical_actor_material_signature']
 assert scene_state()==q['after_view_world']
 for n,v in q['palette_art_materials'].items():
  assert n not in a and len(art[n])==v['actual_art_object_count'] and sig(b.data.materials[n])==v['after_sha256']
 for n,v in q['canonical_shared_required_art_preserved_exact'].items():
  assert n in a and n in art and n in shared_required_original
  assert len(a[n])==v['actual_protected_object_count'] and len(art[n])==v['actual_art_object_count']
  assert sig(b.data.materials[n])==v['canonical_and_art_material_sha256'] and v['preserved_original_color_no_slot_change']
  assert v['original_authored_srgb']==shared_required_original[n]
 assert required<=(set(q['palette_art_materials'])|set(q['canonical_shared_required_art_preserved_exact']))
 proof.write_text(json.dumps({'status':'actual reopened R29 palette and canonical identity exact; still witness permission separately required',
 'actual_current_native_sha256':sha(b.data.filepath),'actual_author_palette_sha256':sha(author),
 'actual_phone_resolution_proof_sha256':sha(resolution),'actual_geometry_structure_sha256':q['actual_geometry_structure_sha256'],
 'actual_canonical_material_count':len(a),'actual_art_material_count':len(q['palette_art_materials']),'actual_shared_required_art_preserved_count':len(q['canonical_shared_required_art_preserved_exact']),
 'actual_all_canonical_actor_materials_unchanged':True,'actual_reopened_palette_verified':True,
 'accepted_prior_style_witness_ordinals':[0,49,90,148],'current_candidate_scope':[0,163],'actual_loaded_resolution':[1080,1920]},indent=2)+'\n')
 print('R29 current reopened palette verified; no render')
args=sys.argv[sys.argv.index('--')+1:]
if args[0]=='verify' and len(args)==4:verify(*map(Path,args[1:]))
else:raise ValueError('expected full1080 verify path list only')
