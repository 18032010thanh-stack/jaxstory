"""Read-only actual preserved native object states all164. New hinge/leaf, right arm source scope permitted by separate comparator."""
import bpy as b,sys,json,hashlib
from pathlib import Path
S=b.context.scene;O=S.objects;assert S.frame_start==0 and S.frame_end>=163
def H(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def mat(m):return [[round(x,8)for x in r]for r in m]
names=sorted(o.name for o in O);frames={}
for f in range(164):
 S.frame_set(f);b.context.view_layer.update();d=b.context.evaluated_depsgraph_get();q={}
 for n in names:
  o=O[n];e=o.evaluated_get(d);p={'matrix':mat(e.matrix_world),'hide':e.hide_render,'type':o.type,'data':o.data.name_full if o.data else None,'mats':[x.material.name_full if x.material else None for x in e.material_slots]}
  if o.type=='ARMATURE':p['pose']={x.name:mat(x.matrix)for x in e.pose.bones}
  if o.type=='LIGHT':p['light']=[e.data.energy,*e.data.color]
  if o.type=='CAMERA':p['camera']=[e.data.lens,e.data.clip_start,e.data.clip_end]
  if o.get('current_misc_id')is not None:p['misc']=e.get('current_misc_id',o.get('current_misc_id'))
  q[n]=H(p)
 frames[str(f)]={'camera':S.camera.name,'objects':q}
Path(sys.argv[-1]).write_text(json.dumps({'native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'objects':names,'frames':frames},separators=(',',':'))+'\n')
