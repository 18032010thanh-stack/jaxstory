# JAX Family — Nhật ký lỗi QA

Phạm vi: các lỗi và điểm chặn đã có bằng chứng QA tới 01/01/2027, bốn tập. Các PASS lịch sử chỉ áp dụng ảnh/native đã kiểm, **không** phải scene hoặc FINAL 720p. Không chứa ảnh/video nguồn hay dữ liệu riêng. [Nhật ký lỗi quy trình](PROCESS_FAILURE_LOG.md).

| Mã | Tập | Phạm vi | Lỗi/điểm chặn | Sửa và phòng tái phát | Trạng thái |
|---|---|---|---|---|---|
| SICK-WITNESS-ORD | SICK | source clock | Mốc ảnh tham chiếu lẻ không ánh xạ đúng CFR30. | Chọn ordinal đích nguyên, ánh xạ source clock thật. | Đã sửa kế hoạch |
| A2-DONOR-VIS-01 | HATE | donor visibility | Các object Dad/Mom bị ẩn render trong donor ngữ cảnh cũ. | Khôi phục visibility đúng vai cho cảnh mới, kiểm từng object theo donor. | Đạt cấu trúc native cũ |
| A2-S01-GLYPH-01 | HATE | text | 8 chuỗi chữ thiếu glyph thật trong native. | Tạo glyph có hình học và kiểm camera/ray. | Đã sửa native cũ |
| A2-S01-INK-OCC-01 | HATE | text | Chữ bị che bởi thành phần khác, gồm header tài khoản. | Kiểm toàn bộ ink bằng surface ray, giữ mặt/động tác đọc được. | Đã sửa native cũ |
| HATE-REGION-REGISTRY | HATE | registry | Phân loại phần thân/tay/chân như mặt do quy tắc substring. | Phân vùng wardrobe/face theo slot và registry thật. | Cần khóa lại roster toàn tập |
| HATE-S01-SEAT | HATE | physical | Đùi xuyên ghế hoặc lưng ghế, tiếp xúc ngồi chưa đúng. | Đặt pelvis có support, kiểm giao mặt đùi/ghế. | Đã sửa native cũ |
| HATE-S01-FACE | HATE | occlusion | Bảng cáo buộc che mặt Dad; Jax bị che/cắt. | Kiểm face ray và cử chỉ theo toàn cảnh. | Đã sửa native cũ; hình thực vẫn cần QA |
| HATE-S01-VIS-OPENING | HATE | visual S01 k27 | Bảng bình luận tối/chồng chữ, bàn che cánh tay. | Màu chữ đồ họa tương phản, bố cục bàn/tay đúng nguồn. | Chưa duyệt cảnh |
| HATE-S01-VIS-ACCOUNT | HATE | visual S01 k70 | Góc tài khoản yếu: Dad bị cắt, bàn phím thiếu chi tiết. | Góc nhìn có vai Dad, monitor và bàn phím thật. | Chưa duyệt cảnh |
| HATE-S01-VIS-REACTION | HATE | visual S01 k100 | Dad nhìn nghiêng, tay gập xuống; bàn phím tấm phẳng. | Góc ba phần tư và hai tay tách, phím thật. | Chưa duyệt cảnh |
| HATE-S01-VIS-PILLOWS | HATE | visual S01 k136 | Tay phản ứng không giơ lên trên bảng cáo buộc. | Giơ tay đúng cử chỉ, giữ mặt và chữ đọc được. | Chưa duyệt cảnh |
| HATE-S01-VIS-BICEP | HATE | visual S01 k190 | Tay che mặt thay vì kiểm tra bắp tay. | Đặt bàn tay quanh bắp tay, không che mặt. | Chưa duyệt cảnh |
| HATE-VI-RATE | HATE | subtitle | 61 cue ban đầu, 39 vượt 20 ký tự/giây. | Rút còn 31 cue đúng source clock; max 18.125 ký tự/giây; nghe voice. | Đạt text clock cũ |
| HATE-MOTION-GAIT | HATE | S04/S05 motion | Chân Dad/Jax trượt khi được xem là chân trụ. | Giữ sole đứng, swing xen kẽ, kiểm toàn chu kỳ. | Đang sửa |
| DIBS-S01-MOM | DIBS | native visibility | Điều khiển che mặt mẹ ở đoạn reveal. | Đổi góc/tư thế và kiểm face-ray thật. | Đã sửa native cũ |
| DIBS-V11-FRAME-DIRECTION | DIBS | S01 k45 prop | Điều khiển nghiêng đứng thay vì ngang. | Đặt remote ngang, hướng kéo hai tay đúng nguồn. | Đạt ảnh lịch sử |
| DIBS-S01-VIS-C3 | DIBS | visual S01 k45 | Remote dày, xuyên tay hoặc tách mảnh; nhân vật quá nhỏ so nguồn. | Giữ hình remote mảnh liên tục, chân/động tác kéo và khuôn hình đúng. | Đạt ảnh lịch sử, chưa duyệt 720p |
| DIBS-S01-VIS-C4 | DIBS | visual S01 k95 | Mẹ bị cắt tay/chân và vật xám che foreground, biểu cảm sai. | Bố cục toàn thân, hai tay và biểu cảm quát. | Đạt ảnh lịch sử, chưa duyệt 720p |
| DIBS-S02-GLYPH | DIBS | native text | Chữ DIBS cần đúng glyph sống và không chìm phía tường. | Kiểm surface ray từng chữ. | Đạt kiểm geometry cũ |
| DIBS-S02-VISIBLE | DIBS | native prop | Board/trophy/cookie cần thấy đúng shot và cầm đúng. | Kiểm giá trị visibility, tiếp xúc và continuity. | Đạt kiểm geometry cũ |
| DIBS-S02-COUNTER | DIBS | native physical | Giao va chạm mặt bàn khi đưa đạo cụ. | Sửa geometry, kiểm cạnh/mặt bàn theo đường đi. | Đã sửa kiểm native cũ |
| DIBS-GAIT | DIBS | S03/S04/S05b/S06 | Chân trụ trượt khi bước vào ghế, lẻn vào, mang bé, mẹ bước vào. | Giữ chân trụ + swing, thân cân bằng; kiểm tất cả đoạn đi. | Đang sửa |
| DIBS-RELEASE | DIBS | asset provenance | Native đóng gói có asset donor chưa xác minh quyền tái phân phối. | Không public raw; chỉ source code/asset cho phép, runner transient. | Chặn công khai raw |
| SICK-S05-STAIR | SICK | native support | Đế chân và hỗ trợ bậc thang chưa đúng. | Kiểm từng đế với hình học bậc thực. | Đã sửa support native cũ |
| SICK-S05-KNEE | SICK | native physical | Đầu gối ngồi giao với bàn/bát. | Sửa tư thế và giao mặt trong đủ đoạn ngồi. | Đã sửa native cũ ở đợt enclosure |
| SICK-S05-GERM | SICK | native action | Mẹ và germ thiếu tiếp xúc đúng hành động, lệch hơn 2.7 đơn vị. | Sửa quỹ đạo và đặt đạo cụ đúng thời điểm, giữ mặt không che. | Đã sửa native cũ |
| SICK-S05-ENCLOSURE | SICK | native room | Ranh sàn/tường và vùng đi chưa khép kín. | Kiểm ray hình học thật và toàn đoạn chân/bàn. | Đạt precheck cũ |
| SICK-S05-VIS-STAIR | SICK | visual k930 | Tay che torso; bậc như khối podium, thiếu đọc được cầu thang. | Cầu thang lan can rõ, tư thế đi đọc được. | Đạt ảnh bố cục lịch sử; gait chưa đạt |
| SICK-S05-VIS-SWAT | SICK | visual k960 | Germ nhỏ và hiền, dép hạ thấp; hành động khó hiểu. | Germ lớn rõ giận, dép hồng cạnh mặt, grip và quỹ đạo. | Đạt ảnh lịch sử; chưa duyệt 720p |
| SICK-S05-VIS-BREAKFAST | SICK | visual k984 | Phản ứng hoảng quá sớm, mặt bàn che chân và bát. | Giữ nét cười đúng clock, bàn có chân/sàn, bát nhìn rõ. | Đạt bố cục ảnh cũ; đèn chưa đạt |
| SICK-S05-VIS-RUSH | SICK | visual k1026 | Nhân vật nhỏ như đứng yên, thảm hành lang thiếu. | Góc tiến gần camera, tương quan kích cỡ/mặt sàn. | Đạt ảnh lịch sử |
| SICK-S05-VIS-STAIR-LIGHT | SICK | visual k930 | Tay áo 100% clipping ở ROI, tóc 78.96%, giày 64.79%. | Điều chỉnh ánh sáng thực để còn màu/chất liệu, kiểm vùng clip. | Đạt ánh sáng ảnh cũ |
| SICK-S05-VIS-BREAKFAST-LIGHT | SICK | visual k984 | Áo mẹ mất màu, gần như trắng hoàn toàn, tóc bị cháy. | Hạ đúng lamp exposure, tránh clip và giữ màu gốc. | Đang sửa; chưa render cảnh 720p |
| SICK-S05-MOTION-STAIR-GAIT | SICK | motion k930 | Chân chéo/xòe bất thường, xoắn và gượng. | Giảm xòe, giữ chiều dài rigid, stance/swing tự nhiên từng bậc. | Chủ dự án từ chối, đang sửa |
| SPELLING-SEMANTICS | SPELL | story intent | Phải phân biệt chữ trong gag với thoại hoặc vai nhân vật. | Giữ chữ đúng ý đồ nguồn và thứ tự xuất hiện. | Đã xác nhận ý đồ, chưa duyệt cảnh |
| A3-H3-GLYPHS | SPELL | native glyph | Chữ trên đạo cụ phải có hình học/visibility thật. | Kiểm chữ R/A/K/E ở đúng frame. | Đạt kiểm native cũ |
| A3-H3-RAKE-JOIN-01 | SPELL | native prop | Khe hở cán và đầu cào, card chạm tay. | Nối đúng hình học cào, giữ tiếp xúc có chủ đích. | Đã sửa native cũ |
| SPELL-H3-R05-FOOT | SPELL | native support | Cần hỗ trợ chân thật trên sàn khi Dad đi. | Kiểm footprint/sole vs floor, không chỉ center. | Đạt support cũ; gait vẫn cần sửa |
| SPELL-H3-RAKE-FOREARM | SPELL | native physical | Cán cào xuyên sâu cẳng tay. | Sửa grip để không xuyên cẳng tay và giữ tiếp xúc bàn tay. | Đã sửa native cũ |
| SPELL-H3-R-BLOCK | SPELL | native physical | Khối R xuyên mép/cánh tay em bé tới .176 đơn vị. | Giảm xuyên và tách khối khi release, không làm vật trôi. | Đã sửa từng phần; kiểm cảnh mới |
| SPELL-H3-OBSERVER | SPELL | native camera | Người quan sát trái bị cắt hoàn toàn khỏi khung. | Đặt tóc/thân/tay đúng phần frame tương ứng nguồn. | Đã sửa native cũ |
| SPELL-H3-FLOOR | SPELL | native support | Hai mặt sàn chưa liền, chân có thể lọt khe. | Khớp tọa độ sàn/hiên và kiểm support toàn đoạn. | Đã sửa native cũ |
| SPELL-H3-VIS-DOORWAY-EXTERIOR | SPELL | visual k451/460 | Ngoài cửa chỉ có dải màu phẳng, thiếu sân/nhà/hàng rào/cây. | Mô hình exterior có chiều sâu thật, giữ hành động. | Đang sửa art V1.2; không lỗi quy mô Dad |
| SPELL-H3-GAIT | SPELL | motion H3/S16/S35 | Chân trụ trượt ngang trong đoạn đi. | Kiểm và khóa stance/swing theo nguồn. | Đang sửa |
| SPELL-H3-AUDIO-A/B | SPELL | audio | Tách thoại A làm mất transient hiệu ứng hơn 10dB; B giữ side nhưng center chưa rõ. | Dùng bed nguồn có mask, đo leakage và nghe thực, không khẳng định stem sạch. | Chưa duyệt âm thanh |
| AUDIO-ALL | ALL | audio provenance | Nguồn AAC trộn BGM/SFX/thoại; không có stem riêng. | Giữ ngoài thoại, kiểm residual và nghe tiếng Việt; không sinh nhạc thay thế. | Chưa duyệt âm thanh |
| STYLE-OWNER-CARTOON | ALL | visual art | Ảnh tối hơn nguồn, màu kém bão hòa, ánh sáng quá realistic; vài vùng clipping. | Màu sáng rõ cartoon 3D, soft stylized lighting; đo source-relative và QA nguyên cảnh. | Đang sửa theo chủ dự án |
| GLOBAL-CONTRACT | ALL | assembly | Contract/cast từng cảnh không tương thích stock compose. | Canonical roster/contract chung toàn tập, vai vắng ẩn đúng, cùng clock/voice. | Đang sửa trước render |
| PIPE-720 | ALL | render profile | 1080p tốn CPU; chủ dự án yêu cầu giảm. | 720×1280 30fps, profile owner scoped, không đổi source clock. | Đã commit guard; chưa có video cảnh |

