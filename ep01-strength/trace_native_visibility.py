"""Take all-frame actual render visibility for collision candidate review only."""
import hashlib,json,sys
from pathlib import Path
import bpy as b
after=sys.argv[sys.argv.index('--')+1:]
q,o=map(Path,after)
n=json.loads(q.read_text())
S=b.context.scene
native=hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest()
assert native==n['native_sha256']
all_n=range(n['frame_range'][0],n['frame_range'][1]+1)
a={}
for i in all_n:
   S.frame_set(n['blender_first_frame']+i-n['frame_range'][0])
   r=n['diagnostics'][str(i)]
   pairs=[{'actors':[who,against],'triangles':count,
           'lhs_hide_render':bool(S.objects[who].hide_render),'rhs_hide_render':bool(S.objects[against].hide_render)}
           for who,against,count in r['intersection_candidates']]
   a[str(i)]={'camera':S.camera.name,'contacts':pairs}
o.write_text(json.dumps({'method':'actual_native_all_frame_render_visibility_of_bvh_candidates','stage':'diagnostic_only_not_approval','native_sha256':native,'input_numeric_sha256':hashlib.sha256(q.read_bytes()).hexdigest(),
                         'frame_range':n['frame_range'],'rows':a},indent=2)+'\n')
print('Actual evaluated visibility for all',len(a),'frames; physical QA needs independent judgement still.')
