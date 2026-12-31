"""One additive departure steering arc for the original blue sedan. Same start/end, same waiting toy, intact camera rigs, tire-ground height and later action. No collision by hiding the car in V2."""
import bpy as b
def smooth(t):
 t=min(1.0,max(0.0,t));return t*t*t*(10+t*(-15+6*t))
def env(f):return smooth((f-342)/40)*(1-smooth((f-409)/45))
def apply(scene,version):
 o=b.data.objects['Departing compact • opens original space'];assert o.parent is None and max(abs(x) for x in o.delta_location)<1e-8
 for f in list(range(342,455)):
  e=env(f);o.delta_location=(3.0*e,1.55*e,0);o.keyframe_insert('delta_location',frame=f,group='R08 • two separated exit lanes')
 for q in o.animation_data.action.fcurves:
  if q.data_path=='delta_location':
   for k in q.keyframe_points:k.interpolation='LINEAR'
 scene['R08_original_spot_steering']='Same sedan starts and ends on original path. Between native f342 and f454 only, turn farther east and slightly up the aisle to clear the waiting pink car; V1 existing signal insert remains unchanged. Other pictures/timing untouched.'
 scene.frame_set(1)
if __name__=='__main__':
 import sys,os
 v,dst=sys.argv[sys.argv.index('--')+1:];apply(b.context.scene,v);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=os.path.abspath(dst),compress=True,relative_remap=False)
