"""Actual live Material Output reachability and authorized original Misc bytes per scoped ordinal.
No image renderer or aesthetic grade."""
import bpy as b,sys,json,hashlib
from pathlib import Path
misc,out=map(Path,sys.argv[-2:]);S=b.context.scene
roles=('Redhead','Mom','Brother','Grandma','stranger','neighborA','neighborB','neighborC','DAD | R6')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def bytes_actual(im):
 if im.packed_file:return bytes(im.packed_file.data)
 file=Path(b.path.abspath(im.filepath)).resolve();assert file.is_file(),file
 return file.read_bytes()
def connected(nt):
 out=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output];assert len(out)==1
 assert len(out[0].inputs['Surface'].links)==1
 shader=out[0].inputs['Surface'].links[0].from_node
 seen=set()
 def walk(n):
  if n.name in seen:return
  seen.add(n.name)
  for s in n.inputs:
   for l in s.links:walk(l.from_node)
 walk(shader)
 return shader,seen
records={}
for role in roles:
 h=S.objects['R6 | Head' if role=='DAD | R6' else role+' | Head'];n=h.active_material.node_tree
 shader,live=connected(n);auth={int(q.name.rsplit(' ',1)[-1]):q for q in n.nodes if q.name.startswith('Authorized Misc source')}
 controls={int(q.name.rsplit(' ',1)[-1]):q for q in n.nodes if q.name.startswith('Active slot Misc')}
 assert auth and set(auth)==set(controls)
 assert all(q.name in live for q in auth.values()) and all(q.name in live for q in controls.values()),f'{role} face selector not reaching material output'
 if role=='Redhead':
  assert shader.type=='EMISSION'
  hsv=[q for q in n.nodes if q.type=='HUE_SAT' and q.name in live]
  assert len(hsv)==1 and len(hsv[0].inputs['Color'].links)==1 and hsv[0].inputs['Color'].links[0].from_node.name in live
  assert not any(q.type=='TEX_IMAGE' and q.name in live and q.name not in [m.name for m in auth.values()] for q in n.nodes),'Old unauthorized fixed face still output'
 sources={}
 for mid,q in auth.items():
  im=q.image;assert im.get('authorized_misc_id')==mid
  official=misc/f'texture.{mid:04d}.png';assert official.is_file()
  d=hashlib.sha256(bytes_actual(im)).hexdigest();assert d==sha(official),(role,mid,'actual texture bytes not pinned original PNG',d,sha(official))
  sources[str(mid)]={'actual_image_sha256':d,'source_png_sha256':d,'texture_node':q.name,'reachable':True,'colorspace':im.colorspace_settings.name}
 records[role]={'shader':shader.type,'authorized_sources':sources,'frame_selections':[]}
for f in range(S.frame_start,S.frame_end+1):
 S.frame_set(f);b.context.view_layer.update();D=b.context.evaluated_depsgraph_get()
 for role in roles:
  h=S.objects['R6 | Head' if role=='DAD | R6' else role+' | Head'];n=h.active_material.node_tree
  shader,live=connected(n);ctrl=[q for q in n.nodes if q.name.startswith('Active slot Misc')]
  on=[q for q in ctrl if abs(q.outputs[0].default_value-1)<1e-5];assert len(on)==1,(f,role,'not one-hot')
  assert all(abs(q.outputs[0].default_value)<1e-5 for q in ctrl if q not in on)
  mid=int(on[0].name.rsplit(' ',1)[-1]);actual=h.evaluated_get(D).get('current_misc_id',h.get('current_misc_id'))
  assert mid==int(actual) and on[0].name in live,(f,role,'declared/live mismatch',mid,actual)
  records[role]['frame_selections'].append([f,mid,not h.evaluated_get(D).hide_render])
expected_redhead=None
if [S.frame_start,S.frame_end]==[0,163]:
 expected_redhead=[{'range':[0,16],'misc':117,'source_intent':'pleasant family gift wrapping'}, {'range':[17,36],'misc':98,'source_intent':'calendar glance'}, {'range':[37,61],'misc':34,'source_intent':'delighted actual red gift wrapping grin'}, {'range':[62,101],'misc':1,'source_intent':'positive wide-eyed smile during stranger handoff (not panic)'}, {'range':[102,125],'misc':24,'source_intent':'confident narrator raises received blue gift'}, {'range':[126,163],'misc':102,'source_intent':'narrator shocked when Mom takes gift, then camera calendar reveal; no porch panic'}]
 for f,mid,visible in records['Redhead']['frame_selections']:
  expect=next(q['misc'] for q in expected_redhead if q['range'][0]<=f<=q['range'][1])
  assert mid==expect,(f,'source-intent Redhead Misc differs',mid,expect)
out.write_text(json.dumps({'status':'actual authorized Misc live selector path and exact source bytes and every evaluated integer ordinal; independent expression/visual QA still required','native_sha256':sha(Path(b.data.filepath)),'frame_range':[S.frame_start,S.frame_end],'roles':records,'source_intent_redhead_s01':expected_redhead},indent=2)+'\n')
print('All nine actual live face shader paths / exact authorized Misc PNG bytes / all',S.frame_end-S.frame_start+1,'ordinals one-hot and declared match verified; no image render')
