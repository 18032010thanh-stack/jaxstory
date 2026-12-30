"""Validate complete current actual S11 native guards, including the procedural atmospheric stinger. No source reference media."""
from pathlib import Path
import json,sys
P=Path(sys.argv[1])
cl=json.loads((P/'s11_classroom_native_geometry_guard.json').read_text());booth=json.loads((P/'s11_booth_actual_native_guard.json').read_text());hall=json.loads((P/'s11_hall_native_geometry_phone_release_guard.json').read_text());stinger=json.loads((P/'s11_original_stinger_native_vfx.json').read_text())
assert len(cl)==56 and len(booth)==75 and len(hall)==61 and len(stinger)==13 and sorted(r['f'] for r in cl+booth+hall+stinger)==list(range(2154,2359))
assert all(not (r['all_original_actual_role_environment_and_prop'] or r['all_actual_cross_role'] or r['all_nonadjacent_self_and_nonzero_shoulder'] or r['actual_camera_inside_solid']) and r['fixed_true_prior_seat_root_and_original_legs'] for r in cl)
assert all(not (r['actual_original_role_environment_and_prop'] or r['actual_nonadjacent_original_self'] or r['actual_camera_inside_geometry']) and r['same_ON_AIR_red_light'][0]>.9 and r['original_coffee_chest_stain_physically_attached'] for r in booth)
assert all(not (r['actual_stock_body_environment'] or r['nonadjacent_original_stock'] or r['phone_wrong_stock_or_environment'] or r['wearable_wrong_stock'] or r['camera_inside_actual_solid']) and r['source_material_pallor_step']==16 and r['all_original_nine_grade_parents'] and all(r['all_original_nine_page_grades'].values()) for r in hall)
assert all(r['actual_phone_owner']==('held' if r['f']<=2313 else ('released' if r['f']<2324 else 'landed')) for r in hall) and len({r['same_original_unique_phone_id'] for r in hall})==1
assert all(r['authored_3D_procedural_volume_clouds']==18 and r['no_original_source_scene_pixels'] and r['no_character_or_weapon'] for r in stinger)
assert len({repr(r['actual_cloud_shape_and_translation_signature']) for r in stinger})==13 and len({r['original_visual_light_energy'] for r in stinger})>4
print("Complete 205 actual native physical/state rows verified")
