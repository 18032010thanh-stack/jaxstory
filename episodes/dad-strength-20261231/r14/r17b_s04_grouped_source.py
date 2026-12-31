import bpy as B, math,json,os
from pathlib import Path
from mathutils import Vector as V, Matrix, Quaternion, Euler
from mathutils.bvhtree import BVHTree
P=Path(os.environ['DAD_ART_ROOT']);s=B.context.scene;D=B.data.objects['DAD | R6'];C=s.camera;gr=B.data.objects['DS.fridge grip'];brush=B.data.objects['DS.brush handle'];L=B.data.objects['R14.weak sculpt Left Hand'];R=B.data.objects['R14.weak sculpt Right Hand'];sg=B.data.objects['DS.help sign'];pb=D.pose.bones
cm={}
for o in (L,R,brush,gr):cm[o.name]=sum((v.co for v in o.data.vertices),V((0,0,0)))/len(o.data.vertices)
def centre(o):return o.matrix_world@cm[o.name]
def update():B.context.view_layer.update()
def rotate(b,world_axis,a):
 if abs(a)<1e-6:return
 axis=D.matrix_world.to_quaternion().inverted()@V(world_axis);p=b.head.copy();b.matrix=Matrix.Translation(p)@Matrix.Rotation(a,4,axis)@Matrix.Translation(-p)@b.matrix;update()
def aim(b,o,t):
 inv=D.matrix_world.inverted();p=b.head.copy();a=inv@centre(o)-p;d=inv@V(t)-p
 if a.length>.0001 and d.length>.0001:b.matrix=Matrix.Translation(p)@a.rotation_difference(d).to_matrix().to_4x4()@Matrix.Translation(-p)@b.matrix;update()
def direction(b,w):
 a=b.tail-b.head;d=D.matrix_world.to_quaternion().inverted()@V(w)
 if a.length>.001 and d.length>.001:
  p=b.head.copy();b.matrix=Matrix.Translation(p)@a.rotation_difference(d).to_matrix().to_4x4()@Matrix.Translation(-p)@b.matrix;update()
def shoulder(n):return D.matrix_world@pb[n+' Arm'].head
legs=[B.data.objects['R14.weak slim Left leg display'],B.data.objects['R14.weak slim Right leg display']]
def physical_parts(allbody=False):return [o for o in D.children_recursive if o.type=='MESH' and not o.hide_render] if allbody else legs
def floor(allbody=False):
 z=10000
 for o in physical_parts(allbody):
  m=o.matrix_world;z=min(z,min((m@v.co).z for v in o.data.vertices))
 D.location.z+=.025-z;update();return z
def smooth(u):u=min(1,max(0,u));return u*u*(3-2*u)
def start(f,loc,yaw,rootpitch=0,torlean=0,headlean=0):
 s.frame_set(f+1);D.location=loc;D.rotation_euler=(rootpitch,0,yaw)
 for n in ('Root','Torso','Head','Left Arm','Right Arm','Left Hand','Right Hand','Left Leg','Right Leg'):
  pb[n].rotation_quaternion=(1,0,0,0)
 update();fw=D.matrix_world.to_quaternion()@V((0,-1,0));flat=V((fw.x,fw.y,0)).normalized();axis=V((0,0,1)).cross(flat).normalized()
 if torlean:rotate(pb['Torso'],axis,torlean)
 if headlean:rotate(pb['Head'],axis,headlean)
 return flat,axis
def key():
 D.keyframe_insert('location',frame=s.frame_current);D.keyframe_insert('rotation_euler',frame=s.frame_current)
 for n in ('Root','Torso','Head','Left Arm','Right Arm','Left Hand','Right Hand','Left Leg','Right Leg'):
  pb[n].keyframe_insert('rotation_quaternion',frame=s.frame_current)
def exact(o):
 e=o.evaluated_get(B.context.evaluated_depsgraph_get());m=e.to_mesh();a=[e.matrix_world@v.co for v in m.vertices];f=[p.vertices[:] for p in m.polygons];e.to_mesh_clear();return a,f
def surface(a,b):
 v,_=exact(a);q,f=exact(b);tree=BVHTree.FromPolygons(q,f);return min(tree.find_nearest(p)[3] for p in v)
