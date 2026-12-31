# Thiết kế trực tiếp V1.1 → V1.2 (đã triển khai công cụ; xem kết quả test)

- Hai stage mới: không dựng một bản V1 y hệt trước đó. Xem cả nguồn, giữ câu chuyện, mục tiêu, động tác, nhịp hài và thời lượng nguồn. Phong cách **hoạt hình Roblox 3D cách điệu**, không realistic.
- Registry nhân vật tách identity/donor khỏi role/location. Đổi protagonist và đổi chỗ chỉ khi mapping và ý đồ rõ. Da, tóc, mặt, rig và Misc độc lập với thiết kế áo. Không nhuộm cả shared material. Outfit mới phải là thiết kế thật, không chỉ tint áo cũ; source/target comparison tại cùng timestamp và QA quyết định.
- V1.1: thiết kế cast, trang phục, diễn xuất và camera/lens điện ảnh; cùng một timeline với nguồn, khóa script, camera/track, nhân vật, tóc/da/rig/Misc, hành động và semantic prop anchor. Không cần cả video giống nguồn trước.
- V1.2: art/set/prop/lighting/material mới là phần được sửa. Không thay cast/camera/lens/motion/timing/script đã khóa; muốn thay phải đóng/reopen V1.1 có lý do. Kiểm lại geometry/physical contact/support/frustum/occlusion/continuity trên native đã mở và hết timeline vì art đã thay.
- Asset nhỏ đặc thù: tìm free được cấp phép có thật trước; không có mẫu hợp thì tự build, ghi tìm kiếm. Furniture thường như sofa chọn tự build hoặc nguồn free đúng size/cấp phép. Architecture/room/house phụ thuộc kích thước thì tự build theo camera và support; phải tự build bối cảnh; không dùng map/environment dựng sẵn. Chỉ dùng trường Teacher cũ khi có ngoại lệ người dùng rõ.
- **Production render chỉ GitHub Actions runner miễn phí thực sự được phép, không cloud/paid fallback; [runner admission/shards](GITHUB_RUNNERS.md).** **Mặc định Jax Family mới: script tiếng Anh, giọng tiếng Anh, phụ đề tiếng Anh; tiếng Việt chỉ nói chuyện với owner.** Giữ BGM/SFX từ nguồn người dùng cung cấp nếu có quyền và xác nhận stem độc lập sạch. Cấm nhạc/SFX tạo bằng code hoặc thuật toán. Không gọi bản mixed/separated chưa chứng minh là nguyên gốc không đổi; báo leakage/provenance/timing thật. Không fetch/khôi phục nhạc bảo hộ từ ngoài.
- Quy trình QA producer → independent QA → Root: producer nêu mapping, rationale, chứng cứ, phạm vi; QA nêu rule/timestamp/ảnh/clip cụ thể và lý do. Producer ACK nguyên nhân, sửa, retest trên basis mới, không gửi lại y hệt; ghi phòng ngừa/regression. Tranh chấp do Root xử lý. Không tự chấm PASS.
- Giữ nguyên công cụ receipt/resume/carry/checkpoint/restore/QA V1 đã kiểm thử. Mode exact-source cũ giữ tương thích bằng pin tool đúng phiên bản; tool mới chỉ nhận exact historic production có hồ sơ explicit và không bỏ audio provenance. File này là delta stage, không phải master prompt hoặc biên nhận đã chạy tập thật.

## Entry point mới (mặc định cho dự án mới)

Đây là phần bổ sung có code; giữ nguyên các quy tắc chuẩn bị, scheduling, backup external và kiểm video ở [OPERATIONS.md](OPERATIONS.md). Các job cũ sử dụng mode exact-source hoặc bỏ field workflow; dùng đúng commit tool đã pin để restore job cũ. Chế độ cũ không phải đường tắt cho audio production mới. Với job Jax Family mới chọn `workflow: "stylized_stages"`. Một ảnh/pilot được người dùng yêu cầu riêng có thể dùng scope diagnostic, không gọi là final hoặc dựng bắt buộc hai bản phim.

### Một lần đọc nguồn và registry, trước khi đổi tạo hình

