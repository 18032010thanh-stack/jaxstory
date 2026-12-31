import os
import bpy as B, math,json
from pathlib import Path
from mathutils import Vector as V
P=Path(os.environ['DAD_ART_ROOT']);s=B.context.scene;cam=s.camera;D=B.data.objects['DAD | R6'];lens=cam.data.lens/36;aspect=1920/1080
r={'D':D,'S':B.data.objects['Son'],'B':B.data.objects['Brother'],'W':B.data.objects['Mom'],'Y':B.data.objects['Baby'],'K':B.data.objects['Student Blond'],'V':B.data.objects['Student White'],'T':B.data.objects['DS.banana truck full assembly'],'P':B.data.objects['DS.park pond'],'H':B.data.objects['DS.help sign'],'Q':B.data.objects['DS.back sign'],'ball':B.data.objects['DS.soccer ball'],'fruit':B.data.objects['DS.banana hero'],'handle':B.data.objects['DS.fridge grip'],'brush':B.data.objects['DS.brush handle'],'fridge':B.data.objects['DS.fridge body'],'counter':B.data.objects['DS.island top'],'leftPier':B.data.objects['DS.brick gateway'],'rightPier':B.data.objects['DS.brick gateway.001'],'gate':B.data.objects['DS.park lintel'],'roof':B.data.objects['DS.play canopy'],'bench':B.data.objects['DS.bench slat'],'nearBench':B.data.objects.get('R14 near bench donor'),'water':B.data.objects['DS.park pond']}
r={k:v for k,v in r.items() if v}
# Source 48 views: ordinal, primary, source center/height, source absolute rough eye azimuth and elevation,
# desired primary front dot (1 front,0 side,-1 back), secondary object source screen center + importance.
# Coordinates are manually measured/inferred from actual video, not supplied 3D camera truth.
R=[
(24,'D',.34,.48,.64,-100,9,.10,[('handle',.54,.51,2.5),('fridge',.66,.52,1.3),('counter',.92,.73,.7)]),
(74,'D',.43,.57,.70,-115,19,-.72,[('handle',.65,.58,2.3),('fridge',.67,.52,1.2)]),
(130,'D',.62,.42,.67,-65,21,.04,[('brush',.32,.35,2.6)]),
(192,'D',.51,.57,.61,-90,5,.92,[('H',.40,.12,2.8)]),
(260,'S',.65,.53,.45,-103,9,-.9,[('fridge',.35,.43,2.8)]),
(321,'D',.48,.47,.49,85,13,.86,[('leftPier',.85,.42,1.2),('S',.66,.67,2.0),('Y',.23,.77,2.0)]),
(409,'D',.61,.46,.51,-92,7,.80,[('gate',.54,.09,.95),('S',.37,.58,2.0),('Y',.69,.65,1.5),('nearBench',.18,.79,1.4)]),
(462,'D',.56,.51,.77,-102,2,.03,[('ball',.31,.49,3.0),('roof',.88,.30,1.0)]),
(504,'D',.63,.37,.59,-62,11,.05,[('Q',.61,.42,1.8),('Y',.27,.53,1.6),('roof',.85,.30,.7)]),
(561,'B',.40,.61,.61,-96,9,.20,[('Q',.71,.28,1.8),('Y',.80,.66,1.8),('leftPier',.15,.23,.5)]),
(632,'K',.57,.38,.31,-91,9,.75,[('ball',.55,.52,2.3),('leftPier',.62,.24,.6)]),
(703,'B',.47,.59,.69,-112,6,.25,[('ball',.51,.15,2.3),('roof',.22,.37,.4)]),
(752,'B',.48,.56,.67,-99,5,.91,[('ball',.47,.33,2.5),('Q',.64,.16,.8)]),
(819,'K',.72,.37,.33,-100,9,.55,[('ball',.65,.56,1.)]),
(883,'W',.51,.60,.50,-90,10,.85,[('B',.70,.58,1.0),('leftPier',.34,.29,.85)]),
(929,'D',.72,.49,.67,-92,9,.03,[('W',.28,.63,2.8),('roof',.49,.16,.55)]),
(976,'D',.65,.51,.69,-94,8,.04,[('W',.26,.66,2.6),('roof',.49,.18,.7)]),
(1024,'D',.49,.36,.32,-100,19,.28,[('roof',.73,.25,1.4)]),
(1066,'S',.53,.56,.58,-103,7,.32,[('ball',.73,.72,.7)]),
(1104,'W',.35,.47,.30,-105,35,.85,[('S',.20,.45,1.2),('D',.62,.68,1.3)]),
(1149,'D',.55,.58,.40,-90,52,.20,[('Q',.52,.39,2.8),('roof',.71,.26,.55)]),
(1209,'W',.50,.57,.65,-94,5,.99,[('S',.74,.49,.8)]),
(1251,'Y',.42,.65,.21,-99,5,.75,[('Q',.42,.39,1.7),('W',.85,.50,1.3),('D',.62,.46,1.2)]),
(1344,'Y',.50,.65,.22,-100,5,.85,[('Q',.52,.22,3.2),('D',.75,.66,1.2)]),
(1383,'Y',.50,.61,.22,-100,7,.83,[('Q',.40,.18,2.9),('W',.12,.48,1.2)]),
(1430,'W',.73,.49,.20,-89,36,.10,[('P',.30,.72,2.7),('gate',.78,.24,1.)]),
(1505,'T',.52,.56,.59,-90,6,None,[('gate',.56,.18,1.5)]),
(1545,'T',.52,.53,.74,-106,5,None,[('gate',.53,.08,1.3)]),
(1586,'D',.55,.59,.47,-90,10,.08,[('T',.60,.31,1.6)]),
(1648,'D',.50,.58,.45,-89,7,.03,[('fruit',.28,.48,2.4),('T',.20,.36,1.5)]),
(1696,'D',.73,.52,.51,-90,7,.20,[('T',.28,.51,1.5)]),
(1742,'D',.53,.56,.72,-91,4,.95,[('T',.12,.44,1.),('Q',.60,.48,.55)]),
(1792,'D',.71,.56,.51,-100,7,.08,[('T',.33,.47,2.8),('roof',.8,.25,.7)]),
(1898,'T',.60,.36,.57,-100,8,None,[('D',.67,.66,3.0),('gate',.40,.23,.85),('S',.25,.65,1.)]),
(1986,'P',.49,.69,.65,-99,10,None,[('T',.84,.27,.7),('gate',.54,.12,.7)]),
(2060,'P',.48,.70,.69,-101,19,None,[('fruit',.77,.61,.8)]),
(2100,'W',.35,.43,.40,-96,14,-.25,[('P',.38,.63,2.)]),
(2140,'D',.50,.57,.67,-90,5,.95,[('bench',.53,.67,1.4),('Y',.21,.66,1.4),('fruit',.31,.58,1.1)]),
(2245,'W',.49,.55,.69,95,6,-.95,[('P',.19,.55,.8)]),
(2322,'D',.57,.51,.80,-90,5,.95,[('bench',.41,.70,1.5)]),
(2370,'Y',.61,.57,.26,-86,9,.15,[('V',.35,.48,2.5),('roof',.71,.16,.8)]),
(2427,'W',.39,.61,.46,-85,9,-.90,[('D',.71,.41,2.3),('bench',.75,.68,.9)]),
(2492,'D',.69,.45,.68,-125,7,.20,[('W',.39,.62,2.5),('bench',.70,.72,1.2)]),
(2581,'D',.55,.39,.70,-117,4,.12,[('W',.62,.65,2.7),('bench',.24,.69,1.0)]),
(2633,'W',.51,.61,.61,-110,5,.27,[]),
(2678,'D',.52,.46,.63,-96,5,.90,[('S',.76,.63,1.7),('W',.19,.59,1.4),('bench',.48,.68,1.3)]),
(2750,'W',.52,.61,.47,-90,14,-.92,[('D',.50,.31,2.4),('S',.74,.65,1.4)]),
(2834,'S',.65,.64,.39,-90,6,.97,[('D',.40,.34,1.8)]),
(2909,'S',.54,.57,.58,-90,6,.96,[('D',.41,.37,1.)])]
cuts=[c[0] for c in json.loads(Path(os.environ['DAD_ART_CUTS']).read_text())]+[2916];assert len(R)==len(cuts)-1
body=set('DSBWYKV')
def get_pts(name):
 obj=r[name];ms=[];d=B.context.evaluated_depsgraph_get()
 for x in [obj,*obj.children_recursive]:
  if x.type=='MESH' and not x.hide_render:
   e=x.evaluated_get(d);ms.append((x,[e.matrix_world@V(v) for v in e.bound_box]))
 q=[p for x,pts in ms for p in pts]
 if not q:return None
 # Body landmark class: retain a real head, torso, each arm/hand and each leg center, measured before camera fit.
 labs=[]
 if name in body:
  for tag,grp in [('head',lambda n:'Head' in n and ('|' in n)),('torso',lambda n:('Torso' in n and 'Torso' not in n.split('/')[-1]) or ('Torso' in n and not 'brace' in n)),('left hand',lambda n:'Left Hand' in n or 'Left Arm' in n),('right hand',lambda n:'Right Hand' in n or 'Right Arm' in n),('left leg',lambda n:'Left Leg' in n),('right leg',lambda n:'Right Leg' in n)]:
   a=next(((x,ps) for x,ps in ms if grp(x.name)),None)
   if a:
    p=sum(a[1],V((0,0,0)))/8;labs.append((tag,p))
  if len(labs)>2:
   # Slight offsets in the torso and head create a 9-ish landmark visibility grid, not one ray.
   for tag,p in labs[:2]:
    labs.append((tag+' offset L',p+V((-.15,0,.06))));labs.append((tag+' offset R',p+V((.15,0,.06))))
 else:
  lo=V([min(p[i] for p in q) for i in range(3)]);hi=V([max(p[i] for p in q) for i in range(3)]);p=(lo+hi)/2;labs=[('object centre',p),('object upper',p+V((0,0,(hi.z-lo.z)*.29)))]
 mid=V([(min(p[i] for p in q)+max(p[i] for p in q))/2 for i in range(3)]);return q,mid,labs
