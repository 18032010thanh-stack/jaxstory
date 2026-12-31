# Thiết kế trực tiếp V1.1 → V1.2 (đã triển khai công cụ; xem kết quả test)

- Hai stage mới: không dựng một bản V1 y hệt trước đó. Xem cả nguồn, giữ câu chuyện, mục tiêu, động tác, nhịp hài và thời lượng nguồn. Phong cách **hoạt hình Roblox 3D cách điệu**, không realistic.
- Registry nhân vật tách identity/donor khỏi role/location. Đổi protagonist và đổi chỗ chỉ khi mapping và ý đồ rõ. Da, tóc, mặt, rig và Misc độc lập với thiết kế áo. Không nhuộm cả shared material. Outfit mới phải là thiết kế thật, không chỉ tint áo cũ; source/target comparison tại cùng timestamp và QA quyết định.
- V1.1: thiết kế cast, trang phục, diễn xuất và camera/lens điện ảnh; cùng một timeline với nguồn, khóa script, camera/track, nhân vật, tóc/da/rig/Misc, hành động và semantic prop anchor. Không cần cả video giống nguồn trước.
- V1.2: art/set/prop/lighting/material mới là phần được sửa. Không thay cast/camera/lens/motion/timing/script đã khóa; muốn thay phải đóng/reopen V1.1 có lý do. Kiểm lại geometry/physical contact/support/frustum/occlusion/continuity trên native đã mở và hết timeline vì art đã thay.
- Asset nhỏ đặc thù: tìm free được cấp phép có thật trước; không có mẫu hợp thì tự build, ghi tìm kiếm. Furniture thường như sofa chọn tự build hoặc nguồn free đúng size/cấp phép. Architecture/room/house phụ thuộc kích thước thì tự build theo camera và support; không map T1. Chỉ dùng trường Teacher cũ khi có ngoại lệ người dùng rõ.
- Subtitle Việt, thay lời nói Anh thành VO Việt; giữ BGM/SFX đúng source clip người dùng cung cấp được phép và độc lập khi có stems xác nhận. Không gọi bản mixed/separated chưa chứng minh là nguyên gốc không đổi; báo leakage/mix provenance/timing thật. Không fetch/khôi phục bài nhạc có bản quyền từ nơi khác.
- Quy trình QA producer → independent QA → Root: producer nêu mapping, rationale, chứng cứ, phạm vi; QA nêu rule/timestamp/ảnh/clip cụ thể và lý do. Producer ACK nguyên nhân, sửa, retest trên basis mới, không gửi lại y hệt; ghi phòng ngừa/regression. Tranh chấp do Root xử lý. Không tự chấm PASS.
- Giữ nguyên công cụ receipt/resume/carry/checkpoint/restore/QA V1 đã kiểm thử. Old exact-source mode vẫn tương thích. File này là delta stage, không phải master prompt hoặc biên nhận đã chạy tập thật.

## Entry point mới (mặc định cho dự án mới)

Đây là phần bổ sung có code; giữ nguyên các quy tắc chuẩn bị, scheduling, backup external và kiểm video ở [OPERATIONS.md](OPERATIONS.md). Các job cũ sử dụng mode exact-source hoặc bỏ field workflow; dùng đúng commit tool đã pin để restore job cũ. Với job mới chọn `workflow: "stylized_stages"`. Một ảnh/pilot được người dùng yêu cầu riêng có thể dùng scope diagnostic, không gọi là final hoặc dựng bắt buộc hai bản phim.

### Một lần đọc nguồn và registry, trước khi đổi tạo hình

