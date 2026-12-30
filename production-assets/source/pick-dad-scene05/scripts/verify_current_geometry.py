"""Compare actual loaded original-pose physical state and all 307 native frames.
Original input is optional authorized local owner copy; never writes Blender files
or hashes/exports raw raster payloads. Facial pixels are checked separately.
"""
import argparse,hashlib,json,math,struct,sys
from pathlib import Path
import bpy as b
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--original',type=Path,help='Optional authorized local original H4b packed source')
p.add_argument('--output',type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
current=Path(b.data.filepath).resolve()
def push(h,*v):h.update(str(v).encode());h.update(b'\0')
def sig():
 s=b.context.scene;assert [s.frame_start,s.frame_end]==[1,307]
 objects=sorted(s.objects,key=lambda q:q.name);gh=hashlib.sha256();cache={}
 for o in objects:
  push(gh,o.name,o.type,o.parent.name if o.parent else '')
  if o.type=='MESH':
   m=o.data;k=m.as_pointer()
   if k not in cache:
    x=hashlib.sha256()
    for v in m.vertices:x.update(struct.pack('3d',*v.co))
    for f in m.polygons:push(x,tuple(f.vertices),f.material_index)
    for layer in m.uv_layers:
     push(x,layer.name)
     for uv in layer.data:x.update(struct.pack('2d',*uv.uv))
    cache[k]=x.hexdigest()
   push(gh,cache[k],tuple(m.name for m in o.data.materials if m))
  elif o.type=='FONT':push(gh,o.data.body,o.data.size,o.data.extrude,o.data.align_x,o.data.align_y)
 rows=[];phone=b.data.objects['PD_PROP_3310 actual handheld original grip'];ap4=b.data.objects['Applicant 4'];z=[];xy=[];max_mount=0
 assert phone.parent==b.data.objects['Applicant 4 Left Arm'] and tuple(phone.scale)==(1.,1.,1.)
 keys=[o for o in phone.children_recursive if o.type=='MESH' and o.name.startswith('PD_PHONE_3310 actual raised key ')]
 assert len(keys)==12
 for f in range(1180,1487):
  s.frame_set(f-1179);b.context.view_layer.update();h=hashlib.sha256()
  for o in objects:
   push(h,o.name,o.hide_render,o.hide_viewport)
   h.update(struct.pack('16d',*[float(v)for row in o.matrix_world for v in row]))
   if o.type in ('MESH','FONT'):
    for slot in o.material_slots:
     m=slot.material
     if not m:continue
     push(h,m.name,tuple(m.diffuse_color))
     if m.use_nodes:
      for n in sorted(m.node_tree.nodes,key=lambda q:q.name):
       if n.type=='TEX_IMAGE' and n.image:push(h,n.image.name)
       if n.type=='BSDF_PRINCIPLED':push(h,tuple(n.inputs['Base Color'].default_value))
  h.update(struct.pack('d',s.camera.data.lens));rows.append(h.hexdigest())
  z.append(ap4.location.z);xy.append(tuple(ap4.location[:2]))
  max_mount=max(max_mount,(phone.parent.matrix_world@phone.location-phone.matrix_world.translation).length)
 assert max(math.dist(xy[0],v) for v in xy)<1e-6 and all(b<=a+1e-6 for a,b in zip(z,z[1:]))
 assert max_mount<1e-5
 return (gh.hexdigest(),rows,{'native_frames':len(rows),'scene_objects':len(objects),'real_raised_phone_keys':len(keys),'max_actual_palm_mount_error':max_mount,'actor_horizontal_locked':True,'actor_drop_monotonic':True})
first=sig()
if a.original:
 b.ops.wm.open_mainfile(filepath=str(a.original.resolve()),use_scripts=False)
 second=sig()
 assert first[0]==second[0],('rest geometry mismatch')
 bad=[i+1180 for i,(x,y) in enumerate(zip(first[1],second[1])) if x!=y]
 assert not bad,('native pose mismatch',bad[:12])
 first[2]['exact_native_geometry_material_id_camera_pose_matches']=len(first[1]);first[2]['exact_rest_geometry_identity']=True
 print('Every loaded native pose and unchanged rest geometry match',len(first[1]),flush=True)
a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(first[2],indent=2)+'\n')