def getproj(p,origin,rt,up,dv):
 t=p-origin;z=-t.dot(dv)
 if z<.05:return (2,2,-1)
 return (.5+t.dot(rt)*lens*aspect/z,.5-t.dot(up)*lens/z,z)
def fit(P0,az,el,x,y,h):
 q,mid,_=P0;az,el=map(math.radians,(az,el));dv=V((math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),math.sin(el)));ro=(-dv).to_track_quat('-Z','Y');rt=ro@V((1,0,0));up=ro@V((0,1,0));ht=max(up.dot(t) for t in q)-min(up.dot(t) for t in q);dist=max(3.0,ht*lens/h);shift=V((0,0,0))
 for k in range(7):
  orig=mid+dv*dist+shift;u=[getproj(t,orig,rt,up,dv) for t in q];l,right,top,bot=min(t[0] for t in u),max(t[0] for t in u),min(t[1] for t in u),max(t[1] for t in u);dist*=max(.66,min(1.5,(bot-top)/h));unit=dist/lens;shift+=rt*((l+right)/2-x)*unit/aspect*.90+up*(y-(top+bot)/2)*unit*.90
 return orig,ro,rt,up,dv,(l,top,right,bot)
def root_of(ob,r0):return ob==r0 or ob in r0.children_recursive
def clear(pt,orig,obj):
 line=pt-orig;d=line.length;di=line.normalized();g=B.context.evaluated_depsgraph_get();cur=orig.copy();left=d+.1
 for i in range(10):
  hit,p,n,idx,o,ma=s.ray_cast(g,cur,di,distance=left)
  if not hit:return True,'none'
  if root_of(o,obj):return True,o.name
  if o.hide_render:
   t=(p-cur).length+.014;left-=t;cur=p+di*.014
   if left<=0:return True,'ignored hidden'
  else:return False,o.name
 return False,'too many hidden objects'