1. Chạy `v1.py source SOURCE.mp4 source-clock.json` riêng, giữ nguyên số frame mapping 30 fps, không kéo dài. Cả 5 agent xem trọn source, map role, goal, event, camera, props/ownership và payoff theo các ordinal. Không phải mọi actor đều có tên; dùng ID ổn định không phụ thuộc vị trí.
2. Tạo `story.json` và `contract.json` version-locked (mẫu [style-contract.example.json](style-contract.example.json)): `source_roles` chứa source actor ID + role/location; `targets` chứa donor actor ID, intent về trang phục; `mapping` bijective source role → target actor. Role swap phải khai báo có lý do (không hoán đổi nhầm protagonist với bạn cùng lớp và cũng không hoán đổi tóc/da/rig). Mỗi role swap phải có `role_anchors`: scene, output ordinal, role, stable part_id, expected actual world XYZ, tolerance và lý do. Checker đối chiếu role → target actor → loaded transform ở key beat; không chỉ tin một bảng mapping. Scene tự đặt toạ độ theo bố cục chủ đích, không dùng tọa độ mẫu làm mặc định.
3. Ví dụ ghi lại từ vòng duyệt: source lead tóc đen được thay bằng actor tóc đỏ ở chỗ ngồi chung nguồn, tóc đen đi tới vị trí cũ của đỏ. Nhân vật đỏ theo yêu cầu cuối có **streetwear đỏ-đen, boy phố và jeans**, tạo hình mới thực sự phù hợp Roblox. Các actor khác nếu đổi áo là thiết kế đơn giản, lấy style gốc, không tint cả material đến tay/da. Tóc/da/mặt/rig/Misc giữ nguyên; hai giáo viên có trang phục mới theo note. Đây là design sau khi owner sửa, không rập khuôn làm y chang cho tập khác. Nếu identity được đổi thêm có chủ đích thì phải ghi owner approval thật và hash expected cụ thể. Không coi một ảnh mặc định là sự cho phép nhuộm tóc/da.
4. Trong cùng thư mục private job, source clock, native, authoring script, story/contract, inventory, `native.json`, donor snapshot, asset/physical notes đều phải nằm trong `dependencies`. Không dùng version hiện tại của repo thay pin đã xác minh. [stylized-spec.example.json](stylized-spec.example.json) là template default. Source và tất cả ảnh/frame/audio nguồn/face texture/manifests có dữ liệu private giữ ở kho riêng; không push ra public.

### V1.1 — cast/outfit + camera/acting

- Tạo donor native snapshot bằng `style-collect` trên donor rig/cast chuẩn, bảo đảm có mapping ổn định và cùng trạng thái Misc trung lập khi so sánh identity. Donor snapshot phải đúng canonical file/asset hash và licensed input; lưu riêng bằng chứng identity actual. Không tự xây donor giả để qua test. Nếu format native chuyển sang default R6 với texture vùng da/vải chung, producer phải tách đúng vùng vật liệu/mặt hoặc chuẩn bị evidence mask rõ ràng; tool chỉ kiểm vùng được khai báo, không tự suy ra semantic da/vải từ pixel.
- Inventory object **đầy đủ**, mỗi object một owner. Ví dụ cấu trúc:
  ```json
  {
    "actors":{"red":{"parts":[
      {"object":"RedRig","part_id":"body-rig"},
      {"object":"RedHead","part_id":"head","material_roles":{"0":"skin","1":"face"}},
      {"object":"RedHair","part_id":"hair","material_roles":{"0":"hair"}},
      {"object":"RedJacket","part_id":"jacket","material_roles":{"0":"wardrobe"}}
    ]}},
    "art":{"Floor":{"category":"set","collision_check":true,"asset_id":"floor"}},
    "cameras":["Camera"],
    "prop_anchors":{"book":"BookAnchor"},
    "support_probes":[{"id":"red-sole","object":"RedFoot","local_point":[0,0,-0.1],"distance":4}]
  }
  ```
  Đây chỉ là đoạn schema, không hoàn chỉnh theo một scene. Mọi mesh slot phải được phân vùng `skin|hair|face|wardrobe|accessory`; actual UV/topology + material/texture state kiểm identity. Nếu không có vùng (vd actor tóc trọc) ghi `absent_regions` với lý do thật. Với original native joint không phải ARMATURE, khai báo part `native_joint:true,rest_id` đúng rig/canonical rest proof. Không tự tạo wrist/ankle. Tool so evaluated transform/pose và material per-frame; không xác nhận rig donor authenticity thay QA. Dynamic/tiled texture và rig cần handler ngoài phải bake/chuẩn bị có quyền, không autoexec script lạ.
