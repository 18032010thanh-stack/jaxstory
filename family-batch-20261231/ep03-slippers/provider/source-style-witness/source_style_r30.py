"""R30 source-specific visual correction on exact R29 authored native. NO renderer.
Owner latest: original 3D textured material and scene light mood, not candy/plastic.
Keep geometry/rig/role/action/camera/prop custody unchanged. Actual source art only.
"""
import bpy as b,hashlib,json,sys,math
from pathlib import Path
from mathutils import Vector as V
S=b.context.scene;ROOTS=('Redhead','Mom','Brother','Grandma','DAD | R6','stranger','neighborA','neighborB','neighborC')
assert (S.frame_start,S.frame_end,S.render.fps,S.render.resolution_x,S.render.resolution_y)==(0,163,30,1080,1920)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def H(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def rgb(h):
 a=[int(h[i:i+2],16)/255 for i in (0,2,4)];return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in a)+(1.,)
def value(x):
 if isinstance(x,(str,bool,int,float)) or x is None:return x
 try:return [float(q)for q in x]
 except (TypeError,ValueError):return str(x)
def mat_sig(m):
 t=m.node_tree;out={'name':m.name,'diffuse':list(m.diffuse_color),'use_nodes':m.use_nodes,'nodes':[],'links':[]}
 if t:
  for n in sorted(t.nodes,key=lambda x:x.name):
   q={'name':n.name,'type':n.bl_idname,'mute':bool(n.mute),'inputs':[[x.identifier,value(x.default_value)]for x in n.inputs if hasattr(x,'default_value')]}
   for k in ('operation','blend_type','data_type','noise_dimensions','noise_type','wave_type','bands_direction','ring_direction','interpolation','extension','projection','distribution'):
    if hasattr(n,k):q[k]=value(getattr(n,k))
   if hasattr(n,'color_ramp'):
    r=n.color_ramp;q['ramp']={'interpolation':r.interpolation,'color_mode':r.color_mode,'elements':[[e.position,list(e.color)]for e in r.elements]}
   if hasattr(n,'image') and n.image:
    q['image']=[n.image.name_full,hashlib.sha256(n.image.packed_file.data).hexdigest()if n.image.packed_file else None]
   out['nodes'].append(q)
  out['links']=sorted([l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier]for l in t.links)
 return H(out)
actors={x.name for r in ROOTS for x in [S.objects[r],*S.objects[r].children_recursive]}
P={};A={}
for o in S.objects:
 for sl in o.material_slots:
  if sl.material:(P if o.name in actors else A).setdefault(sl.material.name,set()).add(o.name)
def canonical():return {n:mat_sig(b.data.materials[n])for n in sorted(P)}
def matmesh_structure():
 rows=[]
 for o in sorted(S.objects,key=lambda q:q.name):
  r=[o.name,o.type,o.parent.name if o.parent else None,o.data.name_full if o.data else None,[sl.material.name_full if sl.material else None for sl in o.material_slots]]
  if o.type=='MESH':r.append(H([[list(v.co)for v in o.data.vertices],[list(p.vertices)for p in o.data.polygons]]))
  rows.append(r)
 return H(rows)
def matrix(t):return [[round(x,8)for x in row]for row in t]
def states():
 frames={};lights={};ns=sorted(o.name for o in S.objects)
 for f in range(164):
  S.frame_set(f);b.context.view_layer.update();d=b.context.evaluated_depsgraph_get();Q={};L={}
  for n in ns:
   o=S.objects[n];e=o.evaluated_get(d);q={'matrix':matrix(e.matrix_world),'hide':e.hide_render,'type':o.type,'data':o.data.name_full if o.data else None,'slots':[sl.material.name_full if sl.material else None for sl in e.material_slots]}
   if o.type=='ARMATURE':q['pose']={x.name:matrix(x.matrix)for x in e.pose.bones}
   if o.type=='CAMERA':q['camera']=[e.data.lens,e.data.clip_start,e.data.clip_end,e.data.type,e.data.ortho_scale]
   if o.get('current_misc_id')is not None:q['misc']=e.get('current_misc_id',o.get('current_misc_id'))
   if o.type=='LIGHT':L[n]={'type':e.data.type,'energy':e.data.energy,'color':list(e.data.color),'size':getattr(e.data,'size',None),'angle':getattr(e.data,'angle',None)}
   Q[n]=H(q)
  frames[str(f)]={'camera':S.camera.name,'objects':Q};lights[str(f)]=L
 return frames,lights
