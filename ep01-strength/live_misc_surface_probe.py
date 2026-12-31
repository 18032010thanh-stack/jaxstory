"""Check actual evaluated material Surface route to native MISC, not presence."""
import bpy as b,hashlib,json,re,sys,array
from pathlib import Path
S=b.context.scene
objs={r:(S.objects[k],S.objects[h]) for r,k,h in [('DadTank','DAD | R6','R6 | Head'),('Redhead','Redhead','Redhead | Head')]}
image_fingerprints={}
def image_pixels(im):
 key=im.name_full
 if key not in image_fingerprints:
  size=tuple(im.size); v=array.array('f',[0])*len(im.pixels);assert len(v)>0 and min(size)>0
  im.pixels.foreach_get(v)
  image_fingerprints[key]={'decoded_rgba_float_sha256':hashlib.sha256(v.tobytes()).hexdigest(),'size':list(size)}
 return image_fingerprints[key]
def trace_socket(sock,history=(),w=1.):
 if not sock.is_linked:return []
 return trace_node(sock.links[0].from_node,history,w)
def trace_node(n,hist=(),w=1.):
 hist=hist+((n.name,n.type),)
 if len(hist)>40:raise ValueError('A loop in an active material surface shader')
 if n.type=='TEX_IMAGE':
  im=n.image;key=im.get('canonical_misc') if im else None
  if key is None and im:
   rx=re.search(r'(?:MISC|Misc)\D+(\d+)',im.name)
   if rx:key=int(rx.group(1))
  return [{'image':im.name if im else None,'actual_misc':key,'active_weight':w,'actual_surface_path':hist,**(image_pixels(im) if im else {})}]
 if n.type=='BSDF_PRINCIPLED':return trace_socket(n.inputs['Base Color'],hist,w)
 if n.type=='EMISSION':return trace_socket(n.inputs['Color'],hist,w)
 if n.type=='MIX_RGB':
  f=n.inputs[0]
  if n.name.startswith('Exact integer face transition '):
   if f.is_linked or n.blend_type!='MIX':raise ValueError('Invalid current canonical integer selector node wiring')
   return (trace_socket(n.inputs[1],hist,w*(1-f.default_value)) if f.default_value<1.-1e-7 else [])+(trace_socket(n.inputs[2],hist,w*f.default_value) if f.default_value>1e-7 else [])
  if n.name in {'Mix (Legacy)','Mix (Legacy).001'} and n.blend_type=='MULTIPLY' and not f.is_linked:
   assert n.inputs[2].is_linked and n.inputs[2].links[0].from_node.type in {'VALTORGB','AMBIENT_OCCLUSION'}
   return trace_socket(n.inputs[1],hist,w) # approved shading multiplier, not a second face selection
  if n.name=='Mix (Legacy).002' and n.blend_type=='ADD':
   assert not n.inputs[2].is_linked and f.is_linked
   sh=f.links[0].from_node
   assert sh.type=='MATH' and sh.operation=='POWER' and sh.inputs[0].links[0].from_node.type=='LAYER_WEIGHT'
   return trace_socket(n.inputs[1],hist,w) # additive view-edge tint leaves the same MISC surface input active
  raise ValueError('Unexpected actual MISC/appearance RGB graph '+str(hist))
 if n.type=='MIX_SHADER':
  f=n.inputs[0]
  if f.is_linked:raise ValueError('Linked custom shader factor needs an explicit evaluated proof')
  return (trace_socket(n.inputs[1],hist,w*(1-f.default_value)) if f.default_value<1.-1e-7 else [])+(trace_socket(n.inputs[2],hist,w*f.default_value) if f.default_value>1e-7 else [])
 if n.type=='GAMMA':return trace_socket(n.inputs['Color'],hist,w)
 if n.type=='HUE_SAT':
  if n.name=='FAM01 original warm skin response':
   # Both masked outcomes carry the exact same underlying native Misc.
   # Validate the actual face mask is generated from the same image's RGB,
   # not a disconnected selector or a separate replacement image.
   mask=n.inputs['Fac'].links[0].from_node
   assert mask.type=='MAP_RANGE' and mask.clamp
   dif=mask.inputs['Value'].links[0].from_node
   assert dif.type=='MATH' and dif.operation=='SUBTRACT'
   sep=dif.inputs[0].links[0].from_node
   assert sep.type=='SEPARATE_COLOR' and sep.mode=='RGB' and dif.inputs[1].links[0].from_node==sep
   assert dif.inputs[0].links[0].from_socket.name=='Red' and dif.inputs[1].links[0].from_socket.name=='Blue'
   assert sep.inputs['Color'].links[0].from_socket==n.inputs['Color'].links[0].from_socket
   assert n.inputs['Hue'].default_value==.5
  return trace_socket(n.inputs['Color'],hist,w)
 if n.type=='REROUTE':return trace_socket(n.inputs[0],hist,w)
 raise ValueError('Unhandled actual facial shader route '+str(hist))
rows=[]
for i in range(S.frame_start,S.frame_end+1):
 S.frame_set(i);dp=b.context.evaluated_depsgraph_get()
 row={}
 for role,(rig,head) in objs.items():
  h=head.evaluated_get(dp)
  if h.hide_render:continue
  m=h.active_material.evaluated_get(dp);t=m.node_tree
  targets=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output]
  assert len(targets)==1,(role,targets)
  x=trace_socket(targets[0].inputs['Surface'],((targets[0].name,'OUTPUT_MATERIAL'),))
  declared=int(rig['canonical_misc'])
  passed=len(x)==1 and x[0]['actual_misc']==declared
  row[role]={'declared':declared,'applied':x,'exact_live_route':passed}
 rows.append({'output_ordinal':i-1,'actual_visible_roles':row})
out=Path(sys.argv[sys.argv.index('--')+1:][-1])
v=[(r['output_ordinal'],k,x) for r in rows for k,x in r['actual_visible_roles'].items() if not x['exact_live_route']]
out.write_text(json.dumps({'actual_native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'method':'actual active Material Output surface with evaluated conditional node weights','rows':rows,'fail':v},indent=2)+'\n')
print('Actual evaluated active facial material verification',len(rows),'frames and',sum(len(r['actual_visible_roles']) for r in rows),'visible-role observations;',len(v),'mismatches')
for e in v[:7]:print(e)

if v:raise SystemExit(9)
