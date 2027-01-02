"""Read the actual material graph and animated control values at every scene pose; not substitute for the GH visual decision."""
import bpy as b,sys,json,hashlib
from pathlib import Path
s=b.context.scene;out=Path(sys.argv[-1]);props={'Redhead':(1,102,115),'Mom':(1,98,102)};heads={w:s.objects[w+' | Head']for w in props};connected={}
for w,ob in heads.items():
 t=ob.active_material.node_tree;final=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output);stack=[final];seen=set()
 while stack:
  n=stack.pop()
  if n in seen:continue
  seen.add(n);stack.extend(link.from_node for sock in n.inputs for link in sock.links)
 for e in props[w]:
  pm='sick_face_'+str(e);att=next(q for q in t.nodes if q.type=='ATTRIBUTE' and q.attribute_name==pm);assert att in seen,(w,e,'disconnected state')
  z=next(n for n in t.nodes if n.name=='Authentic expression '+str(e));assert z.type=='TEX_IMAGE' and z in seen and z.image.packed_file,(w,e,'unbound canonical sprite')
  connected[w+'/'+str(e)]=hashlib.sha256(bytes(z.image.packed_file.data)).hexdigest()
rr=[]
for f in range(1,167):
 s.frame_set(f);k=1040+f;v={w:{e:float(o.get('sick_face_'+str(e),-1))for e in props[w]}for w,o in heads.items()}
 assert v['Redhead'][1]==int(1147<=k<1173) and v['Mom'][98]==int(1147<=k<=1200) and not any(v['Redhead'][e]for e in (102,115)) and not any(v['Mom'][e]for e in (1,102)),(k,v)
 if 1147<=k<=1200:rr.append({'k':k,'foreground_redhead':'smile' if v['Redhead'][1] else 'worried_base','mom':'side-eye'})
out.write_text(json.dumps({'native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'checked_poses':166,'source_foreground':rr,'linked_authentic_expression_sha':connected},separators=(',',':')))
