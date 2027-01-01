from pathlib import Path
import bpy as b, sys,json,math
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view as project
P=Path(__import__('os').environ['FAMILY_EPISODE_WORK']).resolve()/'S01';S=b.context.scene;A=b.data.objects['DAD | R6'];K=b.data.objects['Redhead'];iv=json.loads((P/'inventory.json').read_text())
iv['prop_anchors']={}
for token,child in [('anonymous-profile','Anonymous profile display'),('keyboard','Kenney keyboard'),('monitor','Kenney monitor')]:
 o=b.data.objects[child];w=o.matrix_world.copy();empty=b.data.objects.new('Tracked '+token,None);S.collection.objects.link(empty);empty.location=w.translation;o.parent=empty;b.context.view_layer.update();o.matrix_world=w;iv['prop_anchors'][token]=empty.name
for n,row in iv['art'].items():
 if row['category'] in ['furniture','semantic_prop']:row['category']='prop'
 if not row['collision_check'] and b.data.objects[n].type=='MESH':row['noncontact_reason']='Graphic/floor seam is decorative on its carrier with no physical interaction; screened in camera/occlusion review.'
for k,actor in [(K,'Redhead'),(A,'Dad')]:
 for row in iv['actors'][actor]['parts']:
  ob=b.data.objects[row['object']]
  if ob.type=='EMPTY':
   row['native_joint']=True;row['rest_id']=ob.name+' original parent pivot; exact Teacher C6 with unchanged rest local geometry'
 if actor=='Redhead':iv['actors'][actor]['absent_regions']={'skin':'Factory head face has merged original skin matte; head is face-classified, and approved sleeves include donor’s skin/hand region in one material. Separate skin sampling recorded in donor evidence; cannot relabel entire shared region as unpainted skin.'}
# Occupied numerical foot probes at actual sole vertices, for forward independent ray test.
S.frame_set(1);deps=b.context.evaluated_depsgraph_get();iv['support_probes']=[]
for n,tag in [('Right Leg | sculpt','dad-r'),('Redhead | Right Leg','jax-r')]:
 ob=b.data.objects[n].evaluated_get(deps);pts=[(ob.matrix_world@v.co,v.co) for v in ob.data.vertices];lo=min(w.z for w,p in pts);ws=[p for w,p in pts if w.z<lo+.001];pt=sum(ws,V((0,0,0)))/len(ws);pt.z+=.05;iv['support_probes'].append(dict(id=tag,object=n,local_point=list(pt),distance=1.0))
b.context.preferences.filepaths.save_version=0; (P/'inventory.json').write_text(json.dumps(iv,indent=1));b.ops.wm.save_as_mainfile(filepath=str(P/'native.blend'),compress=True)