- `style-collect` mở lại native bằng Blender autoexec off, thu actual evaluated actor mesh/bone/matrix/material, lens/camera clip/view, prop anchor transform, art state, BVH intersection candidates actor–art và prop–architecture/prop, camera projection/head-to-camera ray và declared support probes cho **từng output ordinal**. Hashes được tạo từ actual loaded state; không gọi planned/generated pose list là evidence. Camera/actor/prop transforms chặn thay đổi ở V1.2. Không dùng center frustum/ray hay BVH intersection count làm PASS tự động; occlusion silhouettes và contact phải do QA đánh giá thực. Supplied script/story lock theo SHA; native asset identity and Misc phải được QA kiểm actual.
- Asset ledger `assets.json` có `{"schema":1,"assets":{...}}`. Mỗi object art trừ light/effect phải có asset ID. Record `category` (specialized_small/furniture/architecture/large_prop/other), `method` (self_build/free_licensed/approved_teacher_school), `provenance`, `fit_note`. Free licensed cần source URL thật, license, evidence file ref. Small specialized cần `search_attempts:[{"query":"...","outcome":"..."}]` và lý do fallback khi tự build. Architecture self-build trừ đúng scope `teacher_school_only` + owner approval file ref. Mọi evidence asset/owner approval/physical phải nằm trong dependencies của scene để checkpoint có đủ. File ref format `{"path":"private-file.ext","sha256":"EXPECTED_SHA256"}` tương đối trong job. Không đưa asset không có quyền.
- `physical.json` lấy snapshot SHA và native SHA actual; `{"status":"PASS","method":"actual_loaded_native_review","producer":"agent-X","qa":"qa-agent","root":"coordinator","native_sha256":"...","snapshot_sha256":"...","evidence":[FILE_REF],"ranges":[{"range":[0,119],"checks":...,"reviewed_intersections":[...]}]}`. 6 checks: ground_support, prop_contact_collision, environment_collision, frustum, occlusion, continuity; từng check `{"status":"PASS","basis":"actual evidence explanation"}`, hoặc SOURCE_INTENT_NA có lý do nguồn (không coi lỗi là N/A). Ranges phải phủ đủ timeline. Mọi BVH intersection candidate (actor/art hoặc prop/art) cần disposition `{"actor":"actual object name","art":"actual art object","status":"INTENTIONAL_CONTACT|FALSE_POSITIVE","basis":"specific checked explanation"}`. Producer/QA/root độc lập đánh giá actual, không tự gán PASS chỉ vì collector chạy.

```sh
V=production-v1-system/v1.py
D=private-work/donor
J=private-work/scene-01/V1.1
python3 "$V" style-collect "$D" "$D/native.json"
# Copy exact donor snapshot into J/donor.json, create approved contract and other locked evidence.
python3 "$V" style-collect "$J" "$J/native.json"
# Fill actual physical review and asset provenance after inspecting collected checks.
python3 "$V" init "$J"
python3 "$V" checkpoint "$J" private-store-staging v11-native
# Store external and verify independent readback before expensive work.
python3 "$V" render "$J" --threads 2 --only 0:0 --only 119:119
python3 "$V" style-witness "$J" /path/to/authorized-source.mp4 private-work/v11-review/witness-0 0
python3 "$V" style-witness "$J" /path/to/authorized-source.mp4 private-work/v11-review/witness-119 119
# Fill review.json with producer/qa/root real review and hashes, then:
python3 "$V" style-lock-v11 "$J" private-work/v11-review/review.json private-work/v11-lock.json
```

Example range is 0–119 only; choose actual key frames/action changes. No requirement to render an entire exact-source remake or separate pre-render phase. V1.1 reviews native animation and native rendered source/modified witnesses, including purposeful lens/framing compared source; use meaningful angles, protect comedic staging and timing. `style-witness` extracts actual matching source ordinal from owner file SHA and copies committed actual rendered PNG. Store side-by-side evidence privately. Review requires 2 distinct actual witness times when range has more than one frame, actual image SHA/PTS/output clock, true issue ledger, producer/QA/root review of these six keys: role_identity, wardrobe_and_skin_hair, camera_acting_story, timing_humor, physical, stage_delta. Human/AI must review full coherent story and actual poses, not infer quality from count/hashes.

