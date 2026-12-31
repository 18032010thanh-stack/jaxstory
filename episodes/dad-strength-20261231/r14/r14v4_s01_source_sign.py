import os
import bpy as B,math,os,json
from pathlib import Path
from mathutils import Vector as V,Euler
P=Path(os.environ['DAD_ART_ROOT']);s=B.context.scene;sg=B.data.objects['DS.help sign'];D=B.data.objects['DAD | R6'];L=B.data.objects['R14.weak sculpt Left Hand']
# Source g192 board above face, V3 actual lower edge crossed hair. Raise existing rigid board .94 world and lengthen upper
# portion of same real pole by .94; lower grasp remains original. Source label deep saturated red, bold, no face occlusion.
for name in ['DS.help sign face','DS.help sign letters']:B.data.objects[name].location.z+=.94
pole=B.data.objects['DS.help sign pole'];s.frame_set(193);B.context.view_layer.update();h=pole.dimensions.z
# Pole cylinder local longitudinal axis from original source bar. Scale center and move upper end only in parent local Z.
pole.location.z+=.47;pole.scale.z*=(3.95+.94)/3.95
letters=B.data.objects['DS.help sign letters'];m=letters.data.materials[0].copy();m.name='R14V4 source HELP saturated red';q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=(.38,.008,.004,1);q.inputs['Specular IOR Level'].default_value=.03;q.inputs['Roughness'].default_value=.91;letters.data.materials[0]=m
font=Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
if font.exists():letters.data.font=B.data.fonts.load(str(font));letters.data.font.pack()
# Mild source tilt toward body, actual grip stays exact through fall. No new source cut or motion changes outside S01 sign.
centre=sum((v.co for v in L.data.vertices),V((0,0,0)))/len(L.data.vertices);rec=[]
for f in range(168,236):
 s.frame_set(f+1);B.context.view_layer.update();u=max(0,min(1,(f-198)/12));u=u*u*(3-2*u);p=L.matrix_world@centre;r=Euler((-.40*u,math.radians(10*(1-u)),.07*u),'XYZ');sg.rotation_euler=r;sg.location=p-r.to_matrix()@V((0,0,.22));sg.keyframe_insert('location',frame=f+1);sg.keyframe_insert('rotation_euler',frame=f+1);B.context.view_layer.update()
 if f%3==0 or f in [168,197,198,210,235]:rec.append({'ordinal':f,'left_palm_to_pole_local_grip':(p-(sg.matrix_world@V((0,0,.22)))).length})
s.frame_set(193);B.context.preferences.filepaths.save_version=0;B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R14V4_S01.blend'),compress=True,relative_remap=False);(P/'qa/R14V4_S01_help_grip.json').write_text(json.dumps(rec,indent=2))
