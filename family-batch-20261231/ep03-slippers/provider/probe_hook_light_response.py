"""No render: actual source-visible material receiver geometry and direct incident light bracket.
Computes Lambertian direct geometric proxies, not Cycles pixels or RGB promise. Preserves source canonical cloth.
"""
import bpy as b,sys,hashlib,json,math
from pathlib import Path
from mathutils import Vector as V
S=b.context.scene;O=S.objects;out=Path(sys.argv[-1]);S.frame_set(0);b.context.view_layer.update();d=b.context.evaluated_depsgraph_get();cam=S.camera
families={n:{o.name for o in [O[n],*O[n].children_recursive]}for n in ('Mom','Grandma','Redhead')}
L={o.name:o for o in S.objects if o.type=='LIGHT' and not o.hide_render};assert len(L)==6
fr=cam.data.view_frame(scene=S);lo=(min(v.x for v in fr),min(v.y for v in fr));hi=(max(v.x for v in fr),max(v.y for v in fr))
def visible(o):
 while o:
  if o.evaluated_get(d).hide_render:return False
  o=o.parent
 return True
def hit_ray(p,dir,dist):
 for i in range(80):
  found,q,n,k,o,M=S.ray_cast(d,p,dir,distance=dist)
  if not found:return None
  if visible(o):return (o,q,n)
  nxt=q+dir*.0018;dist-=(nxt-p).length;p=nxt
  if dist<=0:return None
 return None
def screen(x,y):
 q=cam.matrix_world@V((lo[0]+x*(hi[0]-lo[0]),lo[1]+y*(hi[1]-lo[1]),fr[0].z));p=cam.matrix_world.translation;dr=(q-p).normalized();return hit_ray(p,dr,cam.data.clip_end)
def direct(light,p,n):
 # source geometry normal, actual emitter transforms, center/3x3 real emitter sample shadow clearance.
 e=light.evaluated_get(d);M=e.matrix_world;D=e.data;n=n.normalized();start=p+n*.005
 fwd=M.to_quaternion()@V((0,0,-1))
 if D.type=='SUN':
  dr=-fwd;cos=max(0,n.dot(dr));return D.energy*cos if cos and hit_ray(start,dr,100.)is None else 0.
 assert D.type=='AREA';sx=D.size;sy=D.size_y if D.shape in ('RECTANGLE','ELLIPSE') else D.size
 w=[]
 for a in (-.32,0,.32):
  for z in (-.32,0,.32):
   center=M@V((a*sx,z*sy,0));diff=center-p;dist=diff.length;dr=diff.normalized();cs=max(0,n.dot(dr));ce=max(0,fwd.dot(-dr))
   if not cs or not ce or hit_ray(start,dr,max(.001,dist-.012))is not None:w.append(0.);continue
   w.append(D.energy*cs*ce/(math.pi*dist*dist))
 return sum(w)/len(w)
# Three source-preserving physically neutralized variable-brightness alternatives. Scale existing lights only.
# Values are multipliers of actual R26 energy; colors neutral natural soft light, never edit packed cloth.
H,W,E,P,N,SUN=('Family honey ceiling softbox','Family window wash','Family soft reading edge','Porch indirect fill','Neighbor afternoon bounce','Late afternoon broad sun')
choices={
 'A_modest':{H:(.65,(1,.98,.94)),W:(.82,(.95,1.,.97)),E:(.68,(1,.98,.94)),P:(1.,tuple(L[P].data.color)),N:(1.,tuple(L[N].data.color)),SUN:(.77,(1.,1.,1.))},
 'B_balanced':{H:(.45,(.98,1.,.94)),W:(.63,(.94,1.,.96)),E:(.50,(1.,.99,.95)),P:(.80,(.96,1.,1.)),N:(.85,(1.,.98,.95)),SUN:(.60,(1.,1.,.98))},
 'C_deeper':{H:(.31,(.98,1.,.95)),W:(.48,(.95,1.,.96)),E:(.38,(1.,.99,.96)),P:(.70,(.96,1.,1.)),N:(.75,(1.,.98,.95)),SUN:(.47,(1.,1.,.98))}}
# Actual A5 f0 Mom knit phone patch at x315,y216 (360×640), nearby true surface samples.
# Add deterministic broad real screen samples for Grandma floral, face and Redhead face/shade.
pts=[]
for x,y in [(.875+dx,.6625+dy)for dx in (-.012,0,.012)for dy in (-.012,0,.012)]+[(i/30,j/42)for i in range(2,29,2)for j in range(3,40,3)]:
 h=screen(x,y)
 if not h:continue
 o,p,n=h;role=next((k for k,a in families.items()if o.name in a),None)
 if not role:continue
 name=o.name;group=None
 if role=='Mom':
  if 'Arm'in name or 'Torso'in name:group='Mom canonical mint cloth'
  elif 'hair'in name.lower()or 'Head'in name:group='Mom genuine platinum hair/face'
 elif role=='Grandma':
  if 'Arm'in name or 'Torso'in name:group='Grandma genuine floral cloth'
  elif 'curl'in name.lower()or 'cap'in name.lower()or 'Head'in name:group='Grandma canonical hair/face'
 elif role=='Redhead'and 'Head'in name:group='Redhead canonical face'
 if not group or len([q for q in pts if q['group']==group])>=26:continue
 factors={k:direct(v,p,n)for k,v in L.items()}
 if sum(factors.values())<1e-5:continue
 base=[sum(factors[k]*L[k].data.color[i]for k in L)for i in range(3)];vals={}
 for choice,cols in choices.items():
  rgb=[sum(factors[k]*cols[k][0]*cols[k][1][i]for k in L)for i in range(3)]
  vals[choice]={'relative_direct_rgb_sum':sum(rgb)/sum(base),'direct_RGB_balance_G_over_R':rgb[1]/max(1e-9,rgb[0]),'direct_RGB_balance_B_over_R':rgb[2]/max(1e-9,rgb[0])}
 pts.append({'group':group,'actual_object':name,'actual_screen_ndc':[x,y],'actual_surface_world':list(p),'actual_normal':list(n),'actual_direct_source_light_weights':factors,'baseline_direct_G_over_R':base[1]/max(1e-9,base[0]),'baseline_direct_B_over_R':base[2]/max(1e-9,base[0]),'choices':vals})
from statistics import median
summary={}
for group in sorted({q['group']for q in pts}):
 q=[x for x in pts if x['group']==group];summary[group]={'sample_count':len(q),'baseline_direct_green_red_ratio':median(x['baseline_direct_G_over_R']for x in q),'baseline_direct_blue_red_ratio':median(x['baseline_direct_B_over_R']for x in q),'candidate_medians':{c:{k:median(x['choices'][c][k]for x in q)for k in ('relative_direct_rgb_sum','direct_RGB_balance_G_over_R','direct_RGB_balance_B_over_R')}for c in choices}}
assert len([q for q in pts if q['group']=='Mom canonical mint cloth'])>=5 and len([q for q in pts if q['group']=='Grandma genuine floral cloth'])>=5
result={'status':'actual source evaluated first-hit geometry, real source light transforms and approximate Lambertian/direct soft emitter shadow ray calculation only; not rendered pixels or QA. Indirect bounce/AgX not predicted.','native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'actual_prior_light_states':{k:{'energy':o.data.energy,'color':list(o.data.color),'type':o.data.type}for k,o in L.items()},'candidate_definitions':choices,'actual_surface_samples':pts,'summary':summary}
out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(summary,indent=2),flush=True)