Private review JSON (all file refs within review directory):
```json
{"producer":"agent-X","qa":"qa-agent","root":"coordinator","status":"PASS",
 "job_sha256":"CURRENT_JOB_SHA","contract_sha256":"CONTRACT_SHA",
 "checks":{"role_identity":{"status":"PASS","evidence":"actual rationale and witness"},"wardrobe_and_skin_hair":{"status":"PASS","evidence":"..."},"camera_acting_story":{"status":"PASS","evidence":"..."},"timing_humor":{"status":"PASS","evidence":"..."},"physical":{"status":"PASS","evidence":"..."},"stage_delta":{"status":"PASS","evidence":"..."}},
 "issue_ledger":{"path":"issues.jsonl","sha256":"ACTUAL_SHA"},
 "witnesses":[{"path":"witness-0/witness.json","sha256":"ACTUAL_SHA"},{"path":"witness-119/witness.json","sha256":"ACTUAL_SHA"}]}
```

The stage lock contains exact protected actor/camera/semantic prop motion across *every* output ordinal, wardrobe/skin/hair/face/rig, script/clock and source role mapping. Do not recycle old approval into another job. If camera or cast/motion must change, reopen V1.1 with new attempt and QA retest; V1.2 only upon newly locked V1.1.

### V1.2 — chỉ art/set/props/lighting/material

Copy V1.1 lock into V1.2 job dependencies as `"v11_lock":"v11-lock.json"`, same source contract/story/donor data and same cast and role map. Final set/props can add/delete or replace art meshes and lighting; prop animation via the same semantic transform anchor remains unchanged. Do not attach new art to actor to sneak through gate. Update art inventory, search/license ledger, native, and physical evidence. Collect actual loaded state and init: any protected motion/lens/material/actor/timing change fails; any new geometry candidate without actual reviewed disposition fails. Reassess source goal and comedy after set change; no obstacle/actor occlusion/hand prop/ground shift unfixed. Reuse exact compatible frames via previous proven carry only within same stage; cross-stage carry blocked. Final V1.2 render fresh evidence, not V1.1 pixel carry.

```sh
K=private-work/scene-01/V1.2
python3 "$V" style-collect "$K" "$K/native.json"
# Review actual new art geometry/contact/occlusion across full timeline.
python3 "$V" init "$K"
python3 "$V" checkpoint "$K" private-store-staging v12-native
python3 "$V" render "$K" --threads 2 --limit 16
# Checkpoint/verified actual external backup, then missing-only.
python3 "$V" render "$K" --threads 2
python3 "$V" picture "$K" private-work/v12-review/scene
python3 "$V" style-witness "$K" /path/to/authorized-source.mp4 private-work/v12-review/witness-0 0
# Repeat at key source times and scene exit; QA sees actual full muted MP4 phone-size plus source.
python3 "$V" style-review-v12 "$K" private-work/v12-review/review.json private-work/v12-review/approval.json
```

V1.2 review adds `scene_video` and `picture_receipt` file refs, `whole_scene_muted_review` and `actual_seam_review` notes. Verify scene continuity both directions when neighbors exist. Reviewer IDs are actual agent IDs, not signatures generated by the tool. It is a proof consistency checker, not authority on comedy, geometry intent or artistic quality. Stage approval captures exact current SHA; Root checks whole assembled film again.

### QA exchange: lỗi thật, không gửi bản y hệt