# S03 source g537..860, native scene1/2 frozen raw. Five source views: shield / kicks / bounce / eat / goal safe.
Son=B.data.objects['Son'];Bro=B.data.objects['Brother'];Y=B.data.objects['Baby'];K=B.data.objects['Student Blond'];Vendor=B.data.objects['Student White'];ball=B.data.objects['DS.soccer ball'];sg=B.data.objects['DS.back sign'];pole=B.data.objects['DS.back sign pole'];tor=B.data.objects['R14.weak sculpt Torso'];ids=[1,5,8,14,16,17,18,20,23,25,39,44,47,52,59,88,98,99,102,121,133,137,116,95]
def expr(name,i,f):
 m=B.data.materials['DS.Native Misc '+name];v=next(n for n in m.node_tree.nodes if n.type=='MAPPING').inputs['Location'];j=ids.index(i);v.default_value=(j%6/6,(3-j//6)/4,0);v.keyframe_insert('default_value',frame=f+1)
def move(o,p,yaw,f):o.location=p;o.rotation_euler=(0,0,yaw);o.keyframe_insert('location',frame=f+1);o.keyframe_insert('rotation_euler',frame=f+1);update()
def geo(o):
 e=o.evaluated_get(B.context.evaluated_depsgraph_get());m=e.to_mesh();a=[e.matrix_world@v.co for v in m.vertices];fs=[p.vertices[:] for p in m.polygons];e.to_mesh_clear();return a,fs
def mesh(o):return geo(o)[0]
def cent(o):v=mesh(o);return sum(v,V())/len(v)
def tree(o):v,f=geo(o);return BVHTree.FromPolygons(v,f)
def ep(root,n):return next(o for o in root.children if o.type=='EMPTY' and (root.name+' '+n)==o.name.split('.')[0])
def palm(root,n):
 o=ep(root,n+' Arm');h=B.data.objects[root.name+' | '+n+' Arm'];a=mesh(h);p=o.matrix_world.translation;q=sorted(a,key=lambda v:(v-p).length,reverse=True)[:max(1,len(a)//3)];return sum(q,V())/len(q)
def aimcast(root,n,t):
 o=ep(root,n+' Arm');p=o.matrix_world.translation.copy();a=palm(root,n)-p;b=V(t)-p
 if a.length>.01 and b.length>.01:o.matrix_world=Matrix.Translation(p)@a.rotation_difference(b).to_matrix().to_4x4()@Matrix.Translation(-p)@o.matrix_world;o.keyframe_insert('rotation_quaternion',frame=s.frame_current);update()
def leg(root,n,x):
 o=ep(root,n+' Leg');o.rotation_quaternion=Euler((math.radians(x),0,0),'XYZ').to_quaternion();o.keyframe_insert('rotation_quaternion',frame=s.frame_current);update()
def ground_cast(root,f):
 z=min(v.z for n in ['Left','Right'] for v in mesh(B.data.objects[root.name+' | '+n+' Leg']));root.location.z+=.06-z;root.keyframe_insert('location',frame=f+1);update()
def arms_out(root,amount=1):
 fw=root.matrix_world.to_quaternion()@V((0,-1,0));r=root.matrix_world.to_quaternion()@V((1,0,0))
 for n,sgn in [('Left',-1),('Right',1)]:
  p=ep(root,n+' Arm').matrix_world.translation;aimcast(root,n,p+r*(sgn*1.78*amount)+fw*.35+V((0,0,.02)))
def arm_low(root):
 for n in ['Left','Right']:
  p=ep(root,n+' Arm').matrix_world.translation;aimcast(root,n,p+V((0,0,-1.9)))


M=B.data.objects['Mom'];Tor=B.data.objects['R14.weak sculpt Torso'];DA=B.data.objects['R14.weak sculpt Left Arm'];DL=B.data.objects['R14.weak sculpt Right Arm'];MH=B.data.objects['Mom | Head'];MA=B.data.objects['Mom | Left Arm'];brushRoot=B.data.objects['R17 exact recurring toothbrush'];s.frame_set(861);update();prev=D.location.copy()
def co(a,b):av,af=geo(a);bv,bf=geo(b);return len(BVHTree.FromPolygons(av,af).overlap(BVHTree.FromPolygons(bv,bf)))
# True source Dad weak long arms: S01 basis is genuinely slender; R15 key is thicker. Use source-specific blend (rig unchanged).
for n,v in [('Torso',.45),('Left Arm',.15),('Right Arm',.15)]:
 k=B.data.objects['R14.weak sculpt '+n].data.shape_keys.key_blocks['R15 S02 source visible sculpt']
 for g,x in ((861,v),(1226,v),(1227,0)):k.value=x;k.keyframe_insert('value',frame=g+1)
# Local dark-copper actual source hair (no global grade/black changes).
h=B.data.objects['Pal Hair | 63690008']
for m in set(z.material for z in h.material_slots if z.material):
 bs=m.node_tree.nodes.get('Principled BSDF');i=bs.inputs['Base Color']
 if i.is_linked:
  nt=m.node_tree;source=i.links[0].from_socket;q=nt.nodes.new('ShaderNodeMixRGB');q.name='R17B dark copper source hair local';q.blend_type='MULTIPLY';q.inputs[0].default_value=1;q.inputs[2].default_value=(.62,.83,1.0,1);nt.links.new(source,q.inputs[1]);nt.links.new(q.outputs[0],i)
# Source no real eyeglass rims. Keep only the correctly attached source ink face.
for o in M.children_recursive:
 if o.name.startswith('Mom optical rims') or o.name in ('Link.006','Link.007','Link.008'):
  for g,v in ((860,False),(861,True),(1226,True),(1227,False)):o.hide_render=v;o.keyframe_insert('hide_render',frame=g+1)
  for fc in o.animation_data.action.fcurves:
   for k in fc.keyframe_points:k.interpolation='CONSTANT'
# Native fixed-length block rest shoulders give source straight rectangular sleeves; no distorted V stance.
def restarm(root,n):
 o=ep(root,n+' Arm');o.rotation_quaternion=(1,0,0,0);o.keyframe_insert('rotation_quaternion',frame=s.frame_current);update()
# Same scene source initial medium: Mom takes two brisk steps then stops; Dad enters only from screen-right, never behind her head.
for g in range(861,906):
 s.frame_set(g+1);u=smooth((g-861)/20);move(M,(177.0+2.8*u,3.3-1.42*u,3.05),math.radians(58+32*u),g);step=math.sin((g-861)*.44)*(1-smooth((g-871)/9));leg(M,'Left',-28*step);leg(M,'Right',28*step);ground_cast(M,g)
 for n in ('Left','Right'):restarm(M,n)
 # Keep source same Dad and sign rig, scene cut starts off-camera right then Dad walks in toward her.
 v=smooth((g-861)/44);delta=V((10.65,-6.7,0))*(1-v);D.location+=delta;sg.location+=delta;D.keyframe_insert('location',frame=g+1);sg.keyframe_insert('location',frame=g+1)
 move(Bro,(180.7,4.86,2.76),math.radians(18),g);ground_cast(Bro,g)
 if g>=873:
  Son.location.x-=1.85;Son.location.y+=.75;Son.keyframe_insert('location',frame=g+1)
# Source woman's CAMERA-NEAR LEFT sleeve approaches and strikes lower Dad torso, not unreachable extended arm.
rec=[]
for g in range(906,1000):
 s.frame_set(g+1);update();restarm(M,'Right');restarm(M,'Left')
 # Remove old far-arm failed shove displacement; source Mom rooted left.
 if g<978 or g>980:
  M.location.x=179.80+.42*smooth((g-966)/12)*(1-smooth((g-978)/12));M.location.y=1.88;M.keyframe_insert('location',frame=g+1);update()
 fw=M.matrix_world.to_quaternion()@V((0,-1,0));sh=ep(M,'Left Arm').matrix_world.translation
 if 906<=g<952:aimcast(M,'Left',sh+fw*1.65+V((0,0,.65)))
 elif 966<=g<978:
  u=smooth((g-966)/11);aimcast(M,'Left',sh+fw*(1.82*u)+V((0,0,.48*u-1.9*(1-u))))
 elif 978<=g<=980:
  # Solve actual near-palm ↔ lower torso mesh with bounded position search, no body/torso penetration.
  cand=[];obj=ep(M,'Left Arm');orig=M.location.copy();origin_q=obj.rotation_quaternion.copy()
  for dx in [0,.25,.50,.75,1,.1,-.2]:
   for dy in [0,-.25,.25]:
    M.location=(179.90+dx,1.88+dy,orig.z);obj.rotation_quaternion=origin_q;update()
    p=ep(M,'Left Arm').matrix_world.translation;q=tree(Tor).find_nearest(p+V((2.0,.10,.30)))[0];aimcast(M,'Left',q);cnt=co(MA,Tor);body=co(B.data.objects['Mom | Torso'],Tor)
    gap=surface(MA,Tor);score=(0 if cnt else 30)+body*2+max(0,cnt-18)*.18+gap*12+abs(dx)*.2+abs(dy)*.3;cand.append((score,M.location.copy(),obj.rotation_quaternion.copy(),cnt,body,gap))
  score,pos,rot,cnt,body,gap=min(cand,key=lambda p:p[0]);M.location=pos;obj.rotation_quaternion=rot;M.keyframe_insert('location',frame=g+1);obj.keyframe_insert('rotation_quaternion',frame=g+1);update()
 elif 981<=g<=999:
  a=1-smooth((g-981)/13);aimcast(M,'Left',sh+fw*(1.82*a)+V((0,0,.44*a-1.9*(1-a))))
 if 972<=g<=990:rec.append({'ordinal':g,'mom_near_left_arm_vs_dad_torso':co(MA,Tor),'mom_body_vs_dad_body':co(B.data.objects['Mom | Torso'],Tor),'dad_grip_pole':co(L,pole)})
# Source Dad physically flies clear of S02 hedge, then rotates almost horizontal by source g1026, no camera fake.
for g in range(981,1000):
 s.frame_set(g+1);u=1.2*math.sin(math.pi*(g-981)/61);D.location.y-=u;sg.location.y-=u;D.keyframe_insert('location',frame=g+1);sg.keyframe_insert('location',frame=g+1)
def pose_dad(g):
 if g<978:
  a=smooth((g-861)/44);p=prev.lerp(V((183.55,1.88,.75)),a);yaw=-math.pi/2;fw,axis=start(g,p,yaw,0,0,0)
  wave=.22*math.sin((g-861)*.35)*(1-smooth((g-893)/12));direction(pb['Left Leg'],V((0,0,-1))+fw*wave);direction(pb['Right Leg'],V((0,0,-1))-fw*wave);floor()
  # Source forward both palms, sign held left. Ease from entry raised sign into source horizontal arm direction.
  a=smooth((g-861)/35);aim(pb['Left Arm'],L,shoulder('Left')+fw*(2.55+.25*a)+V((0,0,1.15*(1-a)+.06)));aim(pb['Right Arm'],R,shoulder('Right')+fw*2.7+V((0,0,.02)))
 elif g<1000:
  a=smooth((g-978)/22);p=V((183.55+.80*a,1.88-.32*a,.75));fw,axis=start(g,p,-math.pi/2,-.44*a,0,.09*a)
  direction(pb['Left Leg'],V((0,0,-1))+V((.12*a,0,0)));direction(pb['Right Leg'],V((0,0,-1))+V((-.07*a,0,0)));floor(True);D.location.z+=1.02*a;update()
  aim(pb['Left Arm'],L,shoulder('Left')+fw*(2.40*(1-a))+V((0,0,.35+2.1*a)));aim(pb['Right Arm'],R,shoulder('Right')+fw*(2.45*(1-a))+V((0,0,.3+2.1*a)))
 else:
  a=smooth((g-1000)/42);ar=smooth((g-1000)/26);p=V((184.35-2.65*a,1.56-3.14*a-1.2*math.sin(math.pi*min(1,max(0,(g-981)/61))),.75));fw,axis=start(g,p,-math.pi/2,-.44-(math.pi/2-.44)*ar,0,.09*(1-a));direction(pb['Left Leg'],D.matrix_world.to_quaternion()@V((0,0,-1)));direction(pb['Right Leg'],D.matrix_world.to_quaternion()@V((0,0,-1)))
  floor(True);D.location.z+=1.02*(1-a);update();ch=cent(Tor)
  ltar=(shoulder('Left')+V((0,0,2.7))).lerp(ch+V((-1.30,.25,.40)),a)
  aim(pb['Left Arm'],L,ltar)
  bru=smooth((g-1141)/10)*(1-smooth((g-1182)/8));rtar=(shoulder('Right')+V((0,0,2.7))).lerp(ch+V((-.5,-.80,.62+2.3*bru)),a)
  aim(pb['Right Arm'],R,rtar);floor(True);D.location.z+=1.02*(1-a);update()
 key();expr('Dad',16 if g<978 else 20 if g<=1009 else 116,g)
 # Real physical board is still tied to same palm and pole, then lies face-up across chest.
 t=smooth((g-987)/52);qr=Euler((.10,-.34,-.13),'XYZ').to_quaternion().slerp(Euler((-math.pi/2,0,-math.pi/2),'XYZ').to_quaternion(),t);sg.rotation_euler=qr.to_euler();sg.location=centre(L)-qr@V((0,0,1.55));sg.keyframe_insert('location',frame=g+1);sg.keyframe_insert('rotation_euler',frame=g+1);update()

for g in range(1000,1048):pose_dad(g)
# Source body lies on grass. Sign plane actually above chest, still exact pole touching left hand; text no mesh penetration.
def brushkey(g,p,r):
 brushRoot.location=p;brushRoot.rotation_euler=r;brushRoot.keyframe_insert('location',frame=g+1);brushRoot.keyframe_insert('rotation_euler',frame=g+1)
drop=None;brushAudit=[]
for g in range(1033,1227):
 s.frame_set(g+1);update()
 # Match source sign face-up and visibly resting on chest. Use actual evaluated top, not arbitrary z offsets.
 qr=sg.rotation_euler.to_quaternion()
 if g>=1044:
  for i in range(6):
   tmax=max(v.z for v in mesh(Tor));q=centre(L);gmin=min(v.z for v in mesh(B.data.objects['DS.back sign face']));need=tmax+.025-gmin
   if need<.012:break
   aim(pb['Left Arm'],L,q+V((0,0,need+.07)));pb['Left Arm'].keyframe_insert('rotation_quaternion',frame=g+1);sg.location=centre(L)-qr@V((0,0,1.55));sg.keyframe_insert('location',frame=g+1);update()
 if 1143<=g<=1180:
  a=smooth((g-1143)/8);ch=cent(Tor);sh=shoulder('Right');p=centre(R).lerp(sh+V((-.6,.28,3.45)),a);aim(pb['Right Arm'],R,p);pb['Right Arm'].keyframe_insert('rotation_quaternion',frame=g+1);update();p=centre(R)+V((0,0,.60));ro=Euler((0,math.pi/2,-.08),'XYZ');brushkey(g,p,ro);drop=(p.copy(),ro.copy())
 elif 1181<=g<=1191:
  u=smooth((g-1181)/7);hp=cent(B.data.objects['R6 | Head']);p=drop[0].lerp(hp+V((.10,-.12,.55)),u)+V((0,0,.25*math.sin(math.pi*u)));brushkey(g,p,drop[1])
 for n in ('Left','Right'):restarm(M,n)
 if g in [1044,1125,1143,1150,1155,1179,1181,1187,1191]:
  q=B.data.objects['R17 outdoor DS.brush handle'];brushAudit.append({'ordinal':g,'sign_board_vs_dad_torso':co(B.data.objects['DS.back sign face'],Tor),'sign_left_pole':co(L,pole),'brush_handle_right_palm':co(q,R),'brush_handle_head':co(q,B.data.objects['R6 | Head'])})
# Source narrator by real original bench, black hoodie not grey, ball on grass at his right. No Brother foreground blocking.
for g in range(1048,1084):
 s.frame_set(g+1);move(Son,(171.50,-3.7,2.76),math.radians(172),g);ground_cast(Son,g);restarm(Son,'Right');sh=ep(Son,'Left Arm').matrix_world.translation;rr=Son.matrix_world.to_quaternion()@V((1,0,0));fw=Son.matrix_world.to_quaternion()@V((0,-1,0));aimcast(Son,'Left',sh-rr*1.68+fw*.30+V((0,0,.22)));ball.location=(169.6,-5.15,.40);ball.keyframe_insert('location',frame=g+1)
# Source final woman's arms rest naturally vertical (actual native rig stock), same source blue/white.
for g in range(1192,1227):
 s.frame_set(g+1);restarm(M,'Left');restarm(M,'Right')
# Restore source green/red ladder rungs: keep actual authored native geometry.
m=B.data.materials.new('R17B source red ladder rungs');m.diffuse_color=(.70,.035,.026,1);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.52,.028,.02,1);b.inputs['Roughness'].default_value=.75
for o in B.data.objects:
 if o.name.startswith('DS.ladder rung'):
  for z in o.material_slots:z.link='OBJECT';z.material=m
def bounds(root):
 d=B.context.evaluated_depsgraph_get();v=[]
 for o in [root]+list(root.children_recursive):
  if o.type=='MESH' and not o.hide_render:
   e=o.evaluated_get(d);v.extend(e.matrix_world@V(c) for c in e.bound_box)
 return v
def groupfit(g,roots,az,el,h,x,y,foc,wmax=.96):
 s.frame_set(g+1);update();q=[v for root in roots for v in bounds(root)];mid=V([(min(p[k] for p in q)+max(p[k] for p in q))/2 for k in range(3)]);a,e=map(math.radians,(az,el));dv=V((math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e)));rot=(-dv).to_track_quat('-Z','Y');rt=rot@V((1,0,0));up=rot@V((0,1,0));lens=foc/36;dist=max(3,(max(up.dot(p) for p in q)-min(up.dot(p) for p in q))*lens/h);shift=V()
 for i in range(10):
  org=mid+dv*dist+shift;pr=[]
  for p in q:
   t=p-org;z=max(.5,-t.dot(dv));pr.append((.5+t.dot(rt)*lens*1.7777778/z,.5-t.dot(up)*lens/z))
  l,r,t,b=min(v[0] for v in pr),max(v[0] for v in pr),min(v[1] for v in pr),max(v[1] for v in pr)
  dist*=max(.6,min(1.6,max((b-t)/h,(r-l)/wmax)));unit=dist/lens;shift+=rt*((l+r)/2-x)*unit*.5625*.9+up*(y-(t+b)/2)*unit*.9
 return org,rot.to_euler(),foc
def at(g,p,look,l):
 return(g,V(p),(V(look)-V(p)).to_track_quat('-Z','Y').to_euler(),l)

keys=[]
def k(g,*args):keys.append((g,*groupfit(g,*args)))
for g in (861,880,905):k(g,[M],-66,7,.45,.47,.49,24,.90)
p,r,l=groupfit(928,[D,M],-128,5,.68,.50,.57,23,.94);keys +=[(906,p,r,l),(951,p,r,l)]
p,r,l=groupfit(960,[D,M],-125,9,.60,.51,.56,22,.95);keys +=[(952,p,r,l),(999,p,r,l)]
for g in (1000,1014,1028,1047):k(g,[D],-112,15,.58,.44,.62,21,1.05)
p,r,l=groupfit(1065,[Son],82,7,.59,.48,.58,26,.98);keys +=[(1048,p,r,l),(1083,p,r,l)]
p,r,l=groupfit(1100,[D,M,Son,Bro],-90,47,.65,.52,.53,22,1.07);keys +=[(1084,p,r,l),(1124,p,r,l)]
# Source close overhead excludes legs, follows exact head/chest/sign and upright actual brush.
p,r,l=groupfit(1155,[Tor,B.data.objects['R6 | Head'],sg,R,brushRoot],-100,46,.61,.49,.57,26,.97);keys +=[(1125,p,r,l),(1191,p,r,l)]
for g,h in [(1192,.57),(1226,.70)]:k(g,[M],-81,8,h,.48,.55,25,.94)
for a,paths in [(C.animation_data.action,('location','rotation_euler')),(C.data.animation_data.action,('lens',))]:
 for fc in a.fcurves:
  if fc.data_path in paths:
   for q in list(fc.keyframe_points)[::-1]:
    if 862<=q.co.x<=1227:fc.keyframe_points.remove(q)
for g,p,r,l in keys:C.location=p;C.rotation_euler=r;C.data.lens=l;C.keyframe_insert('location',frame=g+1);C.keyframe_insert('rotation_euler',frame=g+1);C.data.keyframe_insert('lens',frame=g+1)
for a in [C.animation_data.action,C.data.animation_data.action]:
 for fc in a.fcurves:
  for q in fc.keyframe_points:
   if 862<=q.co.x<=1227:q.interpolation='LINEAR'
(P/'qa/R17B_S04_source_physical.json').write_text(json.dumps({'push':rec,'brush_sign':brushAudit},indent=2))
s.frame_set(1227);B.context.preferences.filepaths.save_version=0;B.ops.file.pack_all();B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R17B_S04.blend'),compress=True,relative_remap=False)
