"""Prepare exact current approved generation assets without changing their bytes. Output dirs isolated from accepted scene folders."""
from pathlib import Path
import hashlib,json,os
D=Path(__file__).resolve().parent.parent;O=D/'final1080_v1';O.mkdir(exist_ok=True)
R=[4,8,9,4,5,6,4,2,2,3,3]
J=[
(1,'interior_scene_support_r3_final.py',0,108,(),False),
(1,'yard_scene_r4_final.py',109,239,(),True),
(2,'booth_scene_r8.py',240,399,(),False),
(3,'bathroom_scene_owner_r9.py',400,511,(),False),
(3,'classroom_speaker_scene_final_s3.py',512,577,(),False),
(4,'hallway_scene_full_stair_r4.py',578,671,(),False),
(4,'school_reaction_scene_r2.py',672,742,(),True),
(4,'class_chorus_scene_final_s4.py',743,780,(),False),
(5,'paper_throw_scene_r5.py',781,1102,('paper_native_collision_solved.json',),False),
(6,'lead_protest_scene_r6.py',1103,1242,('S06_Stage_First_Native_Preflight.blend','source_gesture_actual_clearance.json'),False),
(7,'hall_insult_r2.py',1243,1305,('S07_Hall_Stage_First.blend',),False),
(7,'principal_office_r4.py',1306,1517,('S07_Office_Stage_First.blend',),False),
(8,'teacher_pallor_reaction_r2.py',1518,1681,('S08_Hall_Stage_First.blend',),False),
(9,'s09_classroom_question_r2.py',1682,1902,('S09_Classroom_Stage_First.blend',),False),
(9,'s09_hall_pale_response_r3.py',1728,1999,('S09_Pale_Hall_Stage_First.blend',),False),
(10,'s10_school_chorus_r3.py',2000,2058,('S10_School_Stage_First.blend',),True),
(10,'s10_classroom_chorus_r4.py',2059,2101,('S10_Classroom_Stage_First.blend',),False),
(10,'s10_hall_grade_r4.py',2102,2153,('S10_Pale_Hall_Stage_First.blend',),False),
(11,'s11_classroom_crackle_r2.py',2154,2209,('S11_Classroom_Stage_First.blend',),False),
(11,'s11_principal_booth_r2.py',2210,2284,('S11_Principal_Booth_Stage_First.blend',),False),
(11,'s11_hall_phone_drop_r2.py',2285,2345,('S11_Pale_Hall_Stage_First.blend',),False),
(11,'s11_original_comic_stinger_r3.py',2346,2358,('S11_Stinger_Stage_First.blend',),True),
]
def sha(p):
 with p.open('rb') as fd:return hashlib.file_digest(fd,'sha256').hexdigest()
allj=[]
for i,name,a,z,inputs,cyc in J:
 B=D/f'scene{i:02d}_work';old=B/f'scene{i:02d}_r{R[i-1]}';dest=B/'final1080_v1';dest.mkdir(exist_ok=True)
 frozen={}
 for x in inputs:
  p=old/x;q=dest/x;assert p.exists(),p
  if not q.exists():os.link(p,q)
  assert sha(q)==sha(p);frozen[x]=sha(p)
 scope=list(range(a,z+1))
 if name=='s09_classroom_question_r2.py':scope=list(range(1682,1728))+list(range(1771,1903))
 if name=='s09_hall_pale_response_r3.py':scope=list(range(1728,1771))+list(range(1903,2000))
 jid=f"S{i:02d}_{name.removesuffix('.py')}";job={'id':jid,'scene':i,'approved_scene_revision':R[i-1],'script':str((B/name).relative_to(D)),'script_sha256':sha(B/name),'stage':str(dest.relative_to(D)),'frozen_stage_inputs':frozen,'first':a,'last':z,'even_source_ordinal_frames':[f for f in scope if not f%2],'native_dimensions':[1080,1920],'source_clock':'source frame f/60, Blender frame f+1, final output f//2 at 30','compression':60,'genuine_cycles_pass':cyc}
 # Immutable actual dependency sources; no source MP4 or private reference pixels used to generate.
 shared=['sets_and_cast.py','use_cast_c6.py','misc_preflight.py','ClassScreenSoft.sl','sh01_solid_guard.py','scene01_work/containment.py','cast_c1/C6_OWNER_CAST_LOCK.json','cast_c1/Teacher_Cast_C6_look_audit.json','cast_c1/Teacher_Cast_C6_candidate.blend','frozen_shared/shared_cast.py','scene03_work/singing_fx.py']
 extra={
 'interior_scene_support_r3_final.py':['open_shot_c6j_verified.py','c6e_seat_support.py'],
 'yard_scene_r4_final.py':['scene01_work/yard_fit_solution_level.json','scene01_work/yard_fit_native_camera_level.json','scene01_work/yard_roll_fit_native_r2.json'],
 'booth_scene_r8.py':['scene01_work/scene01_r3/Teacher_S01_F000-239_C6_scene_mute_60fps.mp4'],
 'bathroom_scene_owner_r9.py':['scene03_work/bathroom_owner_true_corner_fit.json'],
 'classroom_speaker_scene_final_s3.py':['scene01_work/scene01_r3/snapshots/S01_Interior_0108.blend'],
 'school_reaction_scene_r2.py':['scene01_work/scene01_r4/snapshots/S01_Yard_0239.blend','scene01_work/yard_fit_solution_level.json'],
 'class_chorus_scene_final_s4.py':['scene03_work/scene03_r7/snapshots/S03_Classroom_0577.blend'],
 'paper_throw_scene_r5.py':['scene04_work/scene04_r4/snapshots/S04_Hall_0671.blend'],
 's11_principal_booth_r2.py':['scene11_work/s11_principal_actual_authorized_object_selection.json'],
 's11_hall_phone_drop_r2.py':['scene11_work/s11_actual_phone_release_solution_nearer.json'],
 }
 shared+=extra.get(name,[])
 # Locally authored static material assets and solved numeric files from exact source script's working folder; avoid rejected image evidence.
 if (B/'art').is_dir():
  shared += [str(q.relative_to(D)) for q in sorted((B/'art').glob('*.png'))]
 for q in shared:assert (D/q).is_file(),q
 job['frozen_source_dependency_sha256']={q:sha(D/q) for q in shared}
 if i>=6 and i<=11:
  L=next((old/'receipts').glob('*scene_lock.json'));raw=json.loads(L.read_text())
  assert job['script_sha256'] in raw['input_sha256'].values(),(name,job['script_sha256'])
  assert all(h in raw['input_sha256'].values() for x,h in frozen.items() if x.endswith('.blend')),(name,frozen)
  job['approved_source_receipt_lock_sha256']=sha(L)
 allj.append(job);(O/f'{jid}.json').write_text(json.dumps(job,indent=2))
flat=[f for j in allj for f in j['even_source_ordinal_frames']];assert sorted(flat)==list(range(0,2359,2)) and len(flat)==1180
(O/'native1080_jobs.json').write_text(json.dumps(allj,indent=2));print('Exact source even ordinals',len(flat),'distinct generators',len(allj),'real Cycles source stages',sum(j['genuine_cycles_pass'] for j in allj))
