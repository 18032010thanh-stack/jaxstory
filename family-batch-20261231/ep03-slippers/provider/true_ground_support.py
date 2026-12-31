"""Actual opened native, exact foot sole geometry and non-self approved world support hits.
Observational support only: not a gait or pixel verdict. No render or mutation.
"""
from pathlib import Path
import bpy as b
import sys,hashlib,json,collections
from mathutils import Vector
scene=b.context.scene;objects=b.data.objects;path=Path(b.data.filepath)
assert scene.frame_start==0 and scene.frame_end==163
allowed_exact={'Yard under family porch and neighbors','Midnight lounge rug'}
def allowed_floor(name):
    return name in allowed_exact or name.startswith('Christmas family room wood plank ')
roles=('Redhead','Mom','Grandma','Brother','DAD | R6','stranger','neighborA','neighborB','neighborC')
def hidden(o,d):
    while o:
        if o.evaluated_get(d).hide_render:return True
        o=o.parent
    return False
def sole_vertices(o,d):
    e=o.evaluated_get(d);mesh=e.to_mesh()
    try:return sorted((e.matrix_world@v.co for v in mesh.vertices),key=lambda v:v.z)[:8]
    finally:e.to_mesh_clear()
def ground(v,d,own):
    origin=v+Vector((0,0,.08));direction=Vector((0,0,-1));remain=2.
    for _ in range(60):
        hit,pos,normal,i,obj,m=scene.ray_cast(d,origin,direction,distance=remain)
        if not hit:return None
        if obj.name not in own and not hidden(obj,d) and allowed_floor(obj.name) and normal.z>.65:
            return {'support':obj.name,'sole_z':float(v.z),'support_z':float(pos.z),'gap_world':float(v.z-pos.z)}
        nxt=pos+direction*.0003;remain-=(nxt-origin).length;origin=nxt
        if remain<=0:return None
    return None
rows=[]; surfaces=collections.Counter(); alerts=[]; offscreen=[];visible_ranges=[]
for f in range(164):
    scene.frame_set(f);d=b.context.evaluated_depsgraph_get()
    for role in roles:
        root=objects[role]
        own={x.name for x in root.children_recursive}|{root.name}
        if not any(x.type=='MESH' and not hidden(x,d) for x in root.children_recursive):continue
        rr='DadTank' if role=='DAD | R6' else role
        feet=[]
        for side in ('Left','Right'):
            n=role+' | '+side+' Leg' if role!='DAD | R6' else side+' Leg | sculpt'
            samples=sole_vertices(objects[n],d)
            hits=[hit for q in samples if (hit:=ground(q,d,own)) is not None]
            nearest=min(hits,key=lambda h:h['gap_world'],default=None)
            if nearest:surfaces[nearest['support']]+=1
            feet.append({'mesh':n,'sole_lowest_world_z':float(samples[0].z),'support_hit_count':len(hits),'min_hit':nearest})
        # Source ordinal134-163 is intentionally calendar-only, no person presented.
        # Preserve frozen target, report even off-camera support defect instead of hiding it.
        visible=f<134
        row={'ordinal':f,'role':rr,'actor_root_world':list(root.evaluated_get(d).matrix_world.translation),'source_action_scope':visible,'feet':feet}
        rows.append(row)
        gaps=[q['min_hit']['gap_world'] for q in feet if q['min_hit'] is not None]
        alert=(len(gaps)!=2 or min(gaps)<-.03 or min(gaps)>.08)
        if visible:
            visible_ranges.extend(gaps)
            if alert:alerts.append([f,rr,gaps])
        elif alert:offscreen.append([f,rr,gaps])
out={'schema':1,'native_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
     'method':'actual evaluated foot sole vertices, non-self upward-facing genuine architecture floor allowlist and non-hidden support. Actual native world units, scene scale factor 2.6. Source presented scope 0..133 only; later calendar-only scope excluded from visible gate but explicitly reported. Not a gait verdict.',
     'ordinals':list(range(164)),'rows':rows,'support_surfaces':dict(surfaces),
     'source_action_role_frames':sum(r['source_action_scope'] for r in rows),
     'calendar_only_nonpresented_role_frames':sum(not r['source_action_scope'] for r in rows),
     'source_action_min_gap_world':min(visible_ranges),'source_action_max_gap_world':max(visible_ranges),
     'row_source_action_nearest_clearance_world':[min(min(q['min_hit']['gap_world'] for q in r['feet'] if q['min_hit'] is not None) for r in rows if r['source_action_scope']),
                                                max(min(q['min_hit']['gap_world'] for q in r['feet'] if q['min_hit'] is not None) for r in rows if r['source_action_scope'])],

     'unexpected_source_action_support_rows':alerts,'calendar_only_nonpresented_support_alerts':offscreen}
Path(sys.argv[-1]).write_text(json.dumps(out,indent=2)+'\n')
assert not alerts,('HOLD actual source-action visible floor support',alerts)
print('ACTUAL TRUE SUPPORT source action role frames',out['source_action_role_frames'],'visible clearance world min/max',min(visible_ranges),max(visible_ranges),'offscreen limitations',len(offscreen))
