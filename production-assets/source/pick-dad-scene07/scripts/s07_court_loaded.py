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
D=Path(os.environ['S7_DIR']).resolve();D.mkdir(parents=True,exist_ok=True);S=b.context.scene;P=b.data.objects
j=json.load(open(PTH/'proof/court/phase_manifest.json'));rows={r['f']:r for r in j['rows']}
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
# Every exact current physical court native, including unseen source fantasy.
# Static BVH and role-union broad phase only; any new evaluated matrix tested.
S.frame_set(40);b.context.view_layer.update();d=b.context.evaluated_depsgraph_get();upper += [gettree(o,d)for o in S.objects if o.type=='MESH'and o.name.startswith('SC07 coherent moving oak leaf plank')]
solids=[o for o in S.objects if o.type=='MESH' and o.name.startswith(('West wall','Overhead door infill','Window top infill','Window under infill','Window right infill','Warm ceiling','White door lintel','Recessed white door','Outer white door jamb','Inner white door jamb','Red stained oak','SC07 own window wall','SC07 cream side wall','SC07 far cream witness wall','SC07 witness window white','SC03 Back cream wall','SC05 built adjoining cream wall','Built solid table top','Blue cloth / hanging front','Blue cloth / left side','Blue cloth / right side','Own red padded swivel chair back','Sofa hardwood base','Sofa tall frame','SC07 bookcase upright','SC07 bookcase shelf','SC07 bookcase rear wood','SC07 black lamp base','SC07 slim black lamp pole','SC07 warm lamp shade','SC09 own exterior tree trunk','SC09 own exterior window foliage','S03 real orange pot','S03 own right window wall','S03 own white window vertical rail','S03 real white window horizontal rail','SC03 physically conforming center thigh cushion','Picket','Fence rail','Built out-facing adjacent house wall','S06 own physical window invitation paper'))]
hatch=[o for o in S.objects if o.type=='MESH'and o.name.startswith(('SC07 true deep shaft solid','SC07 coherent moving oak leaf plank','SC07 physical split X tape','SC07 clean fixed oak aperture edge','SC07 true moving leaf solid wood backing'))]
mobile_leaves=[o for o in S.objects if o.type=='MESH' and o.name.startswith('SC07 coherent moving oak leaf plank')];static_upper=[q for q in upper if not q[0].startswith('SC07 coherent moving oak leaf plank')]
gmesh=[('GAVEL',o)for o in P['PD_GAVEL_GRIP'].children_recursive if o.type=='MESH'];plate=P['Own judge nameplate'];juice=P['Stock-palm held juice carton'];shell=P['PD_PHONE_3310 actual thick navy polycarbonate body'];paper=P['S04 real held Polaroid card with authored picture'];cam=S.camera;ids={r:o['story_role_id']for r,o in roles.items()};env=[];cross=[];own=[];prop=[];gavel=[];cambad=[];bad=[];rails=[];out=[];contacts=[];anticipation=[]
# Rigid original roles already approved canonical rest/geometry. Exact actual
# active mode and actual sole-ray/rail checks, not analytic planned success.
neutral={r:{k:leg_lateral(r,k)for k in ('body','shoe')}for r in ('Applicant 4','Applicant 5','Applicant 6')}
last=None;chair0=None
FIRST=int(os.environ.get("S7_FIRST","1790"));LAST=int(os.environ.get("S7_LAST","2176"))
for f in range(FIRST,LAST+1):
 S.frame_set(f-1789);b.context.view_layer.update();de=b.context.evaluated_depsgraph_get();row=rows[f];body=[(ids[R],o)for R,r in roles.items()for o in r.children_recursive if o.type=='MESH'and not o.hide_render and not o.name.startswith(('PD_Gavel_','S04 real held Polaroid','PD_PHONE_','S05 cyan','S05 restrained','S07 actual held report','S07 own bright scalp','S07 own small bright center'))];active=[(i,o)for i,o in body if i in [ids[f'Applicant {k}']for k in range(1,7)]]
 env+=geom.scene(de,body,solids,f);env+=geom.scene(de,active,hatch,f);cross+=geom.cross(de,body,f)
 for R in ('Lead','Mom','Applicant 4','Applicant 5','Applicant 6'):
  arms=[(ids[R]+' ARM',P[R+' | Left Arm']),(ids[R]+' ARM',P[R+' | Right Arm'])];head=[o for i,o in body if i==ids[R]and (' | Head'in o.name or 'Identical approved head /'in o.name or 'hair'in o.name.lower()or 'visor'in o.name.lower())];own+=geom.scene(de,arms,head,f);own+=geom.scene(de,[arms[0]],[arms[1][1]],f)
 gavel+=geom.scene(de,gmesh,[o for _,o in body if o not in P['Lead Left Arm'].children_recursive]+solids+[o for o in plate.children_recursive+juice.children_recursive if o.type=='MESH'],f)
 prop+=geom.scene(de,[('POLAROID',paper)],hatch+[o for i,o in body if o not in P['Applicant 3 Left Arm'].children_recursive],f)
 # True dimensional phone remains with AP4 during prior lower chamber landing/walk; no visible pop/removed old role.
 ph=[('PHONE',o)for o in phone.children_recursive if o.type=='MESH'and not o.hide_render];prop+=geom.scene(de,ph,solids+hatch+[o for i,o in body if o not in P['Applicant 4 Left Arm'].children_recursive],f)
 a,pa=world_polygon(P['Applicant 4 | Left Arm'],de);z,pz=world_polygon(shell,de);A=BVHTree.FromPolygons(a,pa);Z=BVHTree.FromPolygons(z,pz);hit=A.overlap(Z);gap=0 if hit else min(q for v in z if (q:=A.find_nearest(v)[3])is not None);contacts.append(dict(f=f,actual_phone_palm_gap=gap,surface_pairs=len(hit)))
 if gap>.045:bad.append(dict(f=f,phone_actual_palm_gap=gap))
 if f<=2016 or f>=2068:
  for o in solids:
   q=geom.state(o,de);bb=q[3]
   if bb and all(a+.004<cam.location[i]<z-.004 for i,(a,z)in enumerate(bb))and geom.closed(q)and inside(geom.tree(q),cam.location):cambad.append(dict(f=f,solid=o.name))
 plans=[('Applicant 1',lower,{'support':'both'}),('Applicant 2',lower,{'support':'both'}),('Applicant 3',lower,{'support':'both'}),('Mom',upper,{'support':'both'}),('Applicant 6',upper,row['AP06'])]
 plans.append(('Applicant 4',lower,{'support':'both'}))
 if f>=1824:plans.append(('Applicant 5',lower,{'support':'both'} if f==1824 else row['AP05']))
 if f<=1812:anticipation.append(dict(f=f,actual_AP05=list(roles['Applicant 5'].location),source_intent='continuation of already intentional source fall'))
 ground={}
 for R,terr,plan in plans:
  soles={n:shoe(R,n,terr)for n in ('Left Leg','Right Leg')};sp=plan.get('support','both');minimum=min(v['gap']for v in soles.values());plant=minimum if sp=='both'else soles[sp]['gap'];rail=None
  if plan.get('rail_local') is not None:
   p=lm@(P[R+' '+sp].matrix_world@V(plan['rail_local']));target=V(plan['rail_target']);rail=math.hypot(p.x-target.x,p.y-target.y);rails.append(rail)
  if plant>.026 or minimum<-.013 or any(v['rays']==0 for v in soles.values())or(rail is not None and rail>1e-5):bad.append(dict(f=f,role=R,support=sp,actual_soles=soles,rail=rail))
  if R in neutral:
   if any(P[R+' '+n].rotation_mode!='QUATERNION'for n in ('Left Leg','Right Leg')):bad.append(dict(f=f,role=R,actual_modes='not quaternion'))
   ov={k:leg_lateral(R,k)for k in ('body','shoe')}
   if any(ov[k]>neutral[R][k]+.007 for k in ov):
    L=[(ids[R]+' LEG',o)for o in P[R+' Left Leg'].children_recursive if o.type=='MESH'and not o.hide_render];RR=[o for o in P[R+' Right Leg'].children_recursive if o.type=='MESH'and not o.hide_render];hits=geom.scene(de,L,RR,f)
    if hits:bad.append(dict(f=f,role=R,actual_leg_cross=hits))
  ground[R]=dict(soles=soles,support=sp,rail=rail,root=list(roles[R].location))
 c=chair();err=(phone.parent.matrix_world@phone.location-phone.matrix_world.translation).length;pe=(card.parent.matrix_world@card.location-card.matrix_world.translation).length
 if c['gap'] is None or not -.001<c['gap']<.009 or c['rays']<35 or err>1e-5 or pe>1e-5:bad.append(dict(f=f,chair=c,phone_mount=err,card_mount=pe))
 # Current actual dimensional report card: stable stock hand anchor and no
 # head/other actor/room intersection. Own palm overlap is intended hold.
 report=P['S07 actual held report card solid'];rp=P['S07 actual report card stock palm grip']
 if f>=1951:
  assert rp.parent==P['Applicant 6 Left Arm']
  prop+=geom.scene(de,[('REPORT',report)],solids+hatch+[o for i,o in body if o not in rp.parent.children_recursive],f)
  a,pa=world_polygon(P['Applicant 6 | Left Arm'],de);z,pz=world_polygon(report,de);A=BVHTree.FromPolygons(a,pa);Z=BVHTree.FromPolygons(z,pz);hh=A.overlap(Z);cp=0 if hh else min(q for v in z if (q:=A.find_nearest(v)[3])is not None)
  if cp>.09:bad.append(dict(f=f,report_actual_palm_gap=cp))
  contacts[-1]['report_actual_palm_gap']=cp;contacts[-1]['report_mount_matrix_error']=(rp.parent.matrix_world@rp.location-rp.matrix_world.translation).length
 # Check distal stock arms against actual torso in addition to full
 # head/opposite-arm forbidden triangles; anatomical shoulder overlap is okay.
 for R in ('Lead','Mom','Applicant 6'):
  t=P[R+' | Torso'];vv,pv=world_polygon(t,de);T=BVHTree.FromPolygons(vv,pv)
  for n in ('Left Arm','Right Arm'):
   o=P[R+' | '+n];v=[q.co.copy()for q in o.data.vertices];x0,x1=min(q.x for q in v),max(q.x for q in v);y0,y1=min(q.y for q in v),max(q.y for q in v);z0,z1=min(q.z for q in v),max(q.z for q in v)
   points=[o.matrix_world@V((x,y,z1+(z0-z1)*u))for u in (.59,.75,.93,.98)for x in (x0+.026,(x0+x1)/2,x1-.026)for y in (y0+.026,(y0+y1)/2,y1-.026)]
   if any(inside(T,p)for p in points):bad.append(dict(f=f,actor=R,arm=n,actual_distal_torso_penetration=True))
 legacy=[o.name for o in S.objects if o.type=='MESH'and not o.hide_render and o.name.startswith(('Who me','Face proxy','Legacy face'))]
 if legacy:bad.append(dict(f=f,legacy=legacy))
 out.append(dict(f=f,ground=ground,chair=c,AP04_root=list(roles['Applicant 4'].location),AP05_root=list(roles['Applicant 5'].location),AP06_root=list(roles['Applicant 6'].location),gavel_gap=min((lmd@(o.matrix_world@v.co)).z for o in gh for v in o.data.vertices)-plane))
 if f%25==0:print('S07 actual loaded',f,'bad support',len(bad),'env',len(env),'cross',len(cross),'own',len(own),'prop',len(prop),'gavel',len(gavel),'cam',len(cambad),flush=True)
report=dict(native_count=LAST-FIRST+1,range=[FIRST,LAST],visible_court_native=sum(1 for f in range(FIRST,LAST+1)if f<=2016 or f>=2068),actual_source_fantasy_court_offscreen=sum(1 for f in range(FIRST,LAST+1)if 2017<=f<=2067),bad=bad,environment=env,cross_role=cross,own_arms_heads=own,held_prop_forbidden=prop,gavel_forbidden=gavel,camera_inside=cambad,actual_phone_contacts=contacts,max_actual_rail=max(rails,default=0),rigs=rigs,actual_hatch_anticipation=anticipation,rows=out,exact_cache=geom.stats);(D/('loaded_physical.json' if FIRST==1790 and LAST==2176 else 'changed_loaded_physical.json')).write_text(json.dumps(report,indent=2)+'\n');print('S07 COURT full actual',[(k,len(report[k]))for k in ('bad','environment','cross_role','own_arms_heads','held_prop_forbidden','gavel_forbidden','camera_inside')], 'examples',bad[:3],env[:3],cross[:3],own[:3],prop[:3],cambad[:3],flush=True);assert not any([bad,env,cross,own,prop,gavel,cambad])
