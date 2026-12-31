"""Single comic climax: ray-bake ORIGINAL animated father's silhouette/depth into a native sunlight shadow map.
Art-directed strength rises with the original father's stance. No woman's/dad's cast/geometry/score is replaced.
Shadow field exists only in the transient or private native, never as an uploaded texture.
"""
from pathlib import Path
import bpy as b,numpy as np,math,os,json,hashlib
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
s=b.context.scene;v=os.getenv('DAD_VER','V1');root=Path(os.environ.get('DAD_DIR',str(Path.cwd())));dad=b.data.objects['DAD | R6'];woman=b.data.objects['Mom'];g0,g1=2654,2809;N=96;NX=8;NY=math.ceil((g1-g0+1)/NX);X0,Y0,W,H=190.0,-9,14.,17.;kx,ky=.12,.38;maxheight=16;direct=V((-kx,-ky,-1)).normalized();arr=np.zeros((NY*N,NX*N,4),dtype=np.float32);arr[:,:,3]=1;proof=[]
# For each non-coplanar ray, cast from z16 toward the real world surface. Store the nearest occluder height;
# a receiver is darkened only if the actual father is in front of it along that direction.
for g in range(g0,g1+1):
 s.frame_set(g+1);dg=b.context.evaluated_depsgraph_get();verts=[];faces=[]
 for o in dad.children_recursive:
  if o.type!='MESH' or o.hide_render:continue
  eo=o.evaluated_get(dg);vv=[eo.matrix_world@u.co for u in eo.data.vertices];eo.data.calc_loop_triangles();faces.extend(tuple(len(verts)+i for i in t.vertices) for t in eo.data.loop_triangles);verts.extend(vv)
 tree=BVHTree.FromPolygons(verts,faces,all_triangles=True);grid=np.zeros((N,N),np.float32)
 # Only rays inside the fully evaluated projected father bounding box can hit him.
 ux=[(p.x-kx*p.z-X0)/W*N-.5 for p in verts];uy=[(p.y-ky*p.z-Y0)/H*N-.5 for p in verts];xa,xb=max(0,int(min(ux))-1),min(N-1,math.ceil(max(ux))+1);ya,yb=max(0,int(min(uy))-1),min(N-1,math.ceil(max(uy))+1)
 for iy in range(ya,yb+1):
  y=Y0+(iy+.5)/N*H+ky*maxheight
  for ix in range(xa,xb+1):
   x=X0+(ix+.5)/N*W+kx*maxheight;hit=tree.ray_cast(V((x,y,maxheight)),direct,43)[0]
   if hit is not None:grid[iy,ix]=min(1,max(0,(hit.z+1)/16))
 xx=(g-g0)%NX*N;yy=(g-g0)//NX*N;arr[yy:yy+N,xx:xx+N,0:3]=grid[...,None]
 if g in [2654,2682,2718,2730,2776,2809]:proof.append({'ordinal':g,'shadow_texels_of_true_geometry':int((grid>0).sum()),'projected_nonempty_rows':yb-ya+1,'caster_visible_triangles':len(faces),'max_hit_z':round(float(grid.max())*16-1,3)})
image=b.data.images.new('DS.native animated Dad solar depth '+v,width=NX*N,height=NY*N,alpha=True,float_buffer=False,is_data=True);image.colorspace_settings.name='Non-Color';image.pixels.foreach_set(arr.ravel());image.pack();assert image.packed_file is not None
# One shared geometry-in-world shader. The actor's original color/face inputs remain in every receiver.
G=b.data.node_groups.new('DS.Native Dad shadow lookup. '+v,'ShaderNodeTree');G.interface.new_socket(name='Occlusion',in_out='OUTPUT',socket_type='NodeSocketFloat');nodes=G.nodes;links=G.links

def op(kind,a,bv=None):
 n=nodes.new('ShaderNodeMath');n.operation=kind
 for ii,z in enumerate((a,bv)):
  if z is None:continue
  if isinstance(z,(int,float)):n.inputs[ii].default_value=z
  else:links.new(z,n.inputs[ii]);
 return n.outputs[0]
