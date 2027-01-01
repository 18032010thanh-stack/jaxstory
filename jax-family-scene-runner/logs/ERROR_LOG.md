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
