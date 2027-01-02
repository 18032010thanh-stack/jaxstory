# JAX Family — Nhật ký lỗi quy trình và cách phòng tránh

Ngày lập: 01/01/2027. Phạm vi: bốn tập DIBS, Mom Got Sick, Dad Hate Comments, Spelling. Đây là log cải tiến quy trình, không phải xác nhận video FINAL. Bản ghi hình ảnh QA xem bên cạnh; không chứa tệp nguồn, rig, credential, dữ liệu riêng hay video chưa được phép công khai.

| Mã lỗi | Bằng chứng thực tế / nguyên nhân | Cách khắc phục và phòng lặp lại | Trạng thái |
|---|---|---|---|
| PIPE-001 | [Run DIBS 53002857958](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53002857958): dựng donor bị lỗi trong checkout sparse; 0 frame. | Khóa tối thiểu đầy đủ file phụ thuộc donor; kiểm tra tồn tại và SHA trước Blender. | Đã khắc phục trên các run sau |
| PIPE-002 | [Run 53003218192](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53003218192): Blender CDN HTTP 403 trước bước dựng cảnh. | Dùng danh sách mirror giới hạn, retry có thời hạn, kiểm SHA binary chính xác rồi mới giải nén. | Khắc phục |
| PIPE-003 | [Run 53003395350](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53003395350): trường donor snapshot chỉ sai file; guard từ chối. | Đối chiếu đường dẫn với immutable dependencies và chạy validator trước cấp phép. | Khắc phục |
| PIPE-004 | [Run 53004570681](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53004570681): đường dẫn immutable input bị trùng. | Không liệt kê lặp source-clock/native/spec đã được thêm tự động; kiểm unique closure. | Khắc phục |
| PIPE-005 | [Run SICK 53006221950](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53006221950): checkout sparse thiếu file avatar/donor. | Danh sách phụ thuộc bộ cast được kiểm trước khi chạy. | Khắc phục |
| PIPE-006 | [Run 53065256973](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53065256973): workflow invalid, tên bước trùng; 0 job. | Đọc và kiểm YAML, tên step độc nhất, chỉ commit workflow khi code đã sẵn. | Khắc phục |
| PIPE-007 | HATE font không đúng byte/SHA ở lượt chuẩn bị trước run [53067791029](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53067791029). | Dùng đúng font đã khóa và được cấp phép, verify exact SHA trước collector. | Khắc phục kỹ thuật; không đồng nghĩa cảnh đạt hình |
| PIPE-008 | [SICK run 53068572072](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53068572072): nhãn attempt cũ try-14 thay cho try-15; từ chối trước init. | Spec/manifest/actual provider đồng thời khóa đúng attempt, SHA và phạm vi. | Khắc phục |
| PIPE-009 | Dùng nhiều lượt render ảnh đơn lẻ, mất thời gian và chưa tạo cảnh hoàn chỉnh. | Theo đúng OPERATIONS.md: đơn vị sản xuất là **cảnh**. Chỉ giữ QA ảnh bắt buộc tích hợp trong cùng quy trình khóa V1.1 rồi render nguyên cảnh V1.2. Không bản thử riêng, không vòng chỉnh sửa thẩm mỹ vô hạn. | Đã điều chỉnh quy trình; chưa hoàn thành cảnh |
| PIPE-010 | Hợp đồng nhân vật scene-subset khác nhau; stock compose yêu cầu cùng contract SHA, cùng story/clock/audio policy. | Khóa một hợp đồng toàn tập và donor registry thật; vai vắng trong cảnh phải tồn tại đúng nhận diện nhưng ẩn theo nguồn; các scene compile cùng bytes, kiểm trước khi render toàn cảnh. | Đang sửa bốn tập |
| PIPE-011 | Ảnh cũ không thể carry sang attempt mới chỉ bằng cách so pose; stock carry thiếu evaluated_states/hash anchor. | Giữ ảnh cũ như chứng cứ lịch sử, không tái sử dụng như render hiện tại nếu thiếu exact current job/anchor/provenance. | Quy định phòng lỗi |
| PIPE-012 | Chọn 1080×1920 lúc đầu khiến render CPU nặng; DIBS một ảnh thực khoảng 39s. | Theo cập nhật chủ dự án 01/01: 720×1280 @30 fps, giảm 55.56% số pixel. Khóa profile theo bốn tập hiện tại, không đổi thời lượng/nhịp. Tiến độ thực đo trong cảnh sản xuất, không chạy benchmark thử riêng. | Đã cập nhật guard hẹp; chưa có cảnh 720p FINAL |
| PIPE-013 | Kiểm tiếp xúc toán học/ảnh đẹp không chứng minh đi bộ tự nhiên. | Kiểm chu kỳ stance/swing, chân trụ không trượt, dáng chân rigid không xoắn/bẻ, nhấc và đặt chân đúng bậc, chuyển động nguyên cảnh. | Đang sửa theo phản hồi chủ dự án |
| PIPE-014 | Tông màu các ảnh thực tế quá tối/ít bão hòa so nguồn, chất liệu ánh sáng ngả realistic hoặc cháy sáng. | Đồ họa hoạt hình 3D Roblox: sáng, rõ, bão hòa đúng bối cảnh nguồn; ánh sáng mềm, không photoreal, không clipping; đánh giá màu và độ đọc nguyên cảnh. | Đang sửa V1.2 art |
| PIPE-015 | Một track AAC nguồn trộn thoại, nhạc và hiệu ứng, không có stem độc lập sạch. | Chỉnh riêng âm thoại nguồn đã cấp, giữ nguyên ngoài cửa sổ thoại; thêm voice Việt và phụ đề đúng clock, đo residual speech/clip/peak, nghe lại trước FINAL; không tuyên bố giữ stem sạch khi chưa chứng minh. | Đang xử lý âm thanh, chưa duyệt FINAL |

