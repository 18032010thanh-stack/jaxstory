"""Non-render reopen audit; real projected anchor and contact geometry."""
import bpy as b, json, sys, math
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector as V
from pathlib import Path
scene=b.context.scene
dest=Path(sys.argv[sys.argv.index('--')+1])
assert (scene.render.resolution_x,scene.render.resolution_y,scene.render.fps,scene.frame_start,scene.frame_end)==(1080,1920,30,1,1386)
marks=sorted((m.frame,m.camera) for m in scene.timeline_markers if m.camera)
def f(t):return min(1386,max(1,round(t*30)+1))
def sample(t,name,objs):
 scene.frame_set(f(t));b.context.view_layer.update();dg=b.context.evaluated_depsgraph_get()
 cam=max((a for a in marks if a[0]<=f(t)),key=lambda a:a[0])[1]
 result={'name':name,'t':t,'frame':f(t),'camera':cam.name,'objects':{}}
 for label,p in objs.items():
  x=b.data.objects[p[0]].evaluated_get(dg);pts=[x.matrix_world@V(q) for q in x.bound_box] if x.type=='MESH' else [x.matrix_world@V(p[1])]
  uv=[world_to_camera_view(scene,cam,z) for z in pts]
  result['objects'][label]={'xyz':[round(float(y),4) for y in sum(pts,V())/len(pts)],'uv_bounds':[round(float(a),4) for a in (min(z.x for z in uv),min(z.y for z in uv),max(z.x for z in uv),max(z.y for z in uv))],'z_bounds':[round(min(z.z for z in pts),4),round(max(z.z for z in pts),4)]}
 return result
empty=(0,0,0)
def obj(s):return(s,empty)
def anchors(t,n,*strings): return sample(t,n,{s:obj(s) for s in strings})
bab='BabySister | Head';red='Redhead | Head';dad='R6 | Head';toy='TOY | bubble coupe root';truck='Karen pickup';driver='KarenDriver | Head';bay='PARK | original stall center'
first_cart='Cart 001  · linked prop';bumper='TOY | front contact point'
c=anchors(.57,'hook faces',bab,red,dad,toy)
r=[c,anchors(3.5,'family',bab,red,dad),anchors(5.7,'bay proof',bab,bay,'Blue sedan'),anchors(6.48,'left signal','Amber blinker contact anchor',bab,bay),
 anchors(7.81,'clock','MARKET | clock anchor'),anchors(10.53,'pickup stealing',toy,truck,bay,bab),anchors(11.40,'proof stall',toy,truck,bay),
 anchors(12.55,'driver talking',driver,bab),anchors(13.63,'baby replies',bab,'TOY | genuine press anchor'),
 anchors(15.2,'Redhead translation',red,driver),anchors(18.87,'threat at driver',driver),
 sample(22.15,'horn physical surface',{'palm':('BabySister Left Arm',(-.5,0,-1.33)),'horn':('TOY | genuine press anchor',(0,.014,0)),'face':obj(bab)}),
 anchors(24.57,'driver hits loud horn',driver,'Truck actual horn-contact control'),
 anchors(28.45,'cart rack introduction',first_cart,bumper,'CARTS | release rail anchor'),
 anchors(31.3,'positive rack contact',first_cart,bumper,'CARTS | release rail anchor'),
 anchors(32.13,'rolling wave',first_cart,truck),anchors(34.3,'falling and settling',first_cart,truck,driver),
 anchors(36.41,'truck yields',first_cart,truck,bay,toy),anchors(40.04,'parked in original stall',toy,bay,bab),
 anchors(40.6,'triumphant face',bab,toy),anchors(42.3,'Redhead translates line',red,driver,bab),
 anchors(44.1,'license orientation',bab,'Baby driver license 3D card'),anchors(45.6,'payoff',bab,red,'Baby driver license 3D card')]
def pose_inventory():
 s={}
 for n in ['Redhead','DAD | R6','BabySister','KarenDriver']:
  o=b.data.objects[n]
  s[n]={'nodes':sorted(i.name for i in o.children_recursive),'parent':o.parent.name if o.parent else None,'scale':list(o.scale),'bone_count':len(o.data.bones) if o.type=='ARMATURE' else 0}
 return s
def dist(a,b):return math.dist(a['xyz'],b['xyz'])
checks={}
checks['bay_end_center_dist_m']=dist(r[18]['objects'][toy],r[18]['objects'][bay])
checks['nudge_anchor_dist_m']=dist(r[14]['objects']['CARTS | release rail anchor'],r[14]['objects'][bumper])
checks['horn_approx_palm_gap_m']=dist(r[11]['objects']['palm'],r[11]['objects']['horn'])
assert checks['bay_end_center_dist_m'] < .09, checks
assert checks['nudge_anchor_dist_m'] < .09, checks
assert checks['horn_approx_palm_gap_m'] < .075, checks
dest.write_text(json.dumps({'clock':{'fps':30,'native_frames':1386},'roles':pose_inventory(),'samples':r,'position_checks':checks,'not_visual_qa':True},indent=2)+'\n')
