"""Evidence-driven shot diagnostics inside whole-scene QA, not a separate render stage."""
import math
import family_policy as family

CUTS={"scene_start","continuous_action","reveal","reaction","punchline","action_follow","location_change","source_motivated_cut","spatial_reorientation"}

def need(c,m):
    if not c:raise ValueError(m)
def turn(a,b):
    if a==b:return 0.0
    u=sum(x*y for x,y in zip(a,b))/(math.sqrt(sum(x*x for x in a))*math.sqrt(sum(y*y for y in b)))
    return math.degrees(math.acos(max(-1.0,min(1.0,u))))
def near(a,b):
    # Detect reused optical/view-direction presets even under different camera names.
    if a["type"]!=b["type"]:return False
    scalar="ortho_scale" if a["type"]=="ORTHO" else "lens"
    if abs(a[scalar]-b[scalar])>max(.01,.035*max(a[scalar],b[scalar])):return False
    u=sum(x*y for x,y in zip(a["forward"],b["forward"]))
    return u>=math.cos(math.radians(3))
def review_episode(reports):
    seen=[];flags=[]
    for report in reports:
        for seg in report["segments"]:
            for prev in seen:
                if seg["location_id"]!=prev["location_id"] and seg["set_structure"]==prev["set_structure"]:
                    need(seg["set_reuse_reason"].strip(),"different named story locations share identical evaluated set structure; relabeling is not a new location")
                if near(seg["mid_camera"],prev["mid_camera"]):
                    # Continuation of same source event is not a redundant cut.
                    if seg["transition"]!="continue":
                        flags.append([prev["scene"],prev["range"],seg["scene"],seg["range"]])
                        need(seg["view_reuse_reason"].strip(),"repeated actual camera preset without specific source/story justification")
            seen.append(seg)
    return {"segments":len(seen),"possible_camera_preset_pairs":flags,
            "scope":"diagnostics for human/agent motion/story/world QA; no universal cuts/min or pixel target"}
def assess(root,s,clock,plan,snap,deps):
    need(plan["schema"]==1 and plan["source_sha256"]==clock["source_sha256"] and plan["scene"]==s["scene"],"cinematic plan/source/scene mismatch")
    a,b=s["output_ordinals"];end=a-1;summary=[];frames=snap["cinematic"]
    need(set(frames)=={str(i) for i in range(a,b+1)},"actual camera/world diagnostic coverage incomplete")
    for n in range(a,b+1):
        d=frames[str(n)]
        need(not d["camera_inside_closed_solid"],f"camera inside declared solid architecture at {n}")
        need(not d["near_clip_geometry"],f"camera near plane intersects visible geometry at {n}")
    for i,row in enumerate(plan["segments"]):
        l,r=row["range"]
        need(l==end+1 and l<=r<=b,"cinematic ranges gap/overlap; scope is whole scene")
        need(row["source_ordinals"]==[clock["output_to_source_ordinal"][l],clock["output_to_source_ordinal"][r]],"shot/beat source ordinals not mapped")
        family.locked_ref(root,row["source_evidence"],deps)
        need(row["camera_intent"].strip() and row["location_id"].strip() and row["reason"] in CUTS,"cut must have specific source/story motivation; dialogue-only cuts forbidden")
        need(row["reason_detail"].strip() and row["depth_reason"].strip(),"authored camera and reference-world reasoning missing")
        transition=row["transition"]
        need(transition==("start" if i==0 else transition) and transition in {"start","cut","continue"} and (i==0)==(transition=="start"),"bad camera transition")
        block=[frames[str(n)] for n in range(l,r+1)]
        cams=[x["camera"] for x in block]
        need(len({x["active"] for x in cams})==1,"unplanned actual camera switch inside declared segment")
        if i:
            prev=frames[str(l-1)]["camera"];current=cams[0]
            if transition=="continue":need(prev["active"]==current["active"],"continuous camera move replaced by hard camera switch")
            elif transition=="cut":
                need(row["reason"] not in {"scene_start","continuous_action"},"cut-on-dialogue/continuation without new story motive")
                same=prev["position"]==current["position"] and near(prev,current) and frames[str(l-1)]["set_structure"]==block[0]["set_structure"]
                need(not same or row["view_reuse_reason"].strip(),"cut repeats same actual view/set without intentional reason")
        # An authored whip/push may be fast; no universal speed cap. The
        # approved V1.1 camera path supplies explicit per-frame bounds.
        bounds=row["continuous_path_limits"]
        step,angle=bounds["max_step_world"],bounds["max_turn_degrees"]
        need(type(step) in {float,int} and math.isfinite(step) and step>=0 and
             type(angle) in {float,int} and 0<=angle<=180 and bounds["basis"].strip(),
             "missing source-relative continuous camera movement bounds")
        path=([frames[str(l-1)]["camera"]]+cams) if i and transition=="continue" else cams
        for prev,curr in zip(path,path[1:]):
            need(math.dist(prev["position"],curr["position"])<=step+1e-7 and
                 max(turn(prev["forward"],curr["forward"]),turn(prev["up"],curr["up"]))<=angle+1e-5,
                 "actual camera jumps within authored continuous move; fix path or explicitly authorize cut")
        if row["motion_expected"]:
            need(any(x["position"]!=cams[0]["position"] or x["forward"]!=cams[0]["forward"] or x["up"]!=cams[0]["up"] or x["lens"]!=cams[0]["lens"] or x["ortho_scale"]!=cams[0]["ortho_scale"] for x in cams[1:]),"authored camera move stayed static in actual loaded native")
        depth=row["depth_context"];minimum=row["minimum_distinct_art_hits"]
        need(depth in {"closeup","interior","exterior","intentional_empty"} and type(minimum) is int and 0<=minimum<=5,"bad source-relative depth criterion")
        mid=block[len(block)//2]
        hits={x["object"] for x in mid["rays"] if x["category"]=="art" and x["object"]}
        need(len(hits)>=minimum,"sparse/empty actual camera depth vs authored source requirement")
        if depth=="exterior":need(minimum>0 and row["depth_layers"].strip(),"exterior needs actual visible depth plan, use intentional_empty only with source evidence")
        summary.append({"scene":s["scene"],"range":[l,r],"transition":transition,"location_id":row["location_id"],
                        "mid_camera":mid["camera"],"set_structure":mid["set_structure"],
                        "actual_distinct_art_hits":len(hits),"view_reuse_reason":row["view_reuse_reason"],"set_reuse_reason":row["set_reuse_reason"]})
        end=r
    need(end==b,"cinematic plan does not cover whole scene")
    report={"scene":s["scene"],"segments":summary}
    review_episode([report])
    return report
