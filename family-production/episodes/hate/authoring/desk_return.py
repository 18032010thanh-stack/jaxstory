"""Source-projected desk corner: a real supported polygonal return beside Dad, with same oak top level, contiguous physical join and keyboard.
No image baked into scene; the actual source camera looks over this right hand work surface."""
from pathlib import Path
import bpy as b,numpy as np,json,math,hashlib
from mathutils import Vector as V
p=Path(__import__('os').environ['FAMILY_EPISODE_WORK']).resolve();ds=p/'S01';s=b.context.scene;iv=json.loads((ds/'inventory.json').read_bytes());s.frame_set(1);dg=b.context.evaluated_depsgraph_get();desk=s.objects['Desk actual desktop'];d=desk.evaluated_get(dg);vv=np.array([tuple(d.matrix_world@V(x))for x in d.bound_box]);north=vv[:,1].max();east=vv[:,0].max();top=vv[:,2].max();bottom=vv[:,2].min();assert abs(north+2.81)<.1 and abs(top-3.55)<.05,(vv.min(0),vv.max(0))
# Return bevels away from the performer's right-hand sweep. There's no hand/desk intersection potential in X once y reaches hip/arm area.
poly=[(2.88,north),(6.38,1.31),(7.43,.91),(east,.22),(east,north)]
def make(n,coords,faces,mat,role='workdesk'):
 me=b.data.meshes.new(n);me.from_pydata(coords,[],faces);me.update();ob=b.data.objects.new(n,me);s.collection.objects.link(ob);me.materials.append(mat);iv['art'][n]={'asset_id':role,'category':'prop','collision_check':True};return ob
q=[(x,y,z)for z in [bottom,top]for x,y in poly];m=len(poly);pr=make('Joinery right hand writing return',q,[list(range(m)),list(range(2*m-1,m-1,-1))]+[(i,(i+1)%m,(i+1)%m+m,i+m)for i in range(m)],desk.active_material);be=pr.modifiers.new('Oak return soft edges','BEVEL');be.width=.045;be.segments=3
for idx,(x,y)in enumerate([(6.51,1.04),(east-.19,.03)]):
 sx=.23;sy=.23;q=[(x+i*sx/2,y+j*sy/2,bottom*(1+k)/2)for k in [-1,1]for j in [-1,1]for i in [-1,1]];o=make('Return support on oak '+str(idx+1),q,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],s.objects['Desk support'].active_material)
(ds/'inventory.json').write_text(json.dumps(iv,indent=1,ensure_ascii=False));b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(ds/'native.blend'),compress=True,relative_remap=False);print('Return plan intersection',poly,'height',top,'source actual OBJ SHA',hashlib.sha256((ds/'native.blend').read_bytes()).hexdigest())
