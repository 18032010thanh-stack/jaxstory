"""Restrict runner review to the complete story-rule opening only. No render.
Keeps the whole lounge and attached porch; removes physically separate east studio shots, not inside set walls.
"""
import bpy as b,sys,json
from pathlib import Path
S=b.context.scene
p=Path(sys.argv[-1]);assert p.parent==Path(b.data.filepath).resolve().parent
assert not p.exists() and S['ep03_epoch']=='replacement-v11'
before={'objects':len(S.objects),'cameras':sum(o.type=='CAMERA' for o in S.objects)}
markers=sorted(S.timeline_markers,key=lambda m:m.frame)
assert markers[0].frame==0 and any(m.frame==164 for m in markers)
retained=set(m.camera.name for m in markers if m.frame<=163)
actors=set()
for n in ('Redhead','Mom','Brother','Grandma','DAD | R6','stranger','neighborA','neighborB','neighborC'):
 o=S.objects[n];actors.update([o.name,*[x.name for x in o.children_recursive]])
for m in list(S.timeline_markers):
 if m.frame>163:S.timeline_markers.remove(m)
for o in list(S.objects):
 if o.name in actors:continue
 if o.type=='CAMERA':
  if o.name not in retained:b.data.objects.remove(o,do_unlink=True)
  continue
 # Full cutaway studio surfaces: closet, wardrobe, blue marble platform. Attached porch and neighbor street retained.
 tag=o.name
 if any(k in tag for k in ('Closet','closet','World mail graphic parcel','Worldwide rotating rounded globe','Earth inset','Cream closet','Closet frosted','Walnut dressing cupboard datum')):
  if tag in ('Closet heavy hinge -1','Closet heavy hinge 1'):continue # keep stable semantic anchors only
  b.data.objects.remove(o,do_unlink=True)
S.frame_end=163;S.frame_set(0)
assert len(S.timeline_markers)==6
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(p),compress=True,relative_remap=False)
(p.parent/'scope.json').write_text(json.dumps({'scene':'s01','range':[0,163],'before':before,'after':{'objects':len(S.objects),'cameras':len(retained)},'rationale':'Complete intro setup through visible December 25 unwrapping rule, before Mom starts scarf vignette. Preserve set seen from any scope camera. Genuine source-side comparison privately by Root/A5.'},indent=2)+'\n')
