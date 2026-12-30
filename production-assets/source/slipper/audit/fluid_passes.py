"""Native Blender Workbench physical water plate rendering.
All actual geometry rendered at same camera; mask raster is depth-occluded
by actual solids and actors ABOVE liquid. No source video pixels."""
from pathlib import Path
def fluid_passes(b,S,water,out,f):
 out=Path(out);base=out/'fluid_base';opaque=out/'fluid_opaque';masks=out/'fluid_mask'
 for d in (base,opaque,masks):d.mkdir(exist_ok=True,parents=True)
 shade=S.display.shading
 def save(d):
  S.render.filepath=str(d/f'f{f:05d}.png');b.context.view_layer.update();b.ops.render.render(write_still=True)
 # actual visible archive including legs under actual z=2 water surface
 water.hide_render=True;water.hide_viewport=True;save(base)
 water.hide_render=False;water.hide_viewport=False;save(opaque)
 props=('color_type','light','show_shadows','show_cavity','show_specular_highlight','show_object_outline','background_type')
 old={k:getattr(shade,k) for k in props if hasattr(shade,k)};colors={o:tuple(o.color) for o in S.objects if o.type=='MESH'};wc=tuple(S.world.color);film=S.render.film_transparent
 try:
  shade.color_type='OBJECT';shade.light='FLAT'
  for k in ('show_shadows','show_cavity','show_specular_highlight','show_object_outline'):
   if hasattr(shade,k):setattr(shade,k,False)
  shade.background_type='WORLD';S.world.color=(0,0,0);S.render.film_transparent=False
  for o in colors:o.color=(1,1,1,1) if o==water else (0,0,0,1)
  save(masks)
 finally:
  for k,v in old.items():setattr(shade,k,v)
  for o,v in colors.items():o.color=v
  S.world.color=wc;S.render.film_transparent=film;b.context.view_layer.update()