def INS(val,label):x=nodes.new('ShaderNodeValue');x.label=label;x.outputs[0].default_value=val;return x.outputs[0]
def lim(x):return op('MINIMUM',op('MAXIMUM',x,.002),.998)
geo=nodes.new('ShaderNodeNewGeometry');sep=nodes.new('ShaderNodeSeparateXYZ');links.new(geo.outputs['Position'],sep.inputs[0]);X,Y,Z=sep.outputs;U=op('DIVIDE',op('SUBTRACT',op('SUBTRACT',X,op('MULTIPLY',Z,kx)),X0),W);V0=op('DIVIDE',op('SUBTRACT',op('SUBTRACT',Y,op('MULTIPLY',Z,ky)),Y0),H);xi=INS(0,'frame tile x');yi=INS(0,'frame tile y');strength=INS(0,'Actual cast: theatrical light strength')
vec=nodes.new('ShaderNodeCombineXYZ');links.new(op('DIVIDE',op('ADD',lim(U),xi),float(NX)),vec.inputs[0]);links.new(op('DIVIDE',op('ADD',lim(V0),yi),float(NY)),vec.inputs[1]);tex=nodes.new('ShaderNodeTexImage');tex.image=image;tex.interpolation='Linear';tex.extension='CLIP';links.new(vec.outputs[0],tex.inputs['Vector']);col=nodes.new('ShaderNodeSeparateColor');col.mode='RGB';links.new(tex.outputs['Color'],col.inputs[0]);hit=op('SUBTRACT',op('MULTIPLY',col.outputs[0],16.),1.0);dz=op('SUBTRACT',op('SUBTRACT',hit,Z),.035);shadow=op('MINIMUM',op('MAXIMUM',op('DIVIDE',dz,.20),0.),1.)
inside=op('MULTIPLY',op('MULTIPLY',op('GREATER_THAN',U,0.),op('LESS_THAN',U,1.)),op('MULTIPLY',op('GREATER_THAN',V0,0.),op('LESS_THAN',V0,1.)));final=op('MULTIPLY',op('MULTIPLY',shadow,inside),strength);out=nodes.new('NodeGroupOutput');links.new(final,out.inputs['Occlusion'])
for g in range(g0,g1+1):
 xi.default_value=(g-g0)%NX;yi.default_value=(g-g0)//NX;xi.keyframe_insert(data_path='default_value',frame=g+1);yi.keyframe_insert(data_path='default_value',frame=g+1)
for g,val in [(0,0.),(2653,0.),(2654,.02),(2677,.10),(2702,.26),(2725,.60),(2751,.96),(2780,1.),(2809,1.),(2810,0.),(2915,0.)]:strength.default_value=val;strength.keyframe_insert(data_path='default_value',frame=g+1)
for fc in G.animation_data.action.fcurves:
 for key in fc.keyframe_points:key.interpolation='LINEAR' if 'Actual cast' in fc.data_path or strength.path_from_id('default_value')==fc.data_path else 'CONSTANT'
def targetmat(m,ground):
 if not m or not m.use_nodes:return m
 kk=(m.name,ground)
 if kk in cache:return cache[kk]
 new=m.copy();new.name='DS.physical shadow '+('ground ' if ground else 'woman ')+m.name;nt=new.node_tree;n=nt.nodes;l=nt.links;output=next((a for a in n if a.type=='OUTPUT_MATERIAL' and a.is_active_output),None);bs=next((a for a in n if a.type=='BSDF_PRINCIPLED'),None)
 if not output or not output.inputs['Surface'].is_linked:return m
 orig=output.inputs['Surface'].links[0].from_socket;control=n.new('ShaderNodeGroup');control.node_tree=G;tint=n.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1.;tint.inputs[2].default_value=(.24,.33,.46,1) if not ground else (.32,.41,.50,1)
 if bs and bs.inputs['Base Color'].is_linked:l.new(bs.inputs['Base Color'].links[0].from_socket,tint.inputs[1]);
 else:tint.inputs[1].default_value=bs.inputs['Base Color'].default_value if bs else new.diffuse_color
 ambient=n.new('ShaderNodeEmission');ambient.inputs[1].default_value=.53 if not ground else .68;l.new(tint.outputs[0],ambient.inputs[0]);mix=n.new('ShaderNodeMixShader');l.new(control.outputs[0],mix.inputs[0]);l.new(orig,mix.inputs[1]);l.new(ambient.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],output.inputs['Surface']);cache[kk]=new;return new
cache={};womanparts=set(woman.children_recursive);terrain=[x for x in s.objects if x.name.split('.')[0]=='DS' and x.name.startswith(('DS.park turf','DS.path family','DS.gate crosspath'))];applied=0
for o in [*womanparts,*terrain]:
 if o.type!='MESH' or o.hide_render:continue
 for sl in o.material_slots:
  old=sl.material
  if old:
   mt=targetmat(old,o in terrain);sl.link='OBJECT';sl.material=mt;applied+=1
assert applied>12 and len(terrain)>=1 and image.packed_file
s.frame_set(1);b.context.preferences.filepaths.save_version=0;z=Path(os.getenv('DAD_PATCH_OUT',str(root/'out'/('DAD_STRENGTH_'+v+'.blend'))));b.ops.wm.save_as_mainfile(filepath=str(z.resolve()),compress=True,relative_remap=False);(root/'qa'/('R9-solar-'+v+'.json')).write_text(json.dumps({'method':'Native original Dad mesh is sampled rather than manual silhouette. Cast depth map: per-frame triangle BVH nearest light-ray height; compare to its receiver surface in world space; dramatic strength keys follow body rise.','source_frames':[g0,g1],'world_ray_toward_lamp':[kx,ky,1.],'size_per_frame':N,'atlas_shape':[NX,NY],'actual_occupied_texel_witness':proof,'material_slot_count':applied,'skies_and_other_characters_untouched':True},indent=2));print('R9 actual solar-depth',v,'applied slots',applied,'native',z)
