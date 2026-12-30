# Render the diegetic photograph from this animated world (never from the reference file).
import bpy as b,os
from pathlib import Path
from mathutils import Vector as V
from common_render import *
def phone_proof(phone,person,bus,when,until):
 s=S;was_cam=s.camera;eng=s.render.engine;w=s.render.resolution_x;h=s.render.resolution_y;pct=s.render.resolution_percentage;sg=s.cycles.samples
 s.frame_set(198);b.context.view_layer.update()
 px=phone.matrix_world.translation; boot=person['j']['Right Leg'].matrix_world@V((.40,-.48,-1.49))
 leg=next(o for o in person['root'].children_recursive if o.name.endswith(' | Right Leg'));bb=[leg.matrix_world@V(q) for q in leg.bound_box];aim=V((leg.matrix_world.translation.x+.76,min(v.y for v in bb)+1.35,min(v.z for v in bb)+2.27));eye=px+V((.08,-1.22,.15));ca=camera('Episode-memory snapshot',aim,eye-aim,15)
 saved_markers=[(m,m.camera) for m in s.timeline_markers];
 for m,c in saved_markers:m.camera=ca
 s.camera=ca;s.render.resolution_x=400;s.render.resolution_y=530;s.render.resolution_percentage=100;s.render.engine='CYCLES';s.cycles.samples=6;s.cycles.use_denoising=False
 fn=P/'native'/('personal-camera-snapshot-v'+str(VER)+'.png');s.render.filepath=str(fn)
 # The physical camera operator is always BEHIND the phone lens. Suppress the operator for the single optical plate so her near-clipping hair/hand cannot cover the camera view.
 hold=[(o,o.hide_render) for o in actors['Mom']['base'].children_recursive if o.type=='MESH']
 for o,was in hold:o.hide_render=True
 b.ops.render.render(write_still=True)
 import numpy as np
 chk=b.data.images.load(str(fn));pix=np.empty(len(chk.pixels),np.float32);chk.pixels.foreach_get(pix);contrast=float(np.percentile(pix.reshape(-1,4)[::41,:3],95)-np.percentile(pix.reshape(-1,4)[::41,:3],10));b.data.images.remove(chk)
 if contrast<.10:
  # Real capture from just ahead of the phone body instead of inside near-plane geometry.
  aim=boot+V((.77,-.16,1.39));eye=px+V((.45,.77,.19));ca.location=eye;ca.rotation_euler=(aim-eye).to_track_quat('-Z','Y').to_euler();ca.data.lens=23;b.ops.render.render(write_still=True)
 for o,was in hold:o.hide_render=was
 for m,c in saved_markers:m.camera=c
 s.render.engine=eng;s.cycles.samples=sg;s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=pct;s.camera=was_cam
 im=b.data.images.load(str(fn));im.pack();ma=b.data.materials.new('Self-shot giant ankle photo: local camera roll');ma.use_nodes=True;nt=ma.node_tree;tex=nt.nodes.new('ShaderNodeTexImage');tex.image=im;nt.nodes.active=tex
 bs=nt.nodes['Principled BSDF'];nt.links.new(tex.outputs['Color'],bs.inputs['Base Color']);nt.links.new(tex.outputs['Color'],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=.63;bs.inputs['Roughness'].default_value=.9
 vs=[(.278,.103,-.329),(-.278,.103,-.329),(-.278,.103,.44),(.278,.103,.44)]
 me=geom('One photograph fills phone glass',vs,[(0,1,2,3)],ma);uv=me.uv_layers.new()
 for i,coord in enumerate([(.23,0),(.995,0),(.995,1),(.23,1)]):uv.data[i].uv=coord
 o=obj('Photo of ONE actual leg / original episode render',me,(0,0,0),phone)
 # View is physically tied to the viewer side of the existing real handset.
 # Matched isolated insert of the actual phone display. Seen along the glass normal, with no sleeve over it.
 plate=emp('Editorial camera roll macro stage',(183,-131,58));cube('Handset charcoal shell',(0,0,0),(.69,.09,1.11),'18202a',plate,.043);cube('Gold case edge',(0,.045,0),(.67,.015,1.09),'daa24a',plate,.035);cube('Macro glass inset',(0,.067,0),(.63,.025,1.045),'151c28',plate,.027);obj('The same phone photograph',me,(0,0,0),plate);cyl('Macro shutter at the foot of image',(0,.110,-.436),.055,.016,'ede5d0',plate,24,(90,0,0))
 co=camera('Camera roll: why the family did not fit',(0,0,0),(0,1.63,.03),42);co.parent=plate;co.location=(.008,1.75,.03);co.rotation_euler=(V((0,0,.028))-co.location).to_track_quat('-Z','Y').to_euler()
 fr=round(when*60)+1;mk=next((m for m in s.timeline_markers if m.frame==fr),None)
 if mk is None:mk=s.timeline_markers.new('Snapshot / one leg, not the entire family',frame=fr)
 mk.camera=co
 # Readable shutter blink/scanning corners; short physical screen UI only, never full-screen flash.
 fg=mat('fdf4c9');flash=obj('Shutter caught',geom('Shutter exposed',[(x,.112,z) for x,y,z in vs],[(0,1,2,3)],fg),(0,0,0),plate);scl(flash,0,(0,0,0),'CONSTANT');scl(flash,when+.14,(1,1,1),'CONSTANT');scl(flash,when+.18,(0,0,0),'CONSTANT')
 # A real-world arrow and a stylized yellow SCHOOL-SERVICE bus icon stand behind Mom, on the actual verge.
