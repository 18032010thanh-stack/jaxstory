"""CC0 Mint donor physical mesh with locally authored cloth and missing-eye repair.
No source imagery or geometry from user video. Proportions from actual donor mesh.
"""
import bpy as b,math,sys,json
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from pathlib import Path
D=Path(__file__).resolve().parent
def mat(name,color):
 m=b.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=.92
 return m
def build():
 previous=set(b.data.objects);b.ops.import_scene.gltf(filepath=str(D/'low-poly-teddy-bear.glb'));o=next(x for x in b.context.scene.objects if x not in previous and x.type=='MESH');o.name='PD Teddy Bear | Mint CC0 donor actual plush geometry';S=b.context.scene
 root=b.data.objects.new('PD Teddy Bear | independent true rigid prop',None);S.collection.objects.link(root);o.parent=root
 # Imported UVs and shape retained, low-poly faceting in appearance reduced by
 # welded coincident seam coordinates and smooth shading, not new body mesh.
 b.context.view_layer.objects.active=o;o.select_set(True);b.ops.object.mode_set(mode='EDIT');b.ops.mesh.select_all(action='SELECT');b.ops.mesh.remove_doubles(threshold=.000025);b.ops.object.mode_set(mode='OBJECT')
 for p in o.data.polygons:p.use_smooth=True
 if o.data.has_custom_normals:b.ops.mesh.customdata_custom_splitnormals_clear()
 m=mat('PD teddy authored muted woven tan cloth',(0.25,.17,.11));o.data.materials.clear();o.data.materials.append(m);nt=m.node_tree;tx=nt.nodes.new('ShaderNodeTexImage');im=b.data.images.load(str(D/'PD_teddy_authored_tan_fabric.png'));im.pack();tx.image=im;nt.links.new(tx.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color']);nt.nodes.active=tx
 # Match actual missing-eye cue. Ray to actual donor spot from near front/right,
 # then add a mounted fabric button and physically crossed black thread.
 mesh=o.data;a=[v.co.copy() for v in mesh.vertices];P=[tuple(p.vertices) for p in mesh.polygons];B=BVHTree.FromPolygons(a,P)
 guess=V((.199,-.154,.480));near,no,*_=B.find_nearest(guess);normal=no.normalized()
 # donor face points -Y, near visible eye on +X. Mount directly on surface.
 if normal.dot(V((.8,-1,0)))<0:normal=-normal
 p=near+normal*.012
 b.ops.mesh.primitive_cylinder_add(vertices=40,radius=.085,depth=.024,location=(0,0,0));button=b.context.object;button.name='PD real stitched brown missing-eye disc';button.parent=root;button.location=p;button.rotation_mode='QUATERNION';button.rotation_quaternion=normal.to_track_quat('Z','Y');button.data.materials.append(mat('PD tan button fiber',(.12,.07,.038)))
 bevel=button.modifiers.new('Soft sewn disc edge','BEVEL');bevel.width=.006;bevel.segments=3
 dark=mat('PD actual dark crossed embroidery thread',(.028,.018,.012));u=button.rotation_quaternion@V((1,0,0));v=button.rotation_quaternion@V((0,1,0))
 for i,s in enumerate((-1,1)):
  cu=b.data.curves.new('PD genuine physical X thread','CURVE');cu.dimensions='3D';cu.bevel_depth=.0084;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(4)
  for j,t in enumerate([-.061,-.031,0,.031,.061]):sp.points[j].co=(*(p+normal*(.015+.003*(1-abs(t)/.061))+u*t+v*(s*t)),1)
  co=b.data.objects.new('PD visible stitched X '+str(i),cu);S.collection.objects.link(co);co.parent=root;co.data.materials.append(dark)
 root['source_license']='CC0 https://mint.gg/free-3d-models/low-poly-teddy-bear; locally altered tan cloth, smoothing and physical stitched eye';root['donor_sha256']='5dcdc867b98c1fa3e0c4601580e0dbf25898510eda2f6b2600712bc4a958c40b'
 root['source_eye_mount_geometry']=str(tuple(near));return root,o,button
if __name__=='__main__':
 b.ops.object.select_all(action='SELECT');b.ops.object.delete(use_global=False)
 root,o,button=build();S=b.context.scene
 S.render.engine='BLENDER_WORKBENCH';S.render.resolution_x=640;S.render.resolution_y=640;S.render.resolution_percentage=100;S.display.shading.light='STUDIO';S.display.shading.studiolight_rotate_z=.4;S.display.shading.color_type='TEXTURE';S.display.shading.show_shadows=True;S.display.shading.show_specular_highlight=False;S.display.shading.show_cavity=False;S.display.shading.cavity_type='BOTH';S.display.shading.background_type='WORLD';S.world.color=(.20,.20,.20)
 b.ops.object.camera_add(location=(3.2,-3.4,1.7));camera=b.context.object;camera.rotation_euler=(V((0,0,.05))-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.type='ORTHO';camera.data.ortho_scale=2.6;S.camera=camera
 S.render.filepath=str(D/'PD_Teddy_actual_preview.png');b.ops.render.render(write_still=True);b.ops.file.pack_all();b.ops.wm.save_as_mainfile(filepath=str(D/'PD_Teddy_Credit_Native.blend'),compress=True)
 print('Actual donor',len(o.data.vertices),len(o.data.polygons),'button mount',button.location[:], 'camera',camera.location[:])
