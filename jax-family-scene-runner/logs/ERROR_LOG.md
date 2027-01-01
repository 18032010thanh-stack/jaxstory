# JAX FAMILY — ERROR LOG (append-only)

Cập nhật 01/01/2027 09:06 (UTC+7). Log lỗi thực tế và lỗi quy trình; không bao giờ xóa lỗi đã sửa. Mọi trạng thái numeric/native không phải PASS hình. Dữ liệu video gốc, ảnh đối chiếu, rig/audio/frame thô và key không công khai; chỉ log mô tả, mã hash và code an toàn.

## Lỗi cảnh — A5 kiểm định độc lập

### WIFE-S01-FRAMING-01 — Redhead dismissive hand + removed sneakers
- Nguồn: 5.967s; luật: camera_acting_story; failed basis `97c8a4b33015a28c384f1a1ef1ad1273b18ae8662957cac5c173d4b2407cd287`.
- Lỗi: Native180 hand x=1.08; shoes extend below frame y=-.095/-.070.
- Sửa/tiến độ: A5 numerical retest: native 180 hand x=.842, shoe bottom .083/.103 in frame.
- Phòng lặp: Chừa safe margin cho gesture và prop payoff; kiểm full bbox và camera cut neighbors.
- Trạng thái: **FIX CHECKED NUMERICALLY / rendered review pending**.
- Evidence private SHA-256: `f2a402d31d34db1b74aa1e9f01dddb2b45ca61f8dddc2d06a1fdfed13bb53e89`.

### WIFE-S01-GAIT-01 — Redhead stance soles
- Nguồn: 0.000s; luật: physical; failed basis `e1de873480c105148fdc25ff995109fb8cf0a30c1f4f33af90cd1655f21c1356`.
- Lỗi: Y locked but stance X excursions .330–.381 world; slipping laterally.
- Sửa/tiến độ: Y lock ban đầu đúng nhưng X drift .330–.381. Producer bù X/Y, retest mới đang chạy.
- Phòng lặp: Sole anchor cố định XYZ khi stance, swing clear, giữ độ dài rig; kiểm continuous motion và từng bước.
- Trạng thái: **FIX IN PROGRESS / A5 retest pending**.
- Evidence private SHA-256: `b9890607c54bf83f9c2efdcac6ff1e1842dc38b134a6fbfd3d83c1a0b6ecf562`.

### PARKING-S01-GAIT-01 — Redhead and Dad gait
- Nguồn: 0.000s; luật: physical; failed basis `88a36b1cbab08fcef09ed32527706b6cc4853326b10932822d58e25990bea89a`.
- Lỗi: Both Jax soles continuously touch and drift >13 world units over 147f. Dad no contiguous near-floor stance segment.
- Sửa/tiến độ: Producer new basis e07fb72951ae…: stance minZ=0, anchor drift 0.000, swing clearance Jax tới .145, Dad .200.
- Phòng lặp: Không slide root hai chân chạm đất; alternating stance/swing natural, kiểm toàn 147 frame, visual motion.
- Trạng thái: **CORRECTED NATIVE / A5 retest pending**.
- Evidence private SHA-256: `04928a19ac849e3e5bcd4f6c1abcd903fed69c85da095169a3c8ccdc6b1724d3`.

### DAD-S01-CONTACT-01 — Dad right hand vs toothbrush
- Nguồn: 1.767s; luật: physical; failed basis `1768d8f8db17bb8b555093e44355fe805c0072f78d3eb654b67edbc64c15c37c`.
- Lỗi: Evaluated mesh nearest gap 1.018–1.039 at f54/63/77/84; never contacts brush, defeating failed-lift gag.
- Sửa/tiến độ: Producer job3: chỉnh khoảng cách bàn chải, tiếp xúc BVH mới chờ A5.
- Phòng lặp: Hand-to-prop actual surface/contact, không đo center thôi; không kéo giãn tay.
- Trạng thái: **CORRECTED NATIVE / A5 retest pending**.
- Evidence private SHA-256: `e731bd2752d48174f2375e5843d08f9f813661d218ed2141d5cc37cbc0be6033`.

