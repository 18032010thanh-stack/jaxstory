"""Read the pinned authorized native cast and freeze actual episode role/appearance states. Private ephemeral Blender production preparation only; no renderer or export."""
import bpy as b,sys,json,hashlib,os,re
from pathlib import Path
S=b.context.scene;A=sys.argv[sys.argv.index('--')+1:];D,G=map(lambda s:Path(s).resolve(),A[:2]);idx=json.loads((D/'index.json').read_text());ex=json.loads((Path(__file__).with_name('actors.json')).read_text());wlist=[row[0]for row in ex.values()]
G.mkdir(exist_ok=True,parents=True);s=S
for z in list(s.objects):b.data.objects.remove(z,do_unlink=True)
S.render.engine='CYCLES';S.render.fps=30;S.render.fps_base=1;S.render.resolution_x=720;S.render.resolution_y=1280;S.render.resolution_percentage=100;S.frame_start=S.frame_end=1
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();images={};parts={}
def image(im):
 if im.packed_file is None:im.pack()
 code=hashlib.sha256(bytes(im.packed_file.data)+b'|'+im.colorspace_settings.name.encode()).hexdigest();name='SICKtex/'+code[:32]
 if code not in images:im.name=name;images[code]=im
 return images[code]
def get(n):return image(b.data.images.load(str(D/n),check_existing=True))
states={k:get('Misc-'+str(k)+'.png')for k in (1,98,102,115)};pjs={k:get('mom-rainbow-'+k+'.png')for k in ('torso','leg','arm')}
def switch(t,key,x,y):
 a=t.nodes.new('ShaderNodeAttribute');a.name=key+' property';a.attribute_type='OBJECT';a.attribute_name=key;z=t.nodes.new('ShaderNodeMixRGB');z.name=key+' blend';t.links.new(a.outputs['Fac'],z.inputs[0]);t.links.new(x,z.inputs[1]);t.links.new(y,z.inputs[2]);return z.outputs[0]
def texture(t,base,im,n):
 z=t.nodes.new('ShaderNodeTexImage');z.image=im;z.interpolation=base.interpolation;z.extension=base.extension;z.name=n
 if base.inputs[0].is_linked:t.links.new(base.inputs[0].links[0].from_socket,z.inputs[0])
 return z
def set_face(w,o):
 if not (w in ('Mom','Brother','Grandpa','Redhead')):return
 t=o.active_material.node_tree;base=next(n for n in t.nodes if n.type=='TEX_IMAGE' and n.image);old={k:[l.to_socket for l in base.outputs[k].links]for k in ['Color','Alpha']};cc,aa=base.outputs['Color'],base.outputs['Alpha']
 for k in ({'Redhead':[1,102,115],'Brother':[115],'Mom':[1,98,102],'Grandpa':[102]}[w]):
  z=texture(t,base,states[k],'Authentic expression '+str(k));co,al=z.outputs['Color'],z.outputs['Alpha']
  if w=='Mom' or k==115:
   m=t.nodes.new('ShaderNodeMixRGB');m.name='Original skin '+str(k);m.inputs[1].default_value=tuple(base.image.pixels[:4]);t.links.new(al,m.inputs[0]);t.links.new(co,m.inputs[2]);co=m.outputs[0]
  cc=switch(t,'sick_face_'+str(k),cc,co);aa=switch(t,'sick_face_'+str(k),aa,al)
 for key,link in [('Color',cc),('Alpha',aa)]:
  for to in old[key]:t.links.new(link,to)
def region(w,n,slot):
 if w=='Dad':
  if n=='R6 | Head':return 'face'
  if n.startswith('Pal Hair'):return 'hair'
  if 'Leg' in n or 'stringer' in n:return 'wardrobe'
  if 'Torso' in n or 'Arm' in n or 'Hand' in n:return 'skin'
 if n==w+' | Head':return 'face'
 if any(k in n.lower()for k in ('hair','fringe','moustache','mustache')):return 'hair'
 if slot.material and 'skin' in slot.material.name.lower():return 'skin'
 if n.startswith(w+' | ') or any(k in n.lower() for k in ['topper','slipper','panda']):return 'wardrobe'
 return 'accessory'
for ii,w in enumerate(wlist):
 row=idx[w];p=(D/row['path']).resolve(strict=True);assert sha(p)==row['sha256'] and p.is_relative_to(D)
 with b.data.libraries.load(str(p),link=False) as (have,new):
  if row['collection']:new.collections=[row['collection']]
  else:new.objects=have.objects
 obs=list(new.collections[0].all_objects if row['collection'] else new.objects);col=b.data.collections.new('SICK-CAST/'+w);S.collection.children.link(col);zlist=[];cnt={}
 for o in sorted(obs,key=lambda x:x.name):
  col.objects.link(o);n=o.name;key=n
  if n.split('.')[0] in ('Link','Face'):
   base=n.split('.')[0];cnt[base]=cnt.get(base,0)+1;key=w+'/'+base+'/'+str(cnt[base]);o.name=key
  o['sick_part']=key;o['sick_role']=w;ms=[];rs=[]
  if o.type=='MESH':
   for i,slot in enumerate(o.material_slots):
    rs.append(region(w,n,slot));m=slot.material
    if not m:ms.append(None);continue
    mm=m.copy();mn='SICKmat/'+w+'/'+hashlib.sha256((key+'/'+str(i)).encode()).hexdigest()[:14];mm.name=mn;slot.link='OBJECT';slot.material=mm;assert mm.name==mn;ms.append(mn)
    if mm.use_nodes:
     for nx in mm.node_tree.nodes:
      if nx.type=='TEX_IMAGE' and nx.image:nx.image=image(nx.image)
   if n==w+' | Head':set_face(w,o)
  zlist.append(dict(key=key,name=o.name,source=n,root=n==w or (w=='Dad' and n=='DAD | R6'),joint=n in [w+' '+pn for pn in ('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg')],mats=ms,regions=rs))
 parts[w]=zlist;root=next(S.objects[p['name']]for p in zlist if p['root']);root.location.x+=ii*7
c=b.data.objects.new('Neutral cast camera',b.data.cameras.new('Neutral cast camera'));S.collection.objects.link(c);c.location=(25,-60,5);c.rotation_euler=(1.5,0,0);S.camera=c;s.frame_set(1);b.context.preferences.filepaths.save_version=0
(G/'parts.json').write_text(json.dumps(parts,sort_keys=True,indent=1));b.ops.wm.save_as_mainfile(filepath=str(G/'native.blend'),compress=True)
# Only the acting version receives the original+rainbow switch; neutral witnesses original day garment. No per-scene identity override.
for n,k in [('Torso','torso'),('Right Arm','arm'),('Left Arm','arm'),('Right Leg','leg'),('Left Leg','leg')]:
 z=S.objects['Mom | '+n];t=z.active_material.node_tree;base=next(q for q in t.nodes if q.type=='TEX_IMAGE' and q.image);old=[l.to_socket for l in base.outputs['Color'].links];tx=texture(t,base,pjs[k],'Actual rainbow pajamas');co=switch(t,'sick_pajamas',base.outputs['Color'],tx.outputs['Color'])
 for to in old:t.links.new(co,to)
b.ops.wm.save_as_mainfile(filepath=str(G/'acting-bank.blend'),compress=True)