## Run GitHub đối chiếu ảnh thực
- DIBS: [53068654364](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53068654364), [53072049107](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53072049107).
- SICK: [53069210963](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53069210963).
- HATE: [53067791029](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53067791029).
- SPELL: [53068429169](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53068429169).

Mọi lần sửa tiếp theo bổ sung lịch sử nguyên nhân, fix, bằng chứng và trạng thái, không xóa lỗi cũ. Phải QA cảnh thực sau khi render đủ cả cảnh.

## Bổ sung QA
[46 lỗi và chi tiết bổ sung từ nhật ký độc lập](QA_ERROR_LOG_ADDITIONS.md) · [Dữ liệu JSON](QA_ERROR_LOG_ADDITIONS.json). Đây là các mục bổ sung, tổng cộng 95 mã QA/điểm chặn, không đồng nghĩa 95 lỗi chưa sửa.

[Hai lỗi mới phát hiện khi chuyển sang 720p](POST_RECOVERY_QA.md).

[QA cảnh 720p, lỗi và tiến độ sửa ngày 02/01](QA_ERROR_LOG_POST_SCENE_GATE_ADDITIONS.md).

[Hai lỗi ảnh SICK S06 thực tế, cần sửa toàn cảnh](QA_ERROR_LOG_SICK_S06_ACTUAL_VISUAL_ADDITIONS.json).

[Cảnh 1 DIBS: lỗi nhịp chuyển động sau khi xem đủ 114 frame](DIBS-S01-MOTION-ISSUES.md).

[Hai lỗi native SICK S01 phát hiện trước render](SICK-S01-NATIVE-SOURCE-ISSUES.md).

[H4b Spelling: hai lỗi source motion sau khi xem đủ 37 frame](QA_ERROR_LOG_SPELL_H4B_ACTUAL_FULL_MOTION_ADDITIONS.json).

[SICK S01 whole02: ba lỗi native mới, bản chăn/tay-cằm đã sửa riêng](QA_ERROR_LOG_SICK_S01_WHOLE02_ACTUAL_NATIVE_ADDITIONS.json).

[Sáu vấn đề native phát hiện khi dựng các cảnh kế tiếp, chưa phải lỗi video đã render](QA_ERROR_LOG_LOCAL_SCENE_FIXES_ADDITIONS.json).

[DIBS cảnh 2: ba lỗi nguồn chuyển động sau khi xem đủ 126 frame](QA_ERROR_LOG_DIBS_S02_ACTUAL_MOTION_ADDITIONS.json).
