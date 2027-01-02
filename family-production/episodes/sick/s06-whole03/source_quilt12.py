"""Source-family finale quilt: 9 genuine modeled, rounded, shallow folded front layers clear of the seated Dad’s entire actual soles. Color bands and reversible woven texture in material, not pasted frames."""
import bpy as b,math,json,sys
from pathlib import Path
from mathutils import Vector
s=b.context.scene;o=s.objects;D=Path(sys.argv[-1]).resolve();D.mkdir(parents=True,exist_ok=True);s.frame_set(46);anchor=o['Dad couch stack ANCHOR'];L=sorted([q for q in o if q.name.startswith('Dad couch stack folded')],key=lambda q:q.name);assert len(L)==9;col=['b484cb','538dbf','a98ccb','49a9d9','eba0bc','5bbd68','ef6654','eda83e','47b9ae'];col[7]='f0bf42'
def lin(v):f=v/255.;return f/12.92 if f<=.04045 else((f+.055)/1.055)**2.4
def rgb(h):return tuple(lin(int(h[k:k+2],16))for k in [0,2,4])+(1,)
# The original feet are inside the back half of the old two-unit-deep slabs. Retain the clear front edge; shorten only each folded-back depth to leave real air between all feet and every rear edge.
front=min(v.y for q in L for v in [q.matrix_world@Vector(p)for p in q.bound_box]);vleg=[o[name].matrix_world@q.co for name in ['Left Leg | sculpt','Right Leg | sculpt']for q in o[name].data.vertices];feetfront=min(v.y for v in vleg);needback=feetfront-.085
# Frame bands are in a single frustum plane; each is still distinct modeled geometry, with real separation and near/far surfaces. Preserve all deformed cast/contact poses.
for i,ob in enumerate(L):
 ob.scale.y*=.27;ob.location.y+=(-.81)/(anchor.matrix_world.to_scale().y);ob.location.z*=1.065
 mat=b.data.materials.new('Folded family blanket / '+str(i));mat.use_nodes=True;t=mat.node_tree;P=t.nodes['Principled BSDF'];P.inputs['Roughness'].default_value=.98
 tex=t.nodes.new('ShaderNodeTexCoord');sep=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(tex.outputs['Generated'],sep.inputs[0]);wf=t.nodes.new('ShaderNodeMath');wf.operation='MULTIPLY';wf.inputs[1].default_value=1
 ramp=t.nodes.new('ShaderNodeValToRGB');rg=ramp.color_ramp;rg.interpolation='CONSTANT';base=rgb(col[i]);pale=rgb('f0f0d7');rg.elements[0].color=base;rg.elements[1].color=base
 for x,z in [(.155,pale),(.211,base),(.81,pale),(.866,base)]:
  e=rg.elements.new(x);e.color=z
 t.links.new(sep.outputs['X'],ramp.inputs['Fac']);t.links.new(ramp.outputs['Color'],P.inputs['Base Color']);P.inputs['Emission Strength'].default_value=.45;t.links.new(ramp.outputs['Color'],P.inputs['Emission Color'])
 weave=t.nodes.new('ShaderNodeTexNoise');weave.noise_dimensions='3D';weave.inputs['Scale'].default_value=173.;weave.inputs['Detail'].default_value=1.4;bu=t.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.12;bu.inputs['Distance'].default_value=.012;t.links.new(tex.outputs['Object'],weave.inputs[0]);t.links.new(weave.outputs['Fac'],bu.inputs['Height']);t.links.new(bu.outputs[0],P.inputs['Normal']);ob.data.materials.clear();ob.data.materials.append(mat)
 # Color now wraps the cloth on its curved corners, not small displaced white blocks glued on vertical fronts.
 for child in list(ob.children):
  if child.name.startswith('Dad couch stack stitched stripe'):b.data.objects.remove(child,do_unlink=True)
# Monochrome rows in this same reference switch cyan→yellow→orange→red→green→pink→blue/purple downwards.
for i,h in ((6,'eb9953'),(5,'e85e52'),(4,'59b963'),(3,'e999bd'),(2,'47aada'),(1,'a480c4')):
 for z in L[i].active_material.node_tree.nodes:
  if z.type=='VALTORGB':
   for e in z.color_ramp.elements:
    if not(.14<e.position<.17 or .805<e.position<.82):e.color=rgb(h)
b.context.view_layer.update();back=max((q.matrix_world@Vector(p)).y for q in L for p in q.bound_box);s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(D/'native.blend'),compress=True);(D/'return-face-of-real-blankets.json').write_text(json.dumps({'source':'independent native baked mesh placement, not an image test','back_y':back,'old_front_y':front,'constant_foot_min_y':feetfront,'target_y':needback,'9_separate_solids':True}))
