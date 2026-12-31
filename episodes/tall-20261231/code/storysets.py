# Episode-only storyboard sets & practical props. All angles in one logical scene share these objects.
from episode import *
import struct
def school(p,open_window=False):
 root=emp('School, Gym and class / one continuous world',p)
 # No front panel across the scene opening: ceiling and windows line up across exterior/interior cuts.
 w,d,h=15,8,5.3
 cube('Floor slab',(0,0,.18),(w,d,.36),'bd9274',root,.08)
 for name,loc,dim in [('Back',(0,d/2,2.65),(w,.30,h)),('Left',(-w/2,0,2.65),(.30,d,h)),('Right',(w/2,0,2.65),(.30,d,h))]:cube(name+' red-brick structural wall',loc,dim,'a9483d',root)
 for z in [.55,2.6,4.75]:
  cube('Front horizontal brick course',(0,-d/2,z),(w,.32,.70),'ab493f',root)
 for xx in [-7.2,-5.1,-3,-.94,1.0,3.1,5.2,7.24]:
  cube('Bay pier',(xx,-d/2,2.65),(.35,.36,h),'b55849',root)
 for i in range(7):
  x=-6.13+i*2.03
  for z in [1.50,3.69]:
   if open_window and i==2 and z>3:
    for dx in [-.81,.81]:cube('Open casement jamb',(x+dx,-4.08,z),(.11,.18,1.14),'f5ddb2',root)
    for dz in [-.54,.54]:cube('Open casement rail',(x,-4.08,z+dz),(1.7,.18,.10),'f5ddb2',root)
    continue
   cube('Stone window surround',(x,-4.08,z),(1.65,.18,1.14),'f5ddb2',root,.03)
   cube('Blue classroom glazing',(x,-4.191,z),(1.47,.08,.97),'5799b3',root,.022)
   cube('Window middle rail',(x,-4.246,z),(1.47,.02,.033),'c6dde0',root)
 for k in range(13):
  z=.26+.394*k
  for side in [0,1]:
   if z<.9 or z>4.4 or 2.23<z<2.96:
    cube('Mortar band',(0,-4.183,z),(14.95,.013,.019),'ce7964',root)
    for j in range(8):
     x=-7+j*1.88+(k%2)*.94
     if x<7.4:cube('Mortared bond',(x,-4.186,z+.18),(.03,.012,.37),'c47b67',root)
 roof=emp('School removable roof',(0,0,5.31),root)
 cube('Roofline cornice',(0,0,.025),(15.7,8.5,.28),'ece0bc',roof,.05)
 wedge('Roof cap',(0,0,.16),(15.7,8.5,1.43),'53616b',roof)
 for x in [-5.7,5.3]:
  cube('Vent curb',(x,1.1,.73),(.40,.53,.61),'9b6e5b',roof,.025)
  cube('Rain cap',(x,1.1,1.08),(.57,.65,.11),'e1c49b',roof)
 # School sign and analog clock are actual props, not captions.
 cube('School lintel',(0,-4.24,4.62),(5,.11,.54),'f4e8ca',root,.035);text3('Campus name',(0,-4.32,4.62),'OAK PARK SCHOOL',.38,'623c32',root)
 for i in range(3):
  for j in range(2):
   x=-4+i*3.1;y=-.6+j*2.3
   cube('School desk',(x,y,1.17),(1.90,.91,.13),'d5a271',root,.04)
   for dx in [-.76,.76]:
    for dy in [-.31,.31]:cube('Square desk leg',(x+dx,y+dy,.67),(.08,.08,1.03),'526675',root)
   cube('Student chair',(x,y+.79,.71),(.84,.75,.12),'73a8a3',root,.04)
   cube('Chair back',(x,y+1.14,1.19),(.84,.10,.79),'73a8a3',root,.035)
 quiz=cube('Quiz board',(.2,3.79,3.0),(5.45,.12,2.50),'edf1df',root,.065)
 text3('Actual classroom quiz header',(.2,3.70,3.57),'POP QUIZ!',.57,'a73736',root)
 text3('Actual classroom quiz problems',(.2,3.69,2.68),'3 × 6 = ?\n12 + 30 = ?',.41,'244b5b',root)
 return root,roof