### TALL-S01-PHOTO-01 — Mother camera prop and mother/brother heads
- Nguồn: 2.733s; luật: camera_acting_story; failed basis `e9dcc7d4057d131b82cdba3707bf37bbe8e947407392a7de98043311945112b6`.
- Lỗi: All below screen through f83–121, so photo action invisible.
- Sửa/tiến độ: A5 yêu cầu reframe POV và hiện đúng camera/flash, producer sửa.
- Phòng lặp: Kiểm tất cả object cần cho nguyên nhân/kết quả full bbox và occlusion trong shot.
- Trạng thái: **OPEN / repair**.
- Evidence private SHA-256: `0eba2a1ce7056a085f1c54c9d00a4427ede54ec2abdb30368dda3be95194d413`.

### TALL-S01-HAT-01 — House hat
- Nguồn: 1.467s; luật: camera_acting_story; failed basis `e9dcc7d4057d131b82cdba3707bf37bbe8e947407392a7de98043311945112b6`.
- Lỗi: House x[-.30,1.322], y max1.284 at f45; source gag not fully visible.
- Sửa/tiến độ: A5 yêu cầu reframe để đọc đầy đủ nhà đội trên đầu.
- Phòng lặp: Kiểm prop gag silhouette + margins, giữ đúng scale/camera source intent.
- Trạng thái: **OPEN / repair**.
- Evidence private SHA-256: `0eba2a1ce7056a085f1c54c9d00a4427ede54ec2abdb30368dda3be95194d413`.

## Lỗi quy trình, tài nguyên và guard

### JAX-PROCESS-001 — Hệ cũ
- Lỗi: 14 cảnh đánh giá kỹ thuật nhưng người dùng loại chất lượng hình; kết quả không được mang sang bản mới.
- Sửa/phòng ngừa: Không coi số frame hay checker là duyệt hình; so cảnh thật với nguồn, QA độc lập và Root.
- Trạng thái: **REJECTED / stopped**.
- Bằng chứng: Owner stop and rejection 31/12; old project separate.

### JAX-PROCESS-002 — Sai thứ tự sản xuất
- Lỗi: Đã làm toàn bộ audio trước, không tiến từng cảnh từ V1.1 sang V1.2 như prompt. Không có render mới từ 23:47–08:54 giờ VN.
- Sửa/phòng ngừa: Giữ audio package; dựng/QA từng cảnh, không coi audio là hình đạt, không chờ vô lý.
- Trạng thái: **CORRECTED WORKFLOW / scene 01 active**.
- Bằng chứng: Owner corrections 01/01 08:54, 08:56.

### JAX-POLICY-001 — Khóa ngôn ngữ
- Lỗi: Pinned family_policy.py chỉ cho phép English với episode mới, trái yêu cầu Vietnamese voice/SRT.
- Sửa/phòng ngừa: Ngoại lệ đúng bốn episode WIFE/TALL/DAD/PARKING, owner approval khóa hash; English default giữ nguyên.
- Trạng thái: **PATCHED / code commit 591c6be86eca9072ab66d3880e6ff0dbaeca00df**.
- Bằng chứng: Verified actual four SRT script hash checks; no visual test.

### JAX-AUDIO-001 — Audio stereo hỗn hợp
- Lỗi: Không có BGM/SFX stem độc lập; model separation không bảo đảm nguyên vẹn 100%.
- Sửa/phòng ngừa: Chỉ dùng âm nguồn được phép, kiểm leakage/hiệu ứng theo cue, không tự tạo nhạc/SFX; không tuyên bố clean stem.
- Trạng thái: **KNOWN LIMITATION / audio package ready**.
- Bằng chứng: 133 cues, independent ASR proxy; listening unverified.

### JAX-CAST-001 — Redhead sai trang phục
- Lỗi: Teacher_C6 donor có áo đen logo cỏ bốn lá, quần đen, không đúng jacket đỏ-đen/necklace star/jeans đã duyệt.
- Sửa/phòng ngừa: Giữ tóc/da/mặt/rig gốc; một helper chung từ exact pinned fabric.py index 11 và masking vùng tay, không tint da.
- Trạng thái: **FIX IMPLEMENTED / render witness pending**.
- Bằng chứng: Actual packed donor torso/leg texture inspected; shared redhead_wardrobe.py.

