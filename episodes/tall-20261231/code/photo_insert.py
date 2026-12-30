# Render the diegetic photograph from this animated world (never from the reference file).
import bpy as b,os
from pathlib import Path
from mathutils import Vector as V
from common_render import *
def phone_proof(phone,person,bus,when,until):
 s=S;was_cam=s.camera;eng=s.render.engine;w=s.render.resolution_x;h=s.render.resolution_y;pct=s.render.resolution_percentage;sg=s.cycles.samples
 s.frame_set(198);b.context.view_layer.update()
 px=phone.matrix_world.translation; boot=person['j']['Right Leg'].matrix_world@V((.40,-.48,-1.49))
 aim=boot+V((.77,-.16,1.39));eye=px+V((.45,.77,.19));ca=camera('Episode-memory snapshot',aim,eye-aim,23)
 saved_markers=[(m,m.camera) for m in s.timeline_markers];
 for m,c in saved_markers:m.camera=ca
 s.camera=ca;s.render.resolution_x=400;s.render.resolution_y=530;s.render.resolution_percentage=100;s.render.engine='CYCLES';s.cycles.samples=6;s.cycles.use_denoising=False
 fn=P/'native'/('personal-camera-snapshot-v'+str(VER)+'.png');s.render.filepath=str(fn);b.ops.render.render(write_still=True)
 for m,c in saved_markers:m.camera=c
 s.render.engine=eng;s.cycles.samples=sg;s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=pct;s.camera=was_cam
 im=b.data.images.load(str(fn));im.pack();ma=b.data.materials.new('Self-shot giant ankle photo: local camera roll');ma.use_nodes=True;nt=ma.node_tree;tex=nt.nodes.new('ShaderNodeTexImage');tex.image=im;nt.nodes.active=tex
 bs=nt.nodes['Principled BSDF'];nt.links.new(tex.outputs['Color'],bs.inputs['Base Color']);nt.links.new(tex.outputs['Color'],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=.63;bs.inputs['Roughness'].default_value=.9
 vs=[(.278,.103,-.329),(-.278,.103,-.329),(-.278,.103,.44),(.278,.103,.44)]
 me=geom('One photograph fills phone glass',vs,[(0,1,2,3)],ma);uv=me.uv_layers.new()
 for i,coord in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[i].uv=coord
 o=obj('Photo of ONE actual leg / original episode render',me,(0,0,0),phone)
 # View is physically tied to the viewer side of the existing real handset.
 co=camera('Camera roll: why the family did not fit',(0,0,0),(0,1.63,.03),42);co.parent=phone;co.location=(.025,1.69,.036);co.rotation_euler=(V((0,0,.028))-co.location).to_track_quat('-Z','Y').to_euler()
 fr=round(when*60)+1;mk=next((m for m in s.timeline_markers if m.frame==fr),None)
 if mk is None:mk=s.timeline_markers.new('Snapshot / one leg, not the entire family',frame=fr)
 mk.camera=co
 # Readable shutter blink/scanning corners; short physical screen UI only, never full-screen flash.
 fg=mat('fdf4c9');flash=obj('Shutter caught',geom('Shutter exposed',[(x,.112,z) for x,y,z in vs],[(0,1,2,3)],fg),(0,0,0),phone);scl(flash,0,(0,0,0),'CONSTANT');scl(flash,when+.14,(1,1,1),'CONSTANT');scl(flash,when+.18,(0,0,0),'CONSTANT')
 # A real-world arrow and a stylized yellow SCHOOL-SERVICE bus icon stand behind Mom, on the actual verge.