def scene_view():
 bg=S.world.node_tree.nodes['Background']
 return {'view':S.view_settings.view_transform,'look':S.view_settings.look,'exposure':S.view_settings.exposure,'gamma':S.view_settings.gamma,'world_rgb':list(bg.inputs['Color'].default_value),'world_strength':bg.inputs['Strength'].default_value}
def art(n):
 assert n in A and n not in P,('Protected or missing material cannot be edited',n)
 m=b.data.materials[n];nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');assert bs
 return m,nt,bs
def set_input(nt,s,val):
 for l in list(s.links):nt.links.remove(l)
 s.default_value=val
def link(nt,source,target):
 for old in list(target.links):nt.links.remove(old)
 nt.links.new(source,target)
def node(nt,typ,label):
 q=nt.nodes.new(typ);q.name='R30 source '+label;q.label=q.name;return q
def mathnode(nt,op,a,c=None,label='math'):
 q=node(nt,'ShaderNodeMath',label);q.operation=op
 for i,x in enumerate((a,c)):
  if x is None:continue
  if isinstance(x,(int,float)):q.inputs[i].default_value=x
  else:nt.links.new(x,q.inputs[i])
 return q.outputs[0]
def vecmul(nt,v,k,label):
 q=node(nt,'ShaderNodeVectorMath',label);q.operation='MULTIPLY';nt.links.new(v,q.inputs[0]);q.inputs[1].default_value=k;return q.outputs['Vector']
def mix(nt,fac,a,c,label):
 n=node(nt,'ShaderNodeMixRGB',label);n.blend_type='MIX'
 for i,x in enumerate((fac,a,c)):
  if isinstance(x,(float,int,tuple,list)):n.inputs[i].default_value=x
  else:nt.links.new(x,n.inputs[i])
 return n.outputs[0]
def ramp(nt,fac,trip,label):
 n=node(nt,'ShaderNodeValToRGB',label);r=n.color_ramp;r.interpolation='LINEAR';r.elements[0].position=trip[0][0];r.elements[0].color=rgb(trip[0][1]);r.elements[1].position=trip[-1][0];r.elements[1].color=rgb(trip[-1][1])
 for at,c in trip[1:-1]:r.elements.new(at).color=rgb(c)
 nt.links.new(fac,n.inputs['Fac']);return n.outputs['Color']
def surface(m,bs,nt,h,rough=.8,spec=.16):
 m.diffuse_color=rgb(h);set_input(nt,bs.inputs['Base Color'],rgb(h));set_input(nt,bs.inputs['Roughness'],rough);set_input(nt,bs.inputs['Specular IOR Level'],spec);set_input(nt,bs.inputs['Emission Strength'],0.)
 if 'Coat Weight'in bs.inputs:set_input(nt,bs.inputs['Coat Weight'],0.)