### WIFE-S01-PACK-01 — Packed deps
- Lỗi: Collector kiểm cả packed paths; donor-relative path cũ làm fail dù used maps không thiếu.
- Sửa/phòng ngừa: Purge orphan, extract exact packed image/font bytes, relink đường dẫn tương đối và khóa dependencies; không bỏ guard.
- Trạng thái: **REPAIR IN PROGRESS**.
- Bằng chứng: Producer actual collector failure.

### PARKING-S01-OCCLUSION-01 — Camera che nhân vật
- Lỗi: A5 ray probe cho thấy Dad che Jax/baby ở shot overhead và cuối.
- Sửa/phòng ngừa: Reframe đúng source, giữ cả ba nhân vật và xe hiện rõ, kiểm actual witness.
- Trạng thái: **CORRECTION BUILT / A5 RETEST PENDING**.
- Bằng chứng: Private evaluated ray evidence.

### DAD-S01-FRAMING-01 — Camera cắt người ngồi
- Lỗi: Producer phát hiện 18 frame ngồi bị crop nhân vật.
- Sửa/phòng ngừa: Chỉnh camera và placement trước render; retest toàn 149 frame.
- Trạng thái: **NUMERIC RETEST 0/149 CLIPPED / visual pending**.
- Bằng chứng: Producer job3 actual loaded preflight.

### JAX-CAST-SCOPE-001 — Contract toàn tập vs render từng cảnh
- Lỗi: Guard kỳ vọng toàn cast ở mỗi native job, dù nhân vật sau chưa xuất hiện; dễ ép dummy actors hoặc bỏ role.
- Sửa/phòng ngừa: Xác minh registry toàn tập riêng và active scene roles thực; không thêm actor giả, không bỏ QA. Root đang xử lý guard trước lock.
- Trạng thái: **OPEN / no bypass**.
- Bằng chứng: style_guard.py set(tgt)==inventory actors; compose contract hash equality.

## Quy tắc cập nhật
- FAIL → ACK nguyên nhân → FIX hash mới → A5 retest; không ghi PASS nếu chưa xem native/render liên tục thật. Cập nhật timestamp, scene, subject, rule, source PTS, basis SHA, repro/actual evidence, phương án và regression.
- Khi sửa lỗi đã qua bước V1.1, reopen lock; sửa phạm vi ảnh hưởng, không render trùng phần không lỗi.
- Kiểm dáng đi theo stance/swing tự nhiên, không ép pose kỳ dị theo frame tham chiếu; chân trụ không trượt ngang/dọc, chân vung tách sàn, chiều dài rig cố định, xem motion thực.
- Lifecycle log không thay approval, không dùng nhận xét cũ như bằng chứng hiện tại.