1. Chạy `v1.py source SOURCE.mp4 source-clock.json` riêng, giữ nguyên số frame mapping 30 fps, không kéo dài. Cả 5 agent xem trọn source, map role, goal, event, camera, props/ownership và payoff theo các ordinal. Không phải mọi actor đều có tên; dùng ID ổn định không phụ thuộc vị trí.
2. Tạo `story.json` và `contract.json` version-locked (mẫu [style-contract.example.json](style-contract.example.json)): `source_roles` chứa source actor ID + role/location; `targets` chứa donor actor ID, intent về trang phục; `mapping` bijective source role → target actor. Role swap phải khai báo có lý do (không hoán đổi nhầm protagonist với bạn cùng lớp và cũng không hoán đổi tóc/da/rig). Mỗi role swap phải có `role_anchors`: scene, output ordinal, role, stable part_id, expected actual world XYZ, tolerance và lý do. Checker đối chiếu role → target actor → loaded transform ở key beat; không chỉ tin một bảng mapping. Scene tự đặt toạ độ theo bố cục chủ đích, không dùng tọa độ mẫu làm mặc định.
3. **Jax Family registry canonical:** Redhead là anh trai lớn và main actor mặc định, tóc đỏ/da/mặt/native rig/Misc đã khóa, áo khoác đỏ-đen streetwear, áo đen bên trong, dây chuyền hình ngôi sao, jeans. Đọc và pin đúng branch `jax-family` (Root quản lý, branch hệ thống riêng; không merge hoặc sửa video tại đây). Phân biệt **người con trai lớn tóc đen áo đen của muscular Dad** (vai chính cũ được Redhead thay) với **em trai nhỏ tóc đen áo đen**, hai identity hoàn toàn riêng. Đừng nhìn nhãn kỹ thuật Lead hoặc tóc/áo giống nhau rồi gán em trai. Map từ full-source role evidence actual. Nếu Redhead không có trong nguồn, ghi explicit `canonical_family_recast` từ older black-haired source role đến pinned Redhead donor; không trộn hai identity. Nếu cả hai có trong nguồn, swap intentional một lần đúng mapping và role anchors. 
   - Trường hợp Teacher đã đổi: **old technical Lead là học sinh phụ**, giữ vị trí ghế đã swap và bộ sách mới; không chạy recast lần nữa. Project contract ghi `teacher_existing_recast` với evidence, flag preserve và no reapply, không tự gán là em nhỏ. Chỉ dùng native trường học hiện có nếu được phép rõ.
   - Các actor khác nếu đổi áo thì thiết kế mới phù hợp style, không tint cả material đến da tay. Không tự đổi tóc/da/mặt/rig vì đổi outfit. Redhead đặc biệt khóa identity và outfit elements; nếu donor canonical đã đúng outfit thì `wardrobe: "preserve"`, nếu đang tạo outfit lần đầu thì `new_design` có evidence mới thật.
   - `project` contract: id=`jax_family`, branch=`jax-family`, commit=actual verified Git commit, lifecycle=`new`, canonical_donor_evidence. Mỗi source role có family_role/story_lead, whole_source_role_rationale và role_evidence. Mỗi target có canonical_actor_id, family_role và story_assignment. Các actor không xuất hiện không bịa vào. Form mẫu chỉ là ví dụ, pin branch chính xác trước khi dùng.
   - `language_policy` mặc định mode=`english_family_default`, script/voice/subtitle=`en`; actual `dialogue_script` file reference + script_language_review khóa cùng story. Chỉ job historic cũ thực sự có explicit owner approval đúng episode và historic system pin mới dùng `historic_vi_explicit`; không dùng cho new Jax Family.
4. Trong cùng thư mục private job, source clock, native, authoring script, English dialogue script, story/contract, inventory, `native.json`, donor snapshot, asset/physical notes đều phải nằm trong `dependencies`. Không dùng version hiện tại của repo thay pin đã xác minh. [stylized-spec.example.json](stylized-spec.example.json) là template default. Source và tất cả ảnh/frame/audio nguồn/face texture/manifests có dữ liệu private giữ ở kho riêng; không push ra public.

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
- Asset ledger `assets.json` có `{"schema":1,"assets":{...}}`. Mỗi object art trừ light/effect phải có asset ID. Record `category` (specialized_small/furniture/architecture/environment/large_prop/other), `method` (self_build/free_licensed/approved_teacher_school), `provenance`, `fit_note`. Free licensed cần source URL thật, license, evidence file ref. Small specialized cần `search_attempts:[{"query":"...","outcome":"..."}]` và lý do fallback khi tự build. Architecture/environment self-build; art set/environment phải map vào architecture/environment ledger, furniture/prop độc lập thì classify prop. Ngoại lệ architecture đúng scope `teacher_school_only` + owner approval file ref. Mọi evidence asset/owner approval/physical phải nằm trong dependencies của scene để checkpoint có đủ. File ref format `{"path":"private-file.ext","sha256":"EXPECTED_SHA256"}` tương đối trong job. Không đưa asset không có quyền.
- `physical.json` lấy snapshot SHA và native SHA actual; `{"status":"PASS","method":"actual_loaded_native_review","producer":"agent-X","qa":"qa-agent","root":"coordinator","native_sha256":"...","snapshot_sha256":"...","evidence":[FILE_REF],"ranges":[{"range":[0,119],"checks":...,"reviewed_intersections":[...]}]}`. 6 checks: ground_support, prop_contact_collision, environment_collision, frustum, occlusion, continuity; từng check `{"status":"PASS","basis":"actual evidence explanation"}`, hoặc SOURCE_INTENT_NA có lý do nguồn (không coi lỗi là N/A). Ranges phải phủ đủ timeline. Mọi BVH intersection candidate (actor/art hoặc prop/art) cần disposition `{"actor":"actual object name","art":"actual art object","status":"INTENTIONAL_CONTACT|FALSE_POSITIVE","basis":"specific checked explanation"}`. Producer/QA/root độc lập đánh giá actual, không tự gán PASS chỉ vì collector chạy.