def grain(nt,label,colors,seams=False,porch=False):
 p=node(nt,'ShaderNodeNewGeometry',label+' world position').outputs['Position']
 v=vecmul(nt,p,(.65,12.,2.0),label+' along board anisotropy')
 no=node(nt,'ShaderNodeTexNoise',label+' long wood grain');nt.links.new(v,no.inputs['Vector']);no.inputs['Scale'].default_value=1.65;no.inputs['Detail'].default_value=2.5;no.inputs['Roughness'].default_value=.55
 wa=node(nt,'ShaderNodeTexWave',label+' fine cross grain');wa.wave_type='BANDS';wa.bands_direction='Y';nt.links.new(v,wa.inputs['Vector']);wa.inputs['Scale'].default_value=2.1;wa.inputs['Distortion'].default_value=3.0;wa.inputs['Detail'].default_value=2.
 fac=mix(nt,.27,no.outputs['Fac'],wa.outputs['Color'],label+' layered source grain')
 color=ramp(nt,fac,[(.16,colors[0]),(.50,colors[1]),(.83,colors[2])],label+' reddish directional wood colors')
 if seams:
  q=node(nt,'ShaderNodeSeparateXYZ',label+' real world XY');nt.links.new(p,q.inputs[0])
  # Match real existing family board direction and row size (.312 room units*2.6).
  # Source porch surface is aligned to existing actual porch support bounds.
  y0=13.207998275756836 if porch else 8.11199951171875
  row=mathnode(nt,'DIVIDE',mathnode(nt,'ADD',q.outputs['Y'],y0,label+' y offset'),.8112,label+' row width')
  yf=mathnode(nt,'FRACT',row,None,label+' row fraction');ym=mathnode(nt,'MINIMUM',yf,mathnode(nt,'SUBTRACT',1.,yf,label+' row other'),label+' row edge')
  sy=mathnode(nt,'LESS_THAN',ym,.019,label+' board seam y')
  ri=mathnode(nt,'FLOOR',row,None,label+' row index');rm=mathnode(nt,'MODULO',ri,3.,label+' stagger index')
  x0=8.6449995 if porch else 9.0999994
  x=mathnode(nt,'ADD',mathnode(nt,'ADD',q.outputs['X'],x0,label+' x offset'),mathnode(nt,'MULTIPLY',rm,1.586,label+' stagger'),label+' offset seam')
  xf=mathnode(nt,'FRACT',mathnode(nt,'DIVIDE',x,4.42,label+' length'),None,label+' length fraction')
  xm=mathnode(nt,'MINIMUM',xf,mathnode(nt,'SUBTRACT',1.,xf,label+' length other'),label+' length edge')
  sx=mathnode(nt,'LESS_THAN',xm,.005,label+' board seam x')
  se=mathnode(nt,'MAXIMUM',sx,sy,label+' joint lines')
  color=mix(nt,mathnode(nt,'MULTIPLY',se,.72,label+' soft joint'),color,rgb('3B190B'),label+' restrained actual board joints')
 return color,no.outputs['Fac']
def bump(nt,bs,height,label,strength=.075,distance=.012):
 n=node(nt,'ShaderNodeBump',label+' subtle material relief');n.inputs['Strength'].default_value=strength;n.inputs['Distance'].default_value=distance;nt.links.new(height,n.inputs['Height']);link(nt,n.outputs['Normal'],bs.inputs['Normal'])
def bounded_mask(nt,x,y,xmin,xmax,ymin,ymax,label):
 return mathnode(nt,'MULTIPLY',
  mathnode(nt,'MULTIPLY',mathnode(nt,'GREATER_THAN',x,xmin,label+' x min'),mathnode(nt,'LESS_THAN',x,xmax,label+' x max'),label+' x inside'),
  mathnode(nt,'MULTIPLY',mathnode(nt,'GREATER_THAN',y,ymin,label+' y min'),mathnode(nt,'LESS_THAN',y,ymax,label+' y max'),label+' y inside'),label+' rectangle inside')
def material_state(n):
 m=b.data.materials[n];bs=m.node_tree.nodes.get('Principled BSDF')
 return {'sha256':mat_sig(m),'art_count':len(A[n]),'protected_count':len(P.get(n,[])),'roughness':value(bs.inputs['Roughness'].default_value),'specular':value(bs.inputs['Specular IOR Level'].default_value),'emission':value(bs.inputs['Emission Strength'].default_value),'base_linked':bs.inputs['Base Color'].is_linked,'nodes':len(m.node_tree.nodes)}