## Cập nhật tiếp 01/01 09:13 ICT — lifecycle thực tế
- **WIFE-S01-FRAMING-01 RETEST_NATIVE**: Late hand and both shoe bounds now visible; actual rendered witness still pending. Trạng thái: NUMERIC_CLOSED.
- **WIFE-S01-GAIT-01 FIX**: Root X/Y analytic anchored stance, no leg stretching; retest original four stance intervals. Trạng thái: RETESTED_NATIVE.
- **WIFE-S01-GAIT-01 RETEST_NATIVE**: A5 max stance X/Y excursion <=4.77e-7; min leg residual .00754-.01089, swing .11169, rigid length 1.740000 ±1.45e-7. Shoe sole ground ±4.9e-9 in later basis. Trạng thái: NUMERIC_CLOSED / continuous visual pending.
- **WIFE-S01-CONTACT-02 FAIL**: Stock collector found arm through entry door over 34f and couch pair arm/head/torso penetration; unacceptable even during embrace. Trạng thái: REPAIRED_LOCAL.
- **WIFE-S01-CONTACT-02 RETEST_NATIVE**: Open hinge/pose/cushion corrected. A5 sampled native f1/8/16/24/32/40 zero arm-door triangles; guest leg/seat sampled zero; source reveal pair A1 tested zero. Full collector and rendered review pending. Trạng thái: NUMERIC_SAMPLE_CLOSED.
- **PARKING-S01-GAIT-01 FIX**: Alternating stance vs swing corrected; first retest found lateral drift .258-.314 Jax, .051-.062 Dad. Same defect, compensate XY using world planted sole; no new rig joints. Trạng thái: RETEST_FAILED_LATERAL.
- **PARKING-S01-GAIT-01 RETEST_NATIVE**: A5 full 147-frame exact new basis: stance X <=1.91e-6, Y <=4.77e-7; ground Jax .2399997-.2400003 on .24, Dad .14025-.14066 on .14, swing peaks .38493/.34054; visual motion/hip still pending. Trạng thái: NUMERIC_CLOSED.
- **PARKING-S01-OCCLUSION-01 RETEST_NATIVE**: A5 overhead/final heads clear, no Dad ray obstruction after reframing. Trạng thái: NUMERIC_CLOSED.
- **DAD-S01-CONTACT-01 FIX**: Actual contact obtained but hand penetrated vanity slab .157-.206 world units; root cause over-deep grip reach. Correct natural overhang handle, no stretch. Trạng thái: FIRST_RETEST_FAILED.
- **DAD-S01-CONTACT-01 RETEST_NATIVE**: A5 job4: brush actual contact f54/63/77/84, zero vanity collision. HELP pole near wrist still needs visual intent review. Trạng thái: NUMERIC_CLOSED.
- **DAD-S01-HELP-01 FAIL**: HELP sign pole intersected forearm during fall. Shorten post below palm and adjust tilt; check hand grip and whole fall, no slicing. Trạng thái: VISUAL_RETEST_PENDING.
- **TALL-S01-PHOTO-01 RETEST_NATIVE**: A5 new photo framing shows Mom/brother in screen; camera center partially hidden by Mom arm rear POV, visual flash/action must read. Trạng thái: NUMERIC_CLOSED / visual cue pending.
- **TALL-S01-HAT-01 RETEST_NATIVE**: A5 new hat bbox x=.043-.968,y=.49-.792; actual hat BVH stable intentional contact across 13 key poses. Trạng thái: NUMERIC_CLOSED.
- **JAX-CAST-SCOPE-001 FIX**: Scoped guard keeps complete episode registry/map/story digest, validates per-scene exact active cast and repeated identities on compose; related new guard bug: source odd-cut unsampled ordinal triggered wrong role union, repaired using only displayed source samples. Trạng thái: PATCHED commits 273698e4/db8bd5f4.
- **JAX-PACK-002 FAIL**: Appended Blender ID weak external paths and packed legacy paths trigger strict collector locked-dependency rejection, despite maps embedded. Preserve exact bytes/mesh/UV/rest; copy/remap embedded IDs or stage exact donor and relative packed files. No validator bypass. Trạng thái: REPAIR_IN_PROGRESS.
- **JAX-WITNESS-001 OBSERVATION**: Actual scene witness render started on verified GitHub standard workers, not a synthetic test. Formal native lock/independent visual review still pending. PARKING run 53074036276; TALL run 53074131380. Trạng thái: RENDERING.