```sh
V=production-v1-system/v1.py
D=private-work/donor
J=private-work/scene-01/V1.1
python3 "$V" style-collect "$D" "$D/native.json"
# Copy exact donor snapshot into J/donor.json, create approved contract and other locked evidence.
python3 "$V" style-collect "$J" "$J/native.json"
# Fill actual physical review and asset provenance after inspecting collected checks.
# Initialize on actual authorized GitHub prepare runner (pinned runtime).
python3 "$V" init "$J"
python3 "$V" checkpoint "$J" private-store-staging v11-native
# Verified external backup first. Root plans only the requested witnesses.
python3 "$V" runner-partition "$J" private/capacity.json private/v11-plan.json --workers 1 --only 0:0 --only 119:119
# Each actual GitHub worker: render assigned shard only.
python3 "$V" render "$SHARD_JOB" --threads 2 --runner-plan "$PLAN" --shard shard-01 --runner-proof "$JOB_PROOF"
# Root combines actual completed GitHub job and artifact evidence.
python3 "$V" runner-aggregate "$J" private/v11-plan.json private/v11-provider-results.json private/shard-01
python3 "$V" style-witness "$J" /path/to/authorized-source.mp4 private-work/v11-review/witness-0 0
python3 "$V" style-witness "$J" /path/to/authorized-source.mp4 private-work/v11-review/witness-119 119
# Fill review.json with producer/qa/root real review and hashes, then:
python3 "$V" style-lock-v11 "$J" private-work/v11-review/review.json private-work/v11-lock.json
```

Example range is 0–119 only; choose actual key frames/action changes. No requirement to render an entire exact-source remake or separate pre-render phase. Before full expensive stage output, use the actual evaluated whole-episode camera/world check in [CINEMATIC_REGRESSION.md](CINEMATIC_REGRESSION.md), with source-motivated camera plan and continuous trajectories. Both stage locks and final compose validate it. V1.1 reviews native animation and native rendered source/modified witnesses, including purposeful lens/framing compared source; use meaningful angles, protect comedic staging and timing. `style-witness` extracts actual matching source ordinal from owner file SHA and copies committed actual rendered PNG. Store side-by-side evidence privately. Review requires 2 distinct actual witness times when range has more than one frame, actual image SHA/PTS/output clock, true issue ledger, producer/QA/root review of these six keys: role_identity, wardrobe_and_skin_hair, camera_acting_story, timing_humor, physical, stage_delta. Human/AI must review full coherent story and actual poses, not infer quality from count/hashes.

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
# Actual authorized GitHub prepare runner:
python3 "$V" init "$K"
python3 "$V" checkpoint "$K" private-store-staging v12-native
# Root checks real free capacity; use 2 here only if authorized, else available lower count or stop.
python3 "$V" runner-partition "$K" private/capacity.json private/v12-plan.json --workers 2
python3 "$V" render "$SHARD_JOB" --threads 2 --limit 16 --runner-plan "$PLAN" --shard shard-01 --runner-proof "$JOB_PROOF"
# Independent runner jobs for every allocated core; real external checkpoint and missing-only same context.
python3 "$V" render "$SHARD_JOB" --threads 2 --runner-plan "$PLAN" --shard shard-01 --runner-proof "$JOB_PROOF"
python3 "$V" runner-aggregate "$K" private/v12-plan.json private/v12-provider-results.json private/shard-01 private/shard-02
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

### Âm thanh, giọng và phụ đề tiếng Anh — chính sách production

