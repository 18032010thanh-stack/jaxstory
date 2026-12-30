"""Source-linked AP04 tactical suit only. No actor rig/geometry/pose/face change."""
import bpy as b,json
from pathlib import Path
from wardrobe_E import texture_object
from guard import mesh_identity
W=Path(__file__).resolve().parent;D=W/'scenes/wardrobe/revision_E4_AP4'
def apply():
 P=b.data.objects;role='Applicant 4';r=P[role];parts=['Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg'];m=lambda:mesh_identity(r,[(P[role+' '+n],P[role+' | '+n]) for n in parts]);old=m()
 for n in parts[1:]:
  z='torso' if n=='Torso' else 'arm' if 'Arm' in n else 'legs';texture_object(P[role+' | '+n],D/f'AP04_{z}_X.png')
 # Existing D named black-lock accessory sometimes retains dark donor color.
 # Source AP04 explicitly all-white/ash hair; only correct its palette, not
 # a single vertex or attachment point. Existing visor untouched.
 changed=[]
 for o in r.children_recursive:
  if o.type=='MESH' and 'curved asymmetric black lock' in o.name:
   for k,mat in enumerate(o.data.materials):
    if not mat:continue
    m0=mat.copy();m0.name='AP04 original lock ash-white source palette';o.data.materials[k]=m0
    m0.diffuse_color=(.88,.86,.77,1)
    if m0.use_nodes:
     p=m0.node_tree.nodes.get('Principled BSDF')
     if p:p.inputs['Base Color'].default_value=m0.diffuse_color
    changed.append(o.name)
 assert m()==old
 return {'approved_role':r['story_role_id'],'rig_before':old,'rig_after':m(),'materials_only':True,'existing_white_hair_palette_only':changed,'description':'own gray-green shoulder plates, silver chest and thigh shell, dark navy knee/arm armor, tiny original crest & seams; true existing white hair/visor and R6 unchanged.'}