# Search multiple camera directions without moving characters. Numerical source landmarks + evaluated ray evidence determine
# candidate, then each shot uses the same selected direction with the original native movement at its original clock.
records=[];allkeys=[]
for i,(g,who,x,y,h,za,ze,face,secs) in enumerate(R[:5]):
 a,z=cuts[i],cuts[i+1]-1;s.frame_set(g+1);B.context.view_layer.update();main=get_pts(who)
 if main is None:continue
 second={}
 for k,sx,sy,w in secs:
  if k in r:
   q=get_pts(k)
   if q:second[k]=(q,sx,sy,w)
 samples=[]
 for focal in [20,25,30,38,47]:
  lens=focal/36
  for da in [-35,-18,0,18,35]:
   for de in [-6,4,14]:
    az,el=za+da,min(67,max(0,ze+de));orig,ro,rt,up,dv,bbox=fit(main,az,el,x,y,h)
    score=.003*abs(da)+.003*abs(de)+.002*abs(focal-(27 if i<8 else 31));err={}
    for k,(sec,sx,sy,w) in second.items():
     a0,b0,dep=getproj(sec[1],orig,rt,up,dv)
     if dep<0:score+=w*1.0;err[k]=(a0,b0,'behind');continue
     e=math.sqrt((a0-sx)**2+(b0-sy)**2);score+=w*e;err[k]=(round(a0,3),round(b0,3),round(e,3))
     size_h=None
     if k=='fridge':size_h={24:.54,74:.60,260:.52}.get(g)
     if k=='Q':size_h={561:.29,752:.29,1251:.26,1344:.32,1383:.36}.get(g)
     if size_h:
      xy=[getproj(t,orig,rt,up,dv) for t in sec[0]];vh=max(t[1] for t in xy)-min(t[1] for t in xy);score+=1.7*abs(vh-size_h)
    if face is not None and who in body:
     front=r[who].matrix_world.to_quaternion()@V((0,-1,0));score+=1.30*abs(front.normalized().dot(dv)-face)
    samples.append((score,az,el,orig,ro,rt,up,dv,bbox,err,focal))
 # Evaluate occlusion on best 14 compositional candidates plus nominal. Use actual ray to every expected visible landmark.
 tests=[]
 for val in sorted(samples,key=lambda k:k[0])[:18]:
  score,az,el,orig,ro,rt,up,dv,bbox,err,focal=val;lens=focal/36;oc=[];lost=0;nvis=0
  for lab,pt in main[2]:
   xx,yy,zz=getproj(pt,orig,rt,up,dv)
   if not(0<=xx<=1 and 0<=yy<=1):continue
   yes,o=clear(pt,orig,r[who]);oc.append([who,lab,yes,o]);nvis+=1;lost+=not yes
   if not yes:score+=1.15 if 'head' in lab or 'torso' in lab else .78
  for k,(sec,sx,sy,w) in second.items():
   if sx<.045 or sx>.94 or sy<.05 or sy>.94:continue
   pt=sec[1];xx,yy,zz=getproj(pt,orig,rt,up,dv)
   if not(0<=xx<=1 and 0<=yy<=1):score+=w*.68;oc.append([k,'expected in frame',False,'outside']);continue
   yes,o=clear(pt,orig,r[k]);oc.append([k,'centre actual ray',yes,o]);score+=0 if yes else .82*w
   if k in body:
    for lab,t in sec[2][:3]:
     xx,yy,zz=getproj(t,orig,rt,up,dv)
     if not(0<=xx<=1 and 0<=yy<=1):score+=w*.26;continue
     vis,bad=clear(t,orig,r[k]);oc.append([k,lab,vis,bad]);score+=0 if vis else .52*w
  tests.append((score,az,el,orig,ro,rt,up,dv,bbox,err,oc,lost,nvis,focal))
 val=min(tests,key=lambda t:t[0]);_,az,el,*_=val;focal=val[13];lens=focal/36;records.append({'ordinal':g,'primary':who,'selected_az_elev':[az,el],'focal_mm':focal,'primary_bbox':val[8],'source_secondary_centres':[[k,sx,sy] for k,(q,sx,sy,w) in second.items()],'secondary_projection_errors':val[9],'evaluated_landmark_ray_results':val[10],'primary_occlusion_count':val[11],'primary_on_screen_landmark_count':val[12],'candidate_score':val[0],'verified_look':False})
 for f in sorted({a,g,z,(a+z)//2}):
  s.frame_set(f+1);B.context.view_layer.update();pp=get_pts(who)
  if not pp:continue
  p,ro,*_=fit(pp,az,el,x,y,h);allkeys.append((f+1,p,ro.to_euler(),focal))
 print('CAMERA-AUDIT',g,who,az,el,round(val[0],3),'occluded',val[11],'of',val[12],flush=True)
for fc in cam.animation_data.action.fcurves:
 if fc.data_path in ['location','rotation_euler']:
  for pt in list(fc.keyframe_points)[::-1]:
   if pt.co.x<=297:fc.keyframe_points.remove(pt)
if cam.data.animation_data and cam.data.animation_data.action:
 for fc in list(cam.data.animation_data.action.fcurves):
  if fc.data_path=='lens':
   for pt in list(fc.keyframe_points)[::-1]:
    if pt.co.x<=297:fc.keyframe_points.remove(pt)
for f,p,ro,focal in allkeys:
 cam.location=p;cam.rotation_euler=ro;cam.data.lens=focal;cam.keyframe_insert(data_path='location',frame=f);cam.keyframe_insert(data_path='rotation_euler',frame=f);cam.data.keyframe_insert(data_path='lens',frame=f)
for fc in cam.data.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='CONSTANT'
for fc in cam.animation_data.action.fcurves:
 for pt in fc.keyframe_points:pt.interpolation='LINEAR'
s.frame_set(25);B.context.preferences.filepaths.save_version=0;B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R14N.blend'),compress=True,relative_remap=False);(P/'qa/R14N_S01_source-camera-focal-audit.json').write_text(json.dumps(records,indent=2));print('ACTUAL CAMERA AUDIT',len(records),flush=True)