def sedan(p):
 e=emp('Dark green sedan',p)
 cube('Front and rear body',(0,0,.63),(4.30,1.78,.67),'285f51',e,.18);cube('Roofed cabin',(.12,0,1.09),(2.59,1.55,.69),'3e7868',e,.21)
 cube('Wide glazed rear hatch',(1.05,0,1.443),(.63,1.36,.055),'a4c5cd',e,.035);cube('Wide glazed front hatch',(-.77,0,1.447),(.64,1.36,.055),'94bdc9',e,.035)
 for s in [-1,1]:
  for x in [-.42,.64]:cube('Car side window',(x,s*.771,1.20),(.94,.035,.39),'81b0b8',e,.05)
  for x in [-1.33,1.34]:
   cyl('Tyre',(x,s*.86,.45),.41,.22,'252830',e,24,(90,0,0));cyl('Wheel rim',(x,s*.996,.45),.22,.03,'cac9bf',e,20,(90,0,0))
  cube('Side chrome molding',(0,s*.897,.71),(3.93,.032,.051),'b5b3a6',e)
 cube('Hood',(-1.45,0,.96),(1.18,1.60,.15),'4a8d74',e,.08)
 for y in [-.63,.63]:
  cube('Car headlight',(-2.16,y,.70),(.045,.31,.19),'ede3b3',e,.026)
 return e
def pool(p):
 e=emp('Back garden pool',p);w,d=9.3,6.8
 cube('Pool basin',(0,0,-.14),(w+.39,d+.4,.35),'adc2bd',e,.12)
 water=cube('Satin swimming pool surface',(0,0,.068),(w,d,.035),'3f9fbd',e,.06)
 for yy in [-1,1]:cube('White stone coping',(0,yy*d/2,.17),(w+.49,.39,.24),'dfd8ba',e,.06)
 for xx in [-1,1]:cube('White stone coping',(xx*w/2,0,.17),(.39,d+.35,.24),'dfd8ba',e,.06)
 for i in range(11):
  for j in range(3):
   x=-4.15+i*.82;yy=-2.25+j*2.1+.15*sin(i*1.6+j);r=cube('Water surface ripple glint',(x,yy,.093),(.30+.24*(j%2),.024,.008),'71b8c6',e);r.rotation_euler.z=R((i*7)%12)
 for x in [2.48,3.18]:
  rod('Pool ladder handrail',(x,2.9,0),(x,2.9,.77),.055,'d6c9a9',e);rod('Ladder top',(x,2.9,.77),(x,3.53,.78),.055,'d6c9a9',e)
 return e
def spoon(a):
 # Use actual CC0 Kenney utensil-spoon mesh. Dry normalized coordinates retain original spoon geometry.
 imp=Path(os.getenv('EP_SPOON',str(P/'native/cc0-utensil-spoon.glb')))
 before=set(b.data.objects);b.ops.import_scene.gltf(filepath=str(imp));obs=set(b.data.objects)-before;me=[o for o in obs if o.type=='MESH']
 co=[(o.matrix_world@v.co) for o in me for v in o.data.vertices];rng=[(min(v[i] for v in co),max(v[i] for v in co)) for i in range(3)];axis=sorted(range(3),key=lambda i:rng[i][1]-rng[i][0]);zs,xs,ys=axis;span=rng[ys][1]-rng[ys][0];center=(rng[ys][1]+rng[ys][0])/2
 def extent(low):
  a=[v[xs] for v in co if (v[ys]<center)==low];return max(a)-min(a)
 bowl_low=extent(True)>extent(False); sg=1 if bowl_low else -1; handle=rng[ys][1 if bowl_low else 0]
 e=emp('Actual metal breakfast spoon',(.49,-.27,-1.38),a['j']['Right Arm'])
 for o in me:
  da=o.data.copy()
  for v in da.vertices:
   q=o.matrix_world@v.co;v.co=((q[xs]-(rng[xs][0]+rng[xs][1])/2)*1.84/span,(q[ys]-handle)*sg*1.84/span,(q[zs]-(rng[zs][0]+rng[zs][1])/2)*1.84/span)
  da.materials.clear();da.materials.append(mat('b7cbd2'));obj('Kenney utensil-spoon',da,(0,0,0),e)
 for o in obs:b.data.objects.remove(o,do_unlink=True)
 bowl=emp('Physical concave spoon bowl',(0,-1.48,.02),e);return e,bowl
def point(f,o,offset=(0,0,0)):S.frame_set(f);return o.matrix_world@V(offset)
def tfr(t):return round(t*60)+1
def locpose(a,t,p,yaw=0):actpos(a,t,p,yaw)
def school_sign(p):
 e=emp('Teachers homework placard',p);cube('Birch wood staff',(0,0,1.1),(.13,.11,2.20),'986a3e',e,.022);cube('Painted notice',(0,0,2.16),(2.70,.15,1.17),'f4e3bd',e,.045);cube('Thin red trim',(0,-.082,2.16),(2.62,.018,1.09),'934338',e,.02);cube('Inner notice face',(0,-.097,2.16),(2.55,.018,1.02),'fff1d1',e,.018);text3('Deadline painted onto actual sign',(0,-.116,2.15),'HOMEWORK\nDUE FRIDAY',.38,'8f2c2a',e);return e
