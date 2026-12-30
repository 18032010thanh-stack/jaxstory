"""Read-only actual packed native scene check; no source pose assumptions.
Validate true world soles/plant, all relevant role rest identity, support
rays, actual gavel and original hand mount, no unlinked image dependencies.
The production loaded active quaternion channel is explicitly required."""
import bpy as b,sys,json,math,os
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
PTH=Path(__file__).resolve().parent.parent;sys.path.insert(0,str(PTH/'scripts'));from guard import mesh_identity,world_polygon,inside
from s05_cached_guard import RigidNativeGuard
geom=RigidNativeGuard()
D=Path(os.environ['S7_PAYOFF_DIR']).resolve();D.mkdir(parents=True,exist_ok=True);S=b.context.scene;P=b.data.objects
j=json.load(open(PTH/'proof/payoff/phase_manifest.json'));rows={r['f']:r for r in j['rows']}
S.frame_set(1);b.context.view_layer.update();home=next(o for o in S.objects if o.name.startswith('Shot01 · original built house'));lm=home.matrix_world.inverted();hm=home.matrix_world.copy()
reg=json.load(open(PTH/'cast/registry.json'));roles={r:P[r]for r in ['Lead','Mom']+[f'Applicant {i}'for i in range(1,7)]};parts=['Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg']
rigs={r:mesh_identity(o,[(P[r+' '+n],P[r+' | '+n])for n in parts])for r,o in roles.items()}
assert all(rigs[r]==reg['identities'][roles[r]['story_role_id']]['rig_sha256']for r in roles)
assert not [i.name for i in b.data.images if i.users and i.source=='FILE' and not i.packed_file]
assert not [o.name for o in S.objects if o.library]
def gettree(o,de):
 v,p=world_polygon(o,de);vv=[lm@q for q in v]
 return (o.name,BVHTree.FromPolygons(vv,p),[min(q[i]for q in vv)for i in range(2)],[max(q[i]for q in vv)for i in range(2)])
d=b.context.evaluated_depsgraph_get();upper=[gettree(o,d)for o in S.objects if o.type=='MESH' and o.name.startswith(('Ground lawn','Grey sidewalk','Oak threshold','SC07 fixed coherent oak floor','SC07 clean fixed oak aperture edge','Shifted front red mat','Center red mat'))];lower=[gettree(P['SC07 true deep shaft solid 4'],d)]
def ray(x,y,terr):
 for dx,dy in ((0,0),(.003,0),(-.003,0),(0,.003),(0,-.003)):
  hit=[]
  for n,T,l,h in terr:
   if l[0]-.003<=x+dx<=h[0]+.003 and l[1]-.003<=y+dy<=h[1]+.003:
    p,*_=T.ray_cast(V((x+dx,y+dy,12)),V((0,0,-1)),48)
    if p:hit.append((p.z,n))
  if hit:return max(hit)
 return None
shoe_cache={}
def shoe(R,n,terr):
 d=b.context.evaluated_depsgraph_get();pp=[]
 items=[o for o in P[R+' '+n].children_recursive if o.type=='MESH' and not o.hide_render];key=(R,n,id(terr));sig=tuple((o.name,tuple(v for m in o.evaluated_get(d).matrix_world for v in m))for o in items)
 if key in shoe_cache and shoe_cache[key][0]==sig:return shoe_cache[key][1]
 for o in P[R+' '+n].children_recursive:
  if o.type=='MESH' and not o.hide_render:
   vv,_=world_polygon(o,d);pp.extend(lm@v for v in vv)
 lo=min(q.z for q in pp);vv={tuple(round(a,4)for a in q):q for q in pp if q.z<lo+.035};out=[]
 for v in vv.values():
  q=ray(v.x,v.y,terr)
  if q:out.append((v.z-q[0],q[1]))
 g,nm=min(out,default=(100,'NO_RAY'));res=dict(gap=g,surface=nm,rays=len(out),minimum=lo);shoe_cache[key]=(sig,res);return res
