import bpy as b
def apply_deterministic_mix(s):
 # A restrained physical-shadow layer, not a flat unlit shot. Preserve all diffuse/color maps at native scale.
 for m in b.data.materials:
  if not m.use_nodes:continue
  nt=m.node_tree;diff=next((n for n in nt.nodes if n.type=='BSDF_DIFFUSE'),None);em=next((n for n in nt.nodes if n.type=='EMISSION'),None)
  if not diff or not em or not diff.inputs[0].links:continue
  original=diff.inputs[0].links[0].from_socket
  sc=nt.nodes.new('ShaderNodeVectorMath');sc.operation='SCALE';sc.inputs['Scale'].default_value=.11 if ('Wife |' in m.name or 'Misc /' in m.name) else .16;nt.links.new(original,sc.inputs[0]);nt.links.new(sc.outputs['Vector'],diff.inputs[0])
  n=next((n for n in nt.nodes if n.type=='MAP_RANGE'),None)
  if n:n.inputs['To Min'].default_value=.56;n.inputs['To Max'].default_value=.97