def run(out,proof):
 assert not out.exists() and not proof.exists()
 S.frame_set(0);b.context.view_layer.update()
 assert S.view_settings.view_transform=='Standard' and abs(S.view_settings.exposure+.18)<1e-5
 prior=Path(b.data.filepath);prior_sha=sha(prior);before_view=scene_view();before_geometry=matmesh_structure();protected=canonical();before_states,old_lights=states()
 S.frame_set(0);b.context.view_layer.update()
 edited={}
 def apply(n,fun):
  old=material_state(n);m,nt,bs=art(n);fun(m,nt,bs);new=material_state(n);assert old['protected_count']==new['protected_count']==0 and old['sha256']!=new['sha256'];edited[n]={'before':old,'after':new}
 mats={'Fir green wall plaster':('073B0C',.84,.12),'Mustard wallpaper lower rail':('D39208',.81,.16),
 'Cream joinery':('E4D7C2',.81,.13),'Linen ceiling':('EEE1C9',.86,.12),
 'Restful navy porch door':('142B4D',.75,.18),'Blue sage neighborhood siding':('49847F',.82,.15),
 'Gift wrap Evergreen':('167B23',.71,.15),'Gift wrap Cobalt':('1646B1',.72,.16),
 'Gift wrap Purple':('7F279E',.70,.16),'Gift wrap Copper':('D87A15',.72,.16),
 'Satin ribbon Gold':('DDA42C',.60,.20),'Off-white calendar stock':('E4C39D',.86,.12),
 'Neutral deep ink':('181615',.85,.10),'Warm gold tree star':('DBA124',.56,.24),
 'Rear garden original gray-green privacy wall':('4F7651',.86,.13),
 'Rear garden original capped cedar trim':('485C32',.82,.15),'Rear garden original pale stone pillars':('B4B495',.87,.13),
 'Warm linen sofa texture':('D5C4A6',.90,.13),'Sofa self-bound edge':('B59B77',.82,.15)}
 for n,(h,r,sp)in mats.items():
  if n in A and n not in P:apply(n,lambda m,nt,bs,h=h,r=r,sp=sp:surface(m,bs,nt,h,r,sp))
 def wood(m,nt,bs,colors,label,rough=.68):
  surface(m,bs,nt,colors[1],rough,.18);c,n=grain(nt,label,colors);link(nt,c,bs.inputs['Base Color']);bump(nt,bs,n,label,.07,.010)
 for i,colors in enumerate([('76220A','A83B10','C6571B'),('6D1F08','A1350F','BF4C16'),('802808','B34111','CA5B20'),('75240D','A83B13','C1581B'),('68200A','95330D','B94A17'),('78260B','AA3A12','C5571E')]):
  n='Honey plank series '+str(i)
  if n in A and n not in P:apply(n,lambda m,nt,bs,colors=colors,n=n:wood(m,nt,bs,colors,n,.67))
 apply('Hand dark wood',lambda m,nt,bs:wood(m,nt,bs,('401308','69260C','8E3817'),'table dark stained grain',.69))
 def rug(m,nt,bs):
  surface(m,bs,nt,'151D37',.9,.14)
  pos=node(nt,'ShaderNodeTexCoord','rug actual UV footprint').outputs['Generated'];sep=node(nt,'ShaderNodeSeparateXYZ','rug smaller visible source core');nt.links.new(pos,sep.inputs[0])
  inside=bounded_mask(nt,sep.outputs['X'],sep.outputs['Y'],.13,.87,.58,.98,'source navy rug core')
  wc,wn=grain(nt,'same support outer wood floor',('76220A','A83B10','C6571B'),True,False)
  gp=node(nt,'ShaderNodeNewGeometry','navy fabric world').outputs['Position'];v=vecmul(nt,gp,(8.,12.,7.),'woven source rug fine mapping')
  n=node(nt,'ShaderNodeTexNoise','navy subtle fabric texture');nt.links.new(v,n.inputs['Vector']);n.inputs['Scale'].default_value=3.
  nc=ramp(nt,n.outputs['Fac'],[(.1,'080F29'),(.83,'172247')],'deep navy source woven tone')
  link(nt,mix(nt,inside,wc,nc,'navy core over matched real floor surround'),bs.inputs['Base Color'])
  link(nt,mathnode(nt,'ADD',.67,mathnode(nt,'MULTIPLY',inside,.25,'rug roughness delta'),'source floor/fabric roughness'),bs.inputs['Roughness'])
  bump(nt,bs,mix(nt,inside,wn,n.outputs['Fac'],'wood/fabric micro relief'),'same support wood/fabric',.055,.009)
 apply('Lounge deep midnight rug',rug)
 def porch(m,nt,bs):
  surface(m,bs,nt,'357B2F',.93,.15)
  support=S.objects['Continuous front porch joined structural support'];pts=[support.matrix_world@V(v)for v in support.bound_box]
  x0,x1=min(v.x for v in pts),max(v.x for v in pts);y0,y1=min(v.y for v in pts),max(v.y for v in pts)
  pos=node(nt,'ShaderNodeNewGeometry','actual porch support world coordinates').outputs['Position'];s=node(nt,'ShaderNodeSeparateXYZ','actual porch bounds');nt.links.new(pos,s.inputs[0])
  mask=bounded_mask(nt,s.outputs['X'],s.outputs['Y'],x0,x1,y0,y1,'exact structural porch deck material')
  wc,wn=grain(nt,'porch actual wood landing',('57300F','89501F','B97133'),True,True)
  nv=vecmul(nt,pos,(4.,4.,2.),'outdoor source fine grass')
  n=node(nt,'ShaderNodeTexNoise','mottled genuine source grass');nt.links.new(nv,n.inputs['Vector']);n.inputs['Scale'].default_value=5.;n.inputs['Detail'].default_value=2.5
  gc=ramp(nt,n.outputs['Fac'],[(.12,'214C19'),(.5,'3B842B'),(.83,'65AB42')],'nonflat source grass')
  link(nt,mix(nt,mask,gc,wc,'actual wood landing surrounded by real grass'),bs.inputs['Base Color'])
  link(nt,mathnode(nt,'SUBTRACT',.93,mathnode(nt,'MULTIPLY',mask,.25,'porch wood roughness'),'source grass or wood response'),bs.inputs['Roughness'])
  bump(nt,bs,mix(nt,mask,n.outputs['Fac'],wn,'actual grass/deck relief'),'source grass wood subtle',.075,.014)
 apply('Summer short grass',porch)
 def paper(m,nt,bs):
  select=nt.nodes['Opening festive-original calendar isolation'];green=select.inputs[2].links[0].from_node;red=green.inputs[1].links[0].from_node
  assert red.bl_idname==green.bl_idname=='ShaderNodeMixRGB'
  set_input(nt,red.inputs[1],rgb('B98958'));set_input(nt,red.inputs[2],rgb('A74430'));set_input(nt,green.inputs[2],rgb('396D3D'))
  set_input(nt,bs.inputs['Roughness'],.86);set_input(nt,bs.inputs['Specular IOR Level'],.14);set_input(nt,bs.inputs['Emission Strength'],0.)
 apply('Original warming botanical wrap pattern',paper)
 # Other R29 art emissions were purely decorative style lift; remove where no
 # genuine light source, without changing existing actor/shared material.
 for n in sorted(A):
  if n in P or n in edited or n.startswith('Fairy bulb ') or n=='Warm lit window paper':continue
  m,nt,bs=art(n) if b.data.materials[n].node_tree and b.data.materials[n].node_tree.nodes.get('Principled BSDF') else (None,None,None)
  if bs and not bs.inputs['Emission Strength'].is_linked and 0.<bs.inputs['Emission Strength'].default_value<.15:
   apply(n,lambda m,nt,bs:set_input(nt,bs.inputs['Emission Strength'],0.))
 assert 'Gift wrap Carmine'in P and mat_sig(b.data.materials['Gift wrap Carmine'])==protected['Gift wrap Carmine']
 assert set(edited).isdisjoint(P)
 # Source-motivated per-cut light families. Do not blanket brighten.
 def cue(f,n):
  cut=0 if f<=16 else 1 if f<=36 else 2 if f<=61 else 3 if f<=101 else 4 if f<=133 else 5
  factors=[
   (1.00,.83,.83,.84,.80,.86), # family hook: preserve key readability, remove excess fill
   (.74,.64,.66,.78,.74,.82), # day count source deep wall
   (.82,.67,.74,.80,.77,.87), # wrapped gift / warm key
   (.85,.76,.78,.76,.74,.94), # cool outside porch + warm interior
   (.82,.71,.74,.80,.77,.87), # family gift reaction
   (.49,.44,.44,.61,.61,.75), # date25: remove old AgX compensating wash
  ][cut]
  names=('Family honey ceiling softbox','Family window wash','Family soft reading edge','Porch indirect fill','Neighbor afternoon bounce','Late afternoon broad sun')
  i=names.index(n)
  colors=[(1.,.91,.80),(.89,.94,1.),(1.,.87,.72),(.89,.94,1.),(1.,.96,.88),(1.,.96,.89)]
  if cut==3:colors[0]=(1.,.89,.76);colors[3]=(.87,.93,1.)
  if cut==5:colors[0]=(1.,.91,.81);colors[2]=(1.,.90,.78)
  return factors[i],colors[i]
 for o in S.objects:
  if o.type!='LIGHT':continue
  d=o.data
  if d.animation_data and d.animation_data.action:
   for fc in list(d.animation_data.action.fcurves):
    if fc.data_path in ('energy','color'):d.animation_data.action.fcurves.remove(fc)
  if d.type=='AREA':d.size*=.82 if o.name=='Family honey ceiling softbox' else .88
  if d.type=='SUN':d.angle=.16
  for f in range(164):
   old=old_lights[str(f)][o.name];factor,col=cue(f,o.name);d.energy=old['energy']*factor;d.color=col;d.keyframe_insert('energy',frame=f);d.keyframe_insert('color',frame=f)
  for fc in d.animation_data.action.fcurves:
   if fc.data_path in ('energy','color'):
    for k in fc.keyframe_points:k.interpolation='LINEAR'
 S.view_settings.view_transform='Standard';S.view_settings.look='None';S.view_settings.exposure=-.36;S.view_settings.gamma=1.
 bg=S.world.node_tree.nodes['Background'];bg.inputs['Color'].default_value=(.31,.29,.26,1);bg.inputs['Strength'].default_value=.24
 after_states,new_lights=states()
 S.frame_set(0);b.context.view_layer.update();assert before_states==after_states,('Unexpected source object/role/pose/camera change',[(k,before_states[k]['camera'],after_states[k]['camera'])for k in before_states if before_states[k]!=after_states[k]][:5])
 assert before_geometry==matmesh_structure()and protected==canonical()
 assert len(edited)>20
 # No global actor recolor, rest/UV/material slot geometry change, or output pixels.
 q={'status':'actual current source R30 candidate material/light changes only; no render or independent gate',
 'before_native_sha256':prior_sha,'geometry_structure_sha256':before_geometry,'all164_actor_prop_camera_light_object_transform_material_slot_states_exact':True,'actual_current_source_state_hash':H(before_states),
 'protected_actor_material_signatures':protected,'actual_protected_actor_materials_unchanged':True,'actual_common_shared_red_material_unchanged':True,
 'actual_changed_art_materials':edited,'actual_before_view_world':before_view,'actual_after_view_world':scene_view(),
 'actual_before164_light_data':old_lights,'actual_after164_light_data':new_lights,'explicit_source_light_mood_partitions':[[0,16],[17,36],[37,61],[62,101],[102,133],[134,163]],
 'source_look_intent':'warm textured red-brown real wood/plank grain, rich dark green, true matte paper, natural source shade and distinct porch wood landing; no candy bright or hyperreal',
 'source_surface_reclassification':'oversized existing lounge rug support has smaller navy woven material core and source wood-grain outer surround; actual porch grass overlay over real structural porch receives world-position wood deck mask; no geometry/support moves',
 'future_source_mood':'normal closet334-415 warm cream/wood; flashback416-445 intentionally dark cool violet; outdoor446-463 daylight; globe464-510 intentionally black. Not present/edited here.',
 'proposed_actual_style_witness_ordinals':[0,49,90,148]}
 b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True,relative_remap=False)
 q['current_candidate_native_sha256']=sha(out);proof.write_text(json.dumps(q,indent=2)+'\n')
 print('Actual R30 nonrender owner source style candidate',len(edited),'art-only materials, protected',len(protected),'all164 source state exact',flush=True)
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==2
run(*map(Path,args))