## Checklist bắt buộc trước khi sản xuất cảnh tiếp theo
- Chung contract/cast thật và source clock trên toàn tập; không đổi vai, không dựng cast giả.
- Dựng đủ chuyển động tự nhiên nguyên cảnh, kiểm va chạm/đạo cụ/camera; không chỉ kiểm một vài khung tĩnh.
- Tạo đúng native 720×1280 30fps, khóa chứng cứ V1.1 và thực hiện sản xuất V1.2 nguyên cảnh GitHub.
- Cảnh hoàn chỉnh: verify thực tế số frame, nguồn GitHub/receipt, màu sáng cartoon, diễn xuất, continuity, đồng bộ âm thanh; chỉ sau đó ghi PASS.
- Lỗi phát sinh ghi mã, nguyên nhân, cách sửa, cách ngăn lặp lại, trạng thái và run/commit xác thực. Không xóa lỗi cũ hoặc đổi nhãn PASS chỉ vì render chạy thành công.

## Bổ sung 02/01
- PIPE-016: [SICK run 53225462769](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53225462769) thiếu module orchestration `public_v11_runner` nên không đi tới source scene/không có ảnh; cả fallback cũ cũng không chạy. Đã thêm đúng helper hiện có và kiểm import trước dựng, fallback metadata không phụ thuộc helper. Run sau thực sự qua prep nhưng bị từ chối ở QA nội dung khác; không gộp hai lỗi.

- PIPE-017: [DIBS packaging run 53232076805](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53232076805) stock input store có `.run.lock` rỗng hợp lệ bị allowlist từ chối. Sửa xác nhận ZIP entry đúng size=0/CRC=0 rồi bỏ marker, không nới kiểm file khác; raw 114 frame không render lại. Bản kế thực sự restore và aggregate 114 RGB.
- PIPE-018: [DIBS packaging run 53232596375](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53232596375) host thiếu FFmpeg/ffprobe; check chuỗi shell không fail-fast. Sửa cài gói Ubuntu chính thức và check thật ffmpeg, ffprobe, libx264 trước khi nhận dữ liệu; log lỗi mã hóa có giới hạn. Chờ run mới, raw 114 frame đã verify.