## Cập nhật 01/01 09:20 ICT
- **JAX-RUNNER-403-01 FAIL**: GitHub run 53074131380 hydrated Blender and all donors, but licensed public Poly camera static host returned HTTP 403, no frames produced. Trạng thái: FIXED: exact 1,588,164 byte CC-BY asset stored as 25 ordered parts, sha eee68c9...; actual retry run 53074849895 rendering.
- **JAX-RUNNER-403-02 FAIL**: GitHub run 53074174169 Blender official download HTTP 403, no frames. Trạng thái: FIXED: fallback official mirror + exact Blender 4.3.2 SHA; retry run 53074622898 rendering.
- **JAX-PERF-001 FIX**: Pinned collector repeated Python geometry hash each frame; exact raw evaluated mesh/loops/material/UV fingerprint cache reuses canonical hash only when actual bytes equal. Full WIFE actual 191-frame 7.7MB JSON byte-for-byte identical stock vs cache, cache wall 33.439 s vs producer prior ~3 min. Trạng thái: PATCHED 7bdac7f4; historic pin untouched; no Blender production render involved.
- **PARKING-S01-CAR-CONTACT-01 FAIL**: Actual BVH found baby leg through car floor ~.22 depth and hood .066. Art-only lower interior floor and shorten hood/cushion without moving actor/camera/anchor. Trạng thái: FIXED native 9e7aaea…; A4 all147f zero floor/hood intersections, A5 seven cut-boundary actual zero; old visual witness run still pre-fix.
- **TALL-S01-CAMERA-GRIP-01 FAIL**: Actual held camera embedded in Mom right arm 465/1595 vertices depth .233, also intersects leg during lowered arm. Correct anchor offset and original shoulder arc, keep hand grip. Trạng thái: FIXED R3 actual 192/192 zero camera vs legs/torso/head; A5 grip 36/1595 depth .0798 intentional; actual visual pending.
- **TALL-S01-ARM-01 FAIL**: Giant arms crossing head/hair in opening/hat gestures. Correct original R6 natural forward-up shoulder arc, no rig stretch. Trạng thái: FIXED R3 actual 192/192 zero arm-vs-head/hair intersections, actual visual pending.
- **WIFE-S01-PHYSICAL-01 RETEST_NATIVE**: Full pinned collector actual 191/191 exact, no camera solid/near clip, all 12 collision candidate pairs disposition. A5 physical sub-review and Root independent exact SHA, range, pair count, active heads/source segment check complete. Trạng thái: PHYSICAL_SUBPASS only; rendered artistic stage still pending.
- **JAX-WITNESS-001 OBSERVATION**: Actual native image acquisition in progress PARKING 53074036276, WIFE 53074304393, DAD retry 53074622898, TALL retry 53074849895; all four provider jobs reached actual Blender render step as of 09:19 ICT. Trạng thái: RENDERING / 0 images delivered at this moment.

## Cập nhật 01/01 14:06 ICT
- **JAX-DELIVERY-KEY-01 FAIL:** Cả bốn run hoàn thành, artifact vẫn tồn tại; cloud reset làm mất khóa CMS lưu riêng tại máy, ảnh không thể giải mã lại. Native checkpoint 81.6MB, 213 file đã lưu Library và khôi phục đúng SHA. Nguyên nhân: khóa không có backup độc lập và không lưu ngay ảnh đã giải mã. Phòng lặp: lưu vật chứng ảnh đã kiểm vào Library ngay; dùng bản review JPG nén từ cảnh dựng, không public native/rig/source/audio/frame PNG gốc; checkpoint riêng ngoài scratch. Chỉ phục hồi ảnh đại diện, không làm lại toàn bộ cảnh. Không công nhận artistic stage PASS.

## Cập nhật 01/01 14:13 ICT — 4 ảnh thực đã giao
- **JAX-DELIVERY-KEY-01 FIX**: Direct unencrypted GitHub run 53104964011 successfully generated and delivered one verified 1080x1920 JPG per S01, no native/rig/audio/source in artifact; all 4 reviewed and saved to private Library. Trạng thái: DELIVERY CLOSED; artistic gates still open.
- **WIFE-S01-LIGHT-01 FAIL_VISUAL**: Actual V1.1 frame at ordinal60: male head and female white striped shirt have blown highlight, overexposed wall; detail lost. Adjust light intensity/exposure/material and inspect actual render, not merely numeric geometry. Trạng thái: OPEN.
- **PARKING-S01-GAIT-01 VISUAL_REVIEW_PENDING**: Actual corrected art still shows family/ride-on composition; the single image cannot establish natural stance/swing or absence of apparent foot floating. Need continuous motion review before artistic approval. Trạng thái: OPEN perceptual motion; no PASS.
- **DAD-S01-SUPPORT-01 FAIL**: Actual source-specific job5 native earlier evaluated floor/support failure at seated/fall frames; current brush still is not evidence of repaired fall. Preserve targeted correction only, do not reuse unrelated bad frames. Trạng thái: OPEN.
- **JAX-OUTPUT-POLICY-01 FIX**: Owner 14:08 explicit correction: no encryption in generated image/video delivery; only GitHub render. Formal future output workflow switched to unencrypted generated JPEG review and safe receipts (no source/rig/native/audio). Old CMS workflows historical do not rerun. Trạng thái: DOCUMENTED commits 2b32fe6f/b0947f6f; no new video dispatched.