- Kịch bản thoại, voice và subtitle của thành phẩm Jax Family mới luôn tiếng Anh. Tiếng Việt chỉ dùng trao đổi với owner. Source có tiếng Anh được giữ thoại English có quyền nếu phù hợp; nếu cần thay hoặc source nói ngôn ngữ khác, thay thành VO English đã được phép, không overlay lên dialogue cũ. Hợp đồng script hash và QA language review cùng audio manifest. Không xác định giọng hoặc ngôn ngữ từ tên file hay metadata alone.
- **Cấm tuyệt đối tạo nhạc nền hoặc SFX bằng code/procedural/algorithmic (kể cả tự tổng hợp waveform, Foley, phonk, ambience, tiếng cười/đánh).** Không dùng library cũ đã deprecated/xóa gồm các âm code-generated; không tìm cách tái sinh chúng. Music/SFX chỉ dùng source người dùng cung cấp có quyền và evidence sạch, hoặc actual existing recording/licensed asset trong nguồn authorized, đúng license, không truy xuất nhạc bảo hộ từ external. Voice chỉ thu âm thật có quyền hoặc approved speech tool khi owner chọn. Code chỉ trim/mix/retime/separate/convert, không tự compose/synthesize nhạc/SFX. Numerical synthetic audio trong smoke fixtures tuyệt đối test-only, không đưa vào production.
- `audio_provenance` mandatory policy `recorded_or_authorized_audio_only_v1`, generation_policy `no_procedural_or_code_generated_music_sfx`, components đầy đủ `voice,bgm,sfx` hoặc `voice,bed`. Với mỗi component, bind `asset` exact file ref, origin enum, actual rights_evidence, actual input_recordings refs, acquisition, derivation_steps, note, procedural_or_code_generated=false. User supplied source needs source_sha256 exact; license cần license_note; approved speech tool cần owner_speech_approval ref. Approved speech origin chỉ cho voice, không music/SFX. Không thể ngửi PCM để tự xác minh provenance; producer/QA kiểm quyền và nguồn thật, tool reject thiếu/khác origin, file hash, unauthorized method.
- Independent original stems only nếu actual authorized user supplied BGM/SFX độc lập đúng source/timing. Mix PCM16 48k stereo chính xác stem sum + authorized English voice (không code-gen). Đo SRT bounds, sample clock và mix parity; kiểm actual sync, pronunciation, meaning, loudness/no clipping, leakage và hearing riêng. Giữ BGM/SFX thực nếu thật sự sạch. Mixed/separated unverified không claim original unchanged; measurement và disclosure, actual bed + actual approved voice. Nếu chưa đo leakage thì block AV, vẫn giữ mute/internal. Nếu source bed không sạch, chỉ thay bằng **authorized recorded substitute** có owner_substitute_approval và provenance; không coi là original. Không voice/SFX/music từ procedural library. 
- `style-audio-check AUDIO.json MIX.wav OUTPUT_FRAME_COUNT SOURCE_SHA256 --job JOB` kiểm proof gắn đúng English dialogue script lock. Nếu bỏ --job, chỉ là kiểm cấu trúc mặc định tiếng Anh, không đủ production release. `--fixture-test` chỉ numeric synthetic test và output proof ghi không production. Mẫu [style-audio.example.json](style-audio.example.json). Legacy Vietnamese chỉ được kiểm trên actual historic job đã khóa explicit exception, không default.
- Final English SRT burn-in trên cả mute+AV; muted scene trước caption phục vụ QA. Để ghép final:
```sh
python3 "$V" compose private-audio/mix.wav private-work/V1.2-output "$K" \
 --audio-evidence private-audio/audio.json --scene-review private-work/v12-review/approval.json
```
For multiple scenes supply all complete V1.2 jobs in source order; every scene review in corresponding order. Full assembled AV picture frame clock and silent/AV decoded frame equality checked, then Root reviews actual result; no technical checker declares final artist/audio PASS. No audio of user source published here.

### Bổ sung bảo đảm không mất chứng cứ

- Stage2 approval.json phải ở ngay cạnh review.json cùng actual source/render witnesses và scene picture/receipt. Compose đọc lại toàn bộ proof hiện hành và so approval đã lưu; không cho đi qua một JSON chỉ tự ghi PASS. Stage1 lock giữ actual witness metadata / checks / issue digest; lưu toàn bộ review directory, ảnh và ledger ở kho private, không chỉ lock JSON. Role anchor so tọa độ actual theo camera/blocking đã định.
- Mixed/separated hoặc substitute phải pin actual `bed` + bed_provenance, mix PCM chính xác bed + approved English VO (historic VI chỉ explicit exception). Mixed chưa đo leakage có thể phân tích và báo blocker, nhưng **không xuất ứng viên AV V1.2** với ngầm định đã thay thoại. Nếu có đo leakage, cần file evidence thật, và ghi rõ không bảo đảm nguyên gốc. Substitute phải là authorized recorded audio, có owner_substitute_approval file ref; không nói original source và không được sinh code/procedural. Nếu chỉ có mix không thể sạch, vẫn xuất silent/internal; báo giới hạn âm thanh. Audio proof schema mẫu: [style-audio.example.json](style-audio.example.json).
- QA FAIL đã PASS mà tái xuất hiện trên basis mới dùng same issue_id và regression_reason, không tạo issue mới hay bỏ qua. Recovery plan vẫn theo các exact job hash và verified external checkpoint trước production.
