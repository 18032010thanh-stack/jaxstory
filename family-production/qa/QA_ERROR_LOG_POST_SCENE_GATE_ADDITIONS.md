# Bổ sung QA: cảnh 720p ngày 02/01/2027

| Mã | Lỗi thực tế | Sửa và kiểm chứng | Trạng thái |
|---|---|---|---|
| SICK-S06-CINEMATIC-SOURCE-IDENTITY | Thiếu source_sha256 trong cinematic.json làm stock guard từ chối | Khôi phục 173 file, 172 byte-identical; chỉ thêm hash nguồn chính xác; guard và 166 pose đạt trên run 53230149356 | Kỹ thuật PASS; chờ hình/cảnh |
| DIBS-S02-TROPHY-LIFT | Forearm xuyên cúp khi nâng k171–195 | T4: 25/25 lòng bàn tay nắm thật, forearm 0; 97/97 nắm bảng thật, forearm 0 | Kỹ thuật PASS run 53229604260; chưa duyệt cảnh |
| DIBS-S02-TROPHY-FRAMING | Cắt thân cúp, x tới 1.1547 | T4 camera corrected max x=.985196, toàn 25 pose | Kỹ thuật PASS; chờ hình/cảnh |
| SICK-S03-DOOR-REVEAL-CAMERA | Khung cửa sai k542–547, người nhà hiện ra sớm | Khôi phục closeup cửa k542–547, reveal k548–563 và kiểm đúng camera/source | Producer native đã sửa; chưa có hình provider |
| SICK-S03-HALL-SIDE-CAMERA-JUMP | Nhảy camera khoảng 5 đơn vị trong shot liên tục | Khắc phục motion, giữ cut gốc; 255 pose/1.275 ray native, không cắt mới | Producer native đã sửa; QA provider còn chờ |
| SPELL-H4B-VIS-FRAMING-MARKER | Bảng/marker bị tay che trên ảnh R02 | R03 hai PNG actual k570/597 rõ cả ba dòng và bút; 3-party stock V1.1 lock 8d316713… | V1.1 PASS run 53228897847; kiểm chênh lệch onset stroke khoảng 2 frame và màu ở toàn V1.2 |

Không thay thế log cũ; không coi kỹ thuật PASS là ảnh, hoạt ảnh hoặc FINAL. Toàn bộ render hình thực hiện trên GitHub Actions 720×1280.
