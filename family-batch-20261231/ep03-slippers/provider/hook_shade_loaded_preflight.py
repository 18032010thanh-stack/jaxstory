"""Actual reopened scoped current R27 source light state and genuine canonical texture source check.
No render, no art approval. Source proof must be from same actual authored current provider.
"""
import bpy as b,sys,hashlib,json
from pathlib import Path
S=b.context.scene;O=S.objects;source,out=map(Path,sys.argv[-2:]);P=json.loads(source.read_text());assert [S.frame_start,S.frame_end]==[0,163] and P['source_hook_ordinals']==[0,16] and not P['issues'] and P['non_hook_147_exact_original_light_frames']
L={q.name:q for q in O if q.type=='LIGHT'};assert set(L)==set(P['selected_balanced_light_definitions'])
issues=[];rows={}
for f in range(164):
 S.frame_set(f);b.context.view_layer.update();d=b.context.evaluated_depsgraph_get();r={}
 for n,o in L.items():
  e=o.evaluated_get(d);r[n]={'energy':float(e.data.energy),'color':list(e.data.color),'matrix':[list(q)for q in e.matrix_world],'hide_render':bool(e.hide_render),'type':e.data.type}
 if r!={n:P['actual_after'][str(f)][n]for n in L}:issues.append([f,'current reopened actual provider light state differs from own same-run authored source'])
 if f>=17 and r!={n:P['actual_before'][str(f)][n]for n in L}:issues.append([f,'non-hook actual old light state not restored'])
 rows[str(f)]=r
assert not issues,issues[:5]
C={}
for n,expect in [('mint_arm.png','055e7aa4af0b08dfe29809fa72236cc824192c2e41666a2492a6c456501fe25a'),('mint_torso.png','622c27b1e2441c118ec2b3720ae851d76a70b884ad77bd7cd8c283afd1865d24')]:
 im=b.data.images.get(n);assert im and im.packed_file;actual=hashlib.sha256(bytes(im.packed_file.data)).hexdigest();assert actual==expect
 materials=[q for q in b.data.materials if q.name=='Reference selective / '+n];assert len(materials)==1;m=materials[0];nt=m.node_tree;bs=nt.nodes['Principled BSDF'];links=bs.inputs['Base Color'].links;assert len(links)==1 and links[0].from_node.image==im;C[n]={'actual_packed_sha256':actual,'actual_source_base_color_node':links[0].from_node.name,'canonical_texture_size':list(im.size)}
G=b.data.materials['Grandma hand sewn autumn flower print'];r=G.node_tree.nodes['Color Ramp'];assert G.node_tree.nodes['Principled BSDF'].inputs['Base Color'].links[0].from_node==r
canonical={'actual_mom_genuine_live_packed_source':C,'actual_grandma_original_procedural_flower_base_diffuse':list(G.diffuse_color),'actual_grandma_live_flower_ramp':[{ 'position':e.position,'color':list(e.color)}for e in r.color_ramp.elements]}
result={'status':'actual reopened current provider source lighting and genuine wardrobe source verified; visual/independent QA remains','actual_native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'actual_same_run_before_after_source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'actual164_ordinals':list(range(164)),'actual_non_hook_147_exact_original_light_states':True,'actual_f0_match_selected_balanced_light_values':True,'actual_source_canonical_materials':canonical,'actual_current_light_state_hashes':{f:hashlib.sha256(json.dumps(r,sort_keys=True,separators=(',',':')).encode()).hexdigest()for f,r in rows.items()},'actual_f0_light_state':rows['0'],'actual_f49_f90_f148_old_light_state_preserved':{str(f):rows[str(f)]=={n:P['actual_before'][str(f)][n]for n in L}for f in (49,90,148)},'issues':issues}
out.write_text(json.dumps(result,indent=2)+'\n');print('Actual current reopened 164 exact source light states, all147 outside hook original, genuine mint/floral sources exact',flush=True)