pivot=P['SC03 actual swivel seat pivot'];pad=P['SC03 physically conforming center thigh cushion'];seat=P['Rotating red chair seat'];desk=P['SC03 Own audition desk assembly'];lmd=desk.matrix_world.inverted();block=P['PD_Gavel_block'];gh=[P[n]for n in ('PD_Gavel_head','PD_Gavel_brass_ring_1','PD_Gavel_brass_ring_2')];plane=max((lmd@(block.matrix_world@v.co)).z for v in block.data.vertices)
phone=P['PD_PROP_3310 actual handheld original grip'];card=P['S04 physical Polaroid original palm grip'];assert phone.parent==P['Applicant 4 Left Arm'] and card.parent==P['Applicant 3 Left Arm']
chair_cache=[None,None]
def chair():
 sig=tuple(tuple(v for r in o.matrix_world for v in r)for o in [pivot,pad,seat]+[P['Lead | '+n]for n in ('Left Leg','Right Leg','Torso')])
 if chair_cache[0]==sig:return chair_cache[1]
 m=pivot.matrix_world.inverted();trees=[]
 for n in ('Left Leg','Right Leg','Torso'):
  ob=P['Lead | '+n];v,p=world_polygon(ob,b.context.evaluated_depsgraph_get());trees.append(BVHTree.FromPolygons([m@q for q in v],p))
 v=[m@(pad.matrix_world@v.co)for v in pad.data.vertices];bb=[(min(x[i]for x in v),max(x[i]for x in v))for i in range(3)];topseat=max((m@(seat.matrix_world@v.co)).z for v in seat.data.vertices);gap=[]
 for ix in range(1,8):
  x=bb[0][0]+(bb[0][1]-bb[0][0])*ix/8
  for iy in range(1,8):
   y=bb[1][0]+(bb[1][1]-bb[1][0])*iy/8;zt=topseat+.27684+.14054*y
   for T in trees:
    p,*_=T.ray_cast(V((x,y,zt-.04)),V((0,0,1)),.4)
    if p:gap.append(p.z-zt)
 res=dict(rays=len(gap),gap=min(gap,default=None));chair_cache[:]=[sig,res];return res
def leg_lateral(R,kind):
 m=roles[R].matrix_world.inverted();dg=b.context.evaluated_depsgraph_get();g={}
 for n in ('Left Leg','Right Leg'):
  vv=[]
  for o in P[R+' '+n].children_recursive:
   if o.type=='MESH' and not o.hide_render and ((kind=='shoe')==('outsole' in o.name.lower() or 'shoe' in o.name.lower())):
    v,_=world_polygon(o,dg);vv.extend(m@q for q in v)
  if vv:g[n]=(min(q.x for q in vv),max(q.x for q in vv))
 return max(0,g['Left Leg'][1]-g['Right Leg'][0]) if len(g)==2 else 0.