Producer informs QA of source→target role mapping, desired wardrobe/CAMERA and exact delta, scene/rule/timestamp, current job and render hashes, actual witness & physical findings. QA either PASS with reason/evidence or FAIL with exact timestamp, subject, rule, basis+evidence and why a source deviation is not the agreed intent. Producer ACK root cause and planned fix before generating another attempt; FIX declares new basis, fix and regression prevention and new evidence. Independent QA retests exact new basis, records PASS or FAIL. Same rule/time/subject must reuse original issue ID. Root resolves dispute without auto PASS; no identical submissions or producer self-pass. CLI append-only JSONL:
```sh
python3 "$V" style-issue-add private-work/v11-review/issues.jsonl PRIVATE_EVENT.json
python3 "$V" style-issues private-work/v11-review/issues.jsonl
```
Event keys always issue_id, event, by, role, timestamp_utc, basis_sha256. FAIL extras rule, source_pts, subject, reason, evidence; ACK extras root_cause, fix_plan; FIX extras fix, regression_prevention, retest_evidence; PASS extras reason, evidence; ESCALATE reason; ROOT_RESOLVE resolution. Stage lock/review rejects open issues. All evidence should be real hash-linked files, kept privately; helper checks protocol/identity only, not actual agent credentials.

### Âm thanh Việt và phụ đề

English dialogue → Vietnamese VO, phụ đề Việt. Keep source BGM/SFX when actual independent user-supplied stems authorized, not external protected music retrieval or recreation. Existing private source audio may be mixed; do not claim exact BGM/SFX preservation after uncertain source separation. Separate processing, objective leakage/timing and actual listening (if possible) recorded. If impossible to isolate without English bleeding through, report; original-only substitutes only with owner-approved scope, never call substitute original. WAV final 48k stereo PCM16, exactly 1600 samples/channel/output frame, no duration extension. Audio manifest stores actual independent stems rights/provenance, translated VO/subtitle hashes, master hash, language/channel/leakage review. Staged CLI checks SRT parse/range and when independent source BGM/SFX proof available requires exact PCM-sample sum of unchanged stems+VI VO at matching clock, not mixed dialogue overlay. Human checks acoustic semantics, vocal intelligibility, leak, music/SFX identity. `style-audio-check AUDIO.json MIX.wav OUTPUT_FRAME_COUNT SOURCE_SHA256` verifies technical evidence before compose. For final candidate:
```sh
python3 "$V" compose private-audio/mix.wav private-work/V1.2-output "$K" \
 --audio-evidence private-audio/audio.json --scene-review private-work/v12-review/approval.json
```
For multiple scenes supply all complete V1.2 jobs in source order; every scene review in corresponding order. Actual Vietnamese subtitle SRT is burnt into final mute+AV picture; full QA muted no captions previously checked via scene-mute. Full assembled AV picture frame clock and silent/AV decoded frame equality checked, then Root reviews actual result; no technical checker declares final artist/audio PASS. No audio of user source published here.

### Bổ sung bảo đảm không mất chứng cứ

- Stage2 approval.json phải ở ngay cạnh review.json cùng actual source/render witnesses và scene picture/receipt. Compose đọc lại toàn bộ proof hiện hành và so approval đã lưu; không cho đi qua một JSON chỉ tự ghi PASS. Stage1 lock giữ actual witness metadata / checks / issue digest; lưu toàn bộ review directory, ảnh và ledger ở kho private, không chỉ lock JSON. Role anchor so tọa độ actual theo camera/blocking đã định.
- Mixed/separated hoặc substitute phải pin actual `bed` + bed_provenance, mix PCM chính xác bed + VO VI. Mixed chưa đo leakage có thể phân tích và báo blocker, nhưng **không xuất ứng viên AV V1.2** với ngầm định đã thay thoại. Nếu có đo leakage, cần file evidence thật, và ghi rõ không bảo đảm nguyên gốc. Substitute cần owner_substitute_approval file ref; không nói original source. Nếu chỉ có mix không thể sạch, vẫn xuất silent/internal; báo giới hạn âm thanh. Audio proof schema mẫu: [style-audio.example.json](style-audio.example.json).
- QA FAIL đã PASS mà tái xuất hiện trên basis mới dùng same issue_id và regression_reason, không tạo issue mới hay bỏ qua. Recovery plan vẫn theo các exact job hash và verified external checkpoint trước production.
