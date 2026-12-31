from pathlib import Path
import sys,json,hashlib
A,B,O=map(Path,sys.argv[1:])
a=json.loads(A.read_text());b=json.loads(B.read_text());H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
delta={'Calendar day-count physical top hinge','Calendar actual hinged day-count paper leaf'};arm={'Redhead Right Arm','Redhead | Right Arm'}
assert set(b['objects'])-set(a['objects'])==delta and not set(a['objects'])-set(b['objects'])
changes={};issues=[]
for f in range(164):
 k=str(f);x=a['frames'][k];y=b['frames'][k];assert x['camera']==y['camera']
 d=[n for n in a['objects']if x['objects'][n]!=y['objects'][n]]
 if d:changes[k]=d
 if set(d)-(arm if 17<=f<=36 else set()):issues.append([f,d])
r={'before_native_sha256':a['native_sha256'],'after_native_sha256':b['native_sha256'],'actual_old_readonly_receipt_sha256':H(A),'actual_new_readonly_receipt_sha256':H(B),'original_actual_objects':len(a['objects']),'new_objects':sorted(delta),'all164_original_camera_exact':True,'only_native_right_arm_inside_calendar_scope_changed':not issues,'actual_changed_original_objects_by_ordinal':changes,'issues':issues,'accepted_original_witness_ordinals_exact':[0,49,90,148]if all(str(i)not in changes for i in [0,49,90,148])else []}
O.write_text(json.dumps(r,indent=2)+'\n');print('original actual state delta',len(changes),'ordinals; issues',len(issues));assert not issues,issues[:3]