def shotseq(frames,base,rows,creative,alternate):
 data=alternate if creative else rows
 use=frames if not creative or len(frames)==len(data) else [round(i*(frames[-1]-frames[0]+45)/len(data))+frames[0] for i in range(len(data))]
 for i,(f,row) in enumerate(zip(use,data)):
  foc,offset,lens,name=row
  end=(use[i+1]-base-1)/60 if i+1<len(use) else (int(os.environ['EP_FRAMES'])-1)/60
  t=(f-base)/60; d=max(0.01,end-t); drift=(.17 if creative else .045);loc=V(offset);move=V((drift*loc.length*.25,0,0))
  cut(t,name,foc,offset,lens,end,V(foc)+move*.25,loc*.97+move)
def g_actor(x=0,y=5.9,z=.13,yaw=0):
 g=actor('Lead','PD_SON_JUDGE',5.35,x,y,z,yaw);return g
def carry_actor(a,anchor,start,stop,offset=(0,0,0),world_extra=(0,0,0),yaw=0):
 # Sample every actual frame to keep rigid native grips physically locked, incl. release-frame witness.
 for f in range(tfr(start),tfr(stop)+1):
  S.frame_set(f);q=anchor.matrix_world@V(offset)+V(world_extra);pos(a['base'],(f-1)/60,q,'LINEAR')
def wardrobe_color(a,hexes,tag):
 # Permanent tag for a story-specific NEW secondary character; no body geometry, pivot or rig proportions replaced.
 for o in a['root'].children_recursive:
  if o.type!='MESH':continue
  nm=o.name.lower()
  if 'hair' in nm:co=hexes.get('hair')
  elif '| torso' in nm or '| right arm' in nm or '| left arm' in nm:co=hexes.get('top')
  elif '| right leg' in nm or '| left leg' in nm:co=hexes.get('pants')
  else:co=None
  if co:
   o.data=o.data.copy();o.data.materials.clear();o.data.materials.append(mat(co))
 a['base']['stable_episode_variant']=tag
def orient_weld(joint,child,aim,t):
 # Source rigid pivot: rotate its complete original local orientation about the real shoulder.
 S.frame_set(tfr(t));b.context.view_layer.update();O=joint.matrix_world.translation;old=child.matrix_world.translation-O;des=V(aim)-O
 if min(old.length,des.length)<1e-7:return
 dq=old.normalized().rotation_difference(des.normalized());qw=joint.matrix_world.to_quaternion();q0=joint.rotation_quaternion.copy() if joint.rotation_mode=='QUATERNION' else joint.rotation_euler.to_quaternion();newq=q0@qw.inverted()@dq@qw;joint.rotation_mode='QUATERNION';key(joint,t,'rotation_quaternion',newq);S.frame_set(tfr(t));b.context.view_layer.update()
def two_link_meal(a,sp,tip,when):
 from math import sqrt
 arm=a['j']['Right Arm'];S.frame_set(tfr(when));b.context.view_layer.update();O=arm.matrix_world.translation.copy();G=sp.matrix_world.translation.copy();K=tip.matrix_world.translation.copy();M=a['j']['Head'].matrix_world@V((.12,-.55,.42))
 n=(M-O).normalized();L1=(G-O).length;L2=(K-G).length;dist=max(abs(L1-L2)+1e-3,min((M-O).length,L1+L2-1e-3));along=(L1**2-L2**2+dist**2)/(2*dist);height=sqrt(max(0,L1**2-along**2));pole=V((.7,-1.0,.08));perp=(pole-pole.dot(n)*n).normalized()
 orient_weld(arm,sp,O+n*along+perp*height,when);orient_weld(sp,tip,M,when)
 print('MOUTH_UTENSIL_DISTANCE',when,round((tip.matrix_world.translation-M).length,4))
def track_motion(marker,lo,hi,focus,offset,lens=None):
 cam=marker.camera
 for f in list(range(lo,hi+1,4))+[hi]:
  S.frame_set(f);b.context.view_layer.update();u=(f-lo)/max(1,hi-lo);aim=V(focus(f,u));off=V(offset(f,u) if callable(offset) else offset);location=aim+off
  pos(cam,(f-1)/60,location,'LINEAR');key(cam,(f-1)/60,'rotation_euler',(aim-location).to_track_quat('-Z','Y').to_euler(),'LINEAR')
  if lens:cam.data.lens=lens;cam.data.keyframe_insert('lens',frame=f)
def torus_prop(n,center,r,thick,finish,pa=None):
 vs=[];fs=[];A=30;B=8
 for i in range(A):
  phi=2*pi*i/A
  for j in range(B):
   eta=2*pi*j/B;rad=r+thick*cos(eta);vs.append((rad*cos(phi),rad*sin(phi),thick*sin(eta)));fs.append((i*B+j,((i+1)%A)*B+j,((i+1)%A)*B+(j+1)%B,i*B+(j+1)%B))
 return obj(n,geom(n,vs,fs,finish),center,pa)
