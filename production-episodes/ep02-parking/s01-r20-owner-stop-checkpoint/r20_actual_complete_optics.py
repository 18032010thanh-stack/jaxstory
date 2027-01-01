"""Reopen and verify actual six current actor/camera cuts, live face, hood/palm, scene scale. No render/save."""
import bpy as b,math,hashlib,json,sys
from pathlib import Path
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view as uv
s=b.context.scene;out,helper=map(Path,sys.argv[sys.argv.index('--')+1:])
assert (s.frame_start,s.frame_end,s.render.resolution_x,s.render.resolution_y,s.render.fps)==(1,147,1080,1920,30) and Path(b.data.filepath).name=='Parking_R20_Stock1080_Source_Shapes_Witness.blend'
marks=sorted((m.frame,m.camera)for m in s.timeline_markers if m.camera and 1<=m.frame<=147)
assert [a for a,b0 in marks]==[1,26,52,71,109,125]
table={q.name:[f,marks[i+1][0]-1 if i<len(marks)-1 else 147,q.data.lens]for i,(f,q) in enumerate(marks)}
T=s.objects['TOY | bubble coupe root'];R=s.objects['Redhead'];D=s.objects['DAD | R6'];baby=s.objects['BabySister']
h=s.objects['BabySister | Head']; p=s.objects['Plate']; p2=s.objects['Plate.001']
rm=s.objects['Redhead | Head']; dm=s.objects['R6 | Head']
blue=s.objects['Blue sedan']; canopy=s.objects['Warm ivory molded toy canopy']
def box(d,c,group):
 pts=[uv(s,c,a.evaluated_get(d).matrix_world@V(q))for a in group if a.type=='MESH' and not a.evaluated_get(d).hide_render for q in a.bound_box]
 return [round(fn(z[i]for z in pts),7)for i in range(3)for fn in(min,max)]
B={'Redhead':[x for x in R.children_recursive if x.type=='MESH'],'DadTank':[x for x in D.children_recursive if x.type=='MESH'],
 'Toy':[x for x in T.children_recursive if x.type=='MESH' and x not in baby.children_recursive],
 'BabySister':[x for x in baby.children_recursive if x.type=='MESH']}
feet=[s.objects[n]for n in ('Redhead | Left Leg','Redhead | Right Leg','Left Leg | sculpt','Right Leg | sculpt')]
def rays(d,c,o,offsets):
 E=o.evaluated_get(d); m=E.matrix_world;src=c.matrix_world.translation
 sel=[];pout=[]
 for p in offsets:
  g=m@V(p);q=g-src;w=uv(s,c,g)
  yes,_,_,_,hit,_=s.ray_cast(d,src,q.normalized(),distance=q.length+.065)
  pout.append(list(w));sel.append((hit.name if yes else None))
 return {'actual_first_hits':sel,'projected':pout}
olds=[]
for f in range(1,148):
 s.frame_set(f);b.context.view_layer.update();d=b.context.evaluated_depsgraph_get();c=s.camera
 assert c.name in table and table[c.name][0]<=f<=table[c.name][1]
 H=[(-.12,-.5,.05),(.12,-.5,.05),(0,-.5,-.14)]
 B0={q:box(d,c,v)for q,v in B.items()}
 D0={o.name:rays(d,c,o,H)for o in (h,rm,dm)}
 D0.update({o.name:rays(d,c,o,[(0,0,0)])for o in (p,p2)})
 G={obj.name:box(d,c,[obj])for obj in feet}
 olds.append({'f':f,'n':f-1,'actual_source_ordinal':2*(f-1),'camera':c.name,'actor_vehicle_bounds':B0,
 'actual_focus_cast_rays':D0,'true_foot_geometry_in_camera':G,'actual_vehicle_local_wheel_clock':T.matrix_world.translation.x})
act=helper.read_text();begin='image_digest_cache={}';end='records=[];errors=[];whole=[];actual_expression_transition={}'
assert hashlib.sha256(helper.read_bytes()).hexdigest()=='7171934779a40ee325ff14fffbd1abeda223a19791c249dffd4996f735017e22'
exec(compile(begin+act.split(begin,1)[1].split(end,1)[0],str(helper),'exec'))
eq={}
for f in (1,17,27,38,52,66,71,106,109,116,124,131,145,147):
 s.frame_set(f);b.context.view_layer.update();d=b.context.evaluated_depsgraph_get()
 eq[f]={n:actual_misc(o,f,d)for n,o in [('Redhead','Redhead | Head'),('DadTank','R6 | Head'),('BabySister','BabySister | Head')]}
 assert eq[f]['Redhead']['misc_id']==(1 if f<39 or f>=124 else 24)
 assert eq[f]['Redhead']['actual_surface']=='EMISSION'
meta={'native_sha256':hashlib.file_digest(Path(b.data.filepath).open('rb'),'sha256').hexdigest(),
      'actual_authoritative_source_native_ordinals':[0,146],'blender_frames':[1,147],
      'actual_coherent_camera_markers':table,'active_real_misc_sample_evidence':eq,'all_frames_role_foot_bounds':olds,
      'no_render_or_visual_approval':True}
out.write_text(json.dumps(meta,indent=2)+'\n')
print('Current true source6 × actual material/physical camera evidence ready to inspect. No pixels.')
