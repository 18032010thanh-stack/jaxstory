"""Rebuild section boundaries to meet required source depth instead of weakening camera checks. No rendering."""
import bpy as b,pathlib
s=b.context.scene;j=pathlib.Path.cwd()/'job';o=s.objects
def box(n,p,dim,m):
 x,y,z=[a*.5 for a in dim];me=b.data.meshes.new(n+' mesh');me.from_pydata([(i*x,q*y,h*z) for i in (-1,1) for q in (-1,1) for h in (-1,1)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);me.update();e=b.data.objects.new(n,me);s.collection.objects.link(e);e.location=p;e.data.materials.append(b.data.materials[m]);return e
# S05 source shows a fully enclosed house. Upper vectors should not escape to world sky.
for nm,x,y,w,wall,old,top in [('stair',60,7.85,24,'mint',8.5,13.8),('kitchen',113.9,7.90,24,'kitchen butter yellow',11.20,14.8),('gallery',93,7.55,22,'mint',8.,13.1)]:
 box(nm+' upper continuous wall',(x,y,(old+top)/2),(w,.32,top-old),wall)
 box(nm+' house ceiling',(x,-5.7,top+.12),(w,27.6,.24),'cream')
 for side in [-1,1]:box(nm+' side return '+str(side),(x+side*w/2,-5.7,top/2),(.22,27.6,top),wall)
# Source: cream kitchen extractor, book ledge, tall fridge and clock visible ABOVE the diners.
for ob in o:
 n=ob.name
 if n.startswith(('clock red rim','clock face','clock time marker','clock minute hand','clock hour hand')):ob.location.z+=2.65
 elif n.startswith(('decor book ledge','recipe book ')):ob.location.z+=2.23
 elif n in ['kitchen extractor hood','kitchen extractor stem']:ob.location.z+=3.8
 elif n=='kitchen cream crown':ob.location.z+=3.6
 elif n=='fridge shell':
  for v in ob.data.vertices:
   if v.co.z>0:v.co.z+=2.15
# Increase tabletop depth toward the foreground only: preserve back edges/three knee clearances. Original source tabletop spans 20% picture height rather than 4%.
top=o['honey dining tabletop']
for v in top.data.vertices:
 if v.co.y<0:v.co.y-=8.1
for ob in o:
 if ob.name.startswith('table apron foot') and ob.location.y< -3.2:
  ob.location.y-=7.90;ob.location.x=113.9+(3.16 if ob.location.x>113.9 else -3.16)

# Lower wall returns formerly stopped short of the full room width. Side walls and real ground close EVERY pixel ray, including first three staircase corners.
for n,x,sz,m,h in [('stair left infill',49.5,3.0,'mint',8.5),('stair right infill',71.79,.44,'mint',8.5),('gallery left infill',83,2.,'mint',8.),('gallery right infill',103,2.,'mint',8.)]:
 box(n,(x,7.85 if n.startswith('stair') else 7.55,h/2),(sz,.31,h),m)
# Keep old floor surfaces responsible for all actor contact. Lower static under-floor extends beneath the entire closed soundstage up to its side walls.
for tag,xx,yy,ww,dd,m in [('stair',60,-5,25,28.2,'oak'),('kitchen',113.9,-5,24,27.2,'floor honey'),('gallery',93,-5.4,22,27.,'oak')]:
 box(tag+' extended subfloor',(xx,yy,-.36),(ww,dd,.20),m)

s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(j/'native.blend'),compress=True)