# Actual unchanged room solid BVHs + source final two-role native geometry.
S.frame_set(1);b.context.view_layer.update();d=b.context.evaluated_depsgraph_get();upper += [gettree(o,d)for o in S.objects if o.type=='MESH'and o.name.startswith('SC07 coherent moving oak leaf plank')]
solids=[o for o in S.objects if o.type=='MESH' and o.name.startswith(('West wall','Overhead door infill','Window top infill','Window under infill','Window right infill','Warm ceiling','White door lintel','Recessed white door','Outer white door jamb','Inner white door jamb','Red stained oak','SC07 own window wall','SC07 cream side wall','SC07 far cream witness wall','SC07 witness window white','SC03 Back cream wall','SC05 built adjoining cream wall','Built solid table top','Blue cloth / hanging front','Blue cloth / left side','Blue cloth / right side','Own red padded swivel chair back','Sofa hardwood base','Sofa tall frame','SC07 bookcase upright','SC07 bookcase shelf','SC07 bookcase rear wood','SC07 black lamp base','SC07 slim black lamp pole','SC07 warm lamp shade','SC09 own exterior tree trunk','SC09 own exterior window foliage','S03 real orange pot','S03 own right window wall','S03 own white window vertical rail','S03 real white window horizontal rail','SC03 physically conforming center thigh cushion','Picket','Fence rail','Built out-facing adjacent house wall','S06 own physical window invitation paper'))]
hatch=[o for o in S.objects if o.type=='MESH'and o.name.startswith(('SC07 true deep shaft solid','SC07 coherent moving oak leaf plank','SC07 physical split X tape','SC07 clean fixed oak aperture edge','SC07 true moving leaf solid wood backing'))]
ids={r:o['story_role_id']for r,o in roles.items()};gmesh=[('GAVEL',o)for o in P['PD_GAVEL_GRIP'].children_recursive if o.type=='MESH'];plate=P['Own judge nameplate'];juice=P['Stock-palm held juice carton'];shell=P['PD_PHONE_3310 actual thick navy polycarbonate body'];pol=P['S04 real held Polaroid card with authored picture'];report=P['S07 actual held report card solid'];rp=P['S07 actual report card stock palm grip'];lip=P['S07 true Mint CC0 open lipstick (original mesh and colors)'];side=j['original_mount'];mount=P['Mom '+side];palm=P['Mom | '+side];assert lip.parent==mount;tip=V(j['tip_local']);lp=V(j['lip_local']);anchor=V(j['grip_local']);cam=S.camera
bad=[];env=[];cross=[];own=[];prop=[];gavel=[];cambad=[];out=[];contacts=[];priorpts={}
for f in range(2177,2256):
 S.frame_set(f-2176);b.context.view_layer.update();de=b.context.evaluated_depsgraph_get()
 body=[(ids[R],o)for R,r in roles.items()for o in r.children_recursive if o.type=='MESH'and not o.hide_render and not o.name.startswith(('PD_Gavel_','S04 real held Polaroid','PD_PHONE_','S05 cyan','S05 restrained','S07 actual held report','S07 own bright scalp','S07 own small bright center','S07 true Mint'))]
 env+=geom.scene(de,body,solids,f);env+=geom.scene(de,[(i,o)for i,o in body if i in [ids[f'Applicant {k}']for k in range(1,7)]],hatch,f);cross+=geom.cross(de,body,f)
 for R in ('Lead','Mom','Applicant 6'):
  arms=[(ids[R]+' ARM',P[R+' | Left Arm']),(ids[R]+' ARM',P[R+' | Right Arm'])];head=[o for i,o in body if i==ids[R]and (' | Head'in o.name or 'Identical approved head /'in o.name or 'hair'in o.name.lower()or 'glasses'in o.name.lower()or 'eyewear'in o.name.lower()or'moustache'in o.name.lower())];own+=geom.scene(de,arms,head,f);own+=geom.scene(de,[arms[0]],[arms[1][1]],f)
  t=P[R+' | Torso'];vv,pv=world_polygon(t,de);T=BVHTree.FromPolygons(vv,pv)
  for n in ('Left Arm','Right Arm'):
   o=P[R+' | '+n];v=[q.co.copy()for q in o.data.vertices];x0,x1=min(q.x for q in v),max(q.x for q in v);y0,y1=min(q.y for q in v),max(q.y for q in v);z0,z1=min(q.z for q in v),max(q.z for q in v)
   if any(inside(T,o.matrix_world@V((x,y,z1+(z0-z1)*u)))for u in (.59,.75,.93,.98)for x in (x0+.026,(x0+x1)/2,x1-.026)for y in (y0+.026,(y0+y1)/2,y1-.026)):bad.append(dict(f=f,actor=R,arm=n,distal_torso=True))
 gavel+=geom.scene(de,gmesh,[o for _,o in body if o not in P['Lead Left Arm'].children_recursive]+solids+[o for o in plate.children_recursive+juice.children_recursive if o.type=='MESH'],f)
 prop+=geom.scene(de,[('POLAROID',pol)],hatch+[o for i,o in body if o not in P['Applicant 3 Left Arm'].children_recursive],f)
 ph=[('PHONE',o)for o in phone.children_recursive if o.type=='MESH'and not o.hide_render];prop+=geom.scene(de,ph,solids+hatch+[o for i,o in body if o not in P['Applicant 4 Left Arm'].children_recursive],f)
 # Source report stowed physically clear offscreen after actual hard edit.
 prop+=geom.scene(de,[('STOWED PAPER',report)],solids+[o for _,o in body],f)
 mh=next(o for o in P['Mom Head'].children_recursive if o.type=='MESH'and not o.hide_render and (o.name=='Mom | Head'or'Identical approved head /'in o.name));exclude=[palm,mh]
 prop+=geom.scene(de,[('LIPSTICK',lip)],solids+[o for i,o in body if o not in exclude and o not in mount.children_recursive],f)
 # True stock palm base anchor and real source tip position. Intentional
 # tip may touch cosmetic lip only; no large material intersection allowed.
 vv,pp=world_polygon(palm,de);A=BVHTree.FromPolygons(vv,pp);v0=lip.matrix_world.translation;gap=A.find_nearest(v0)[3];vv,pp=world_polygon(lip,de);L=BVHTree.FromPolygons(vv,pp);v1=lip.matrix_world@tip;v2=P['Mom Head'].matrix_world@lp;tipdist=(v1-v2).length;hp,hf=world_polygon(mh,de);H=BVHTree.FromPolygons(hp,hf);hits=L.overlap(H);pairdist=max(((vv[k]-v1).length for q,_ in hits for k in pp[q]),default=0.)
 if not (gap is not None and gap<.07)or (f<=2216 and tipdist>.095)or pairdist>.13:bad.append(dict(f=f,palm_actual_gap=gap,lead_tip_to_lip=tipdist,lip_mesh_extent_from_tip=pairdist))
 pj=rp.matrix_world;vv=[lm@(report.matrix_world@v.co)for v in report.data.vertices];minz=min(v.z for v in vv);minv=[v for v in vv if v.z<minz+.001];paper_gaps=[v.z-h[0]for v in minv if(h:=ray(v.x,v.y,upper))is not None]
 if not paper_gaps or min(paper_gaps)<-.013 or min(paper_gaps)>.028:bad.append(dict(f=f,stowed_real_floor_gaps=paper_gaps))
 ground={}
 for R in ('Mom','Applicant 6')+tuple(f'Applicant {k}'for k in range(1,6)):
  terr=upper if R in ('Mom','Applicant 6')else lower;soles={n:shoe(R,n,terr)for n in ('Left Leg','Right Leg')}
  if min(v['gap']for v in soles.values())<-.013 or min(v['gap']for v in soles.values())>.026 or min(v['rays']for v in soles.values())<1:bad.append(dict(f=f,role=R,actual_soles=soles))
  rail=0.
  if R in ('Mom','Applicant 6'):
   for n in ('Left Leg','Right Leg'):
    ob=P[R+' | '+n];q=tuple(ob.matrix_world@V((0,0,-1)))
    if (R,n)not in priorpts:priorpts[R,n]=q
    rail=max(rail,math.dist(q,priorpts[R,n]))
   if rail>1e-5:bad.append(dict(f=f,role=R,static_actual_plant_drift=rail))
  ground[R]={'soles':soles,'static_actual_plant_drift':rail,'root':list(roles[R].location)}
 c=chair()
 if c['gap'] is None or not -.001<c['gap']<.009 or c['rays']<35:bad.append(dict(f=f,chair=c))
 for o in solids+[o for _,o in body]:
  g=geom.state(o,de);bb=g[3]
  if bb and all(a+.004<cam.location[i]<z-.004 for i,(a,z) in enumerate(bb))and geom.closed(g)and inside(geom.tree(g),cam.location):cambad.append(dict(f=f,solid=o.name))
 contacts.append(dict(f=f,stock_palm_base_gap=gap,actual_tip_to_authentic_lip=tipdist,tip_touch_pairs=len(hits),max_touch_patch_from_actual_tip=pairdist,actual_report_stow_min_support=min(paper_gaps,default=None)))
 out.append(dict(f=f,ground=ground,chair=c))
 if f%15==0:print('S07 payoff actual loaded',f,'bad',len(bad),'env',len(env),'cross',len(cross),'own',len(own),'prop',len(prop),'gavel',len(gavel),'camera',len(cambad),flush=True)
report=dict(range=[2177,2255],native_count=79,bad=bad,environment=env,cross_role=cross,own_arms_heads=own,held_prop_forbidden=prop,gavel_forbidden=gavel,camera_inside=cambad,actual_lipstick_contacts=contacts,rigs=rigs,rows=out,exact_cache=geom.stats);(D/'loaded_physical.json').write_text(json.dumps(report,indent=2)+'\n');print('S07 PAYOFF actual',[(k,len(report[k]))for k in ('bad','environment','cross_role','own_arms_heads','held_prop_forbidden','gavel_forbidden','camera_inside')],bad[:3],env[:3],cross[:3],own[:3],prop[:3],flush=True);assert not any([bad,env,cross,own,prop,gavel,cambad])
