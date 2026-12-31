import bpy as b,json
def controls(S,anim):
 ret={}
 for w in ['Mom','Redhead','Grandpa']:
  o=S.objects[w+' | Head'];m=o.active_material;tree=m.node_tree;N=tree.nodes;L=tree.links
  base=next(n for n in N if n.type=='TEX_IMAGE' and n.image)
  dest={k:[l.to_socket for l in base.outputs[k].links] for k in ('Color','Alpha')}
  vsrc=base.inputs['Vector'].links[0].from_socket if base.inputs['Vector'].is_linked else None
  result=[base.outputs['Color'],base.outputs['Alpha']];active=[]
  for id,label in ([(1,'ordinary'),(102,'bell')] if w=='Redhead' else [(102,'bell')]):
   if w=='Redhead':im=b.data.images['Redhead Misc '+str(id)]
   else:im=b.data.images['Family Misc '+str(id)]
   tx=N.new('ShaderNodeTexImage');tx.name=w+' canonical reaction '+str(id);tx.image=im;tx.extension=base.extension;tx.interpolation=base.interpolation
   if vsrc:L.new(vsrc,tx.inputs['Vector'])
   col=tx.outputs['Color'];alpha=tx.outputs['Alpha']
   if w=='Mom':
    matte=N.new('ShaderNodeMixRGB');matte.name=w+' original matched skin: canonical face alpha';matte.inputs[1].default_value=tuple(base.image.pixels[:4]);L.new(tx.outputs['Alpha'],matte.inputs[0]);L.new(col,matte.inputs[2]);col=matte.outputs[0]
   for i,alt in enumerate([col,alpha]):
    blend=N.new('ShaderNodeMixRGB');blend.name=w+' '+label+' '+['color','alpha'][i];L.new(result[i],blend.inputs[1]);L.new(alt,blend.inputs[2]);result[i]=blend.outputs[0]
    schedule=([(1,0),(71,1),(78,0)] if label=='ordinary' else [(1,0),(78,1)])
    blend.inputs[0].default_value=0.
    if anim:
     for f,v in schedule:blend.inputs[0].default_value=v;blend.inputs[0].keyframe_insert(data_path='default_value',frame=f)
    active.append(blend.inputs[0])
  for i,name in enumerate(['Color','Alpha']):
   for tgt in dest[name]:L.new(result[i],tgt)
  if anim and tree.animation_data:
   for c in tree.animation_data.action.fcurves:
    for kp in c.keyframe_points:kp.interpolation='CONSTANT'
  ret[w]=[n.name for n in N if n.type=='TEX_IMAGE']
 S.frame_set(1)
 return ret
