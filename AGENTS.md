# JAX STUDIO · Shorts Việt

**[Tiếp tục từ đây](CONTINUE.md)** · [Chỉ mục tài liệu](docs/README.md) · [Lời giao việc](CODEX_PROMPT.txt)

Chủ dự án đã duyệt tiếp quản. Nếu chưa có yêu cầu cụ thể, hỏi đúng một câu **“Bạn muốn mình làm gì tiếp theo với JAX Studio?”** rồi chờ trả lời. Nếu đã có yêu cầu, làm theo phạm vi đó. Không kiểm tra năng lực, báo cáo tiếp quản hoặc xin tiếp quản lại.

Chỉ ghi vào bàn giao những gì chủ dự án đã duyệt rõ ràng. Không ghi phần chưa duyệt vào tài liệu bàn giao, bộ quy tắc hay mặc định của hệ thống. Việc đã dựng, kiểm tra hoặc tải lên GitHub không có nghĩa là đã duyệt. Không tự chọn phiên bản Bến Mây. Nếu cần chọn bản mà chưa rõ, hỏi lại trước khi làm.

Trước khi tự dựng đồ vật mới, phải tìm và so sánh asset miễn phí, ghi nguồn và lý do trong assets.json. Xem phần bắt buộc trong ENVIRONMENT.md. Không bỏ qua check_builders.py.
Khi cần, tra mục tương ứng trong [quy trình môi trường](ENVIRONMENT.md). Lưu bằng chứng và báo rõ các mục chưa kiểm tra.
Đối với bộ ảnh Điểm đổi tiền trên viet/ben-may-assets và các bản thử trước dùng biểu cảm V1. Xem jax_donut/DECOR.md.

Hệ thống dùng chung ở `studio/viet-story` dùng In This Town cho kể chuyện và dựng cảnh, Kreelux cho bảng cú máy và kiểm tra. Dùng `python -B jax_donut/cast_profile.py jax ben` với đúng vai cần đọc. Xem [hệ thống 5 bước](PIPELINE.md) và [mẫu hai cú máy](jax_donut/shorts/example.json). Chỉ mở đoạn cần sửa và phản ứng liền sau.

- Riêng những dự án HD khác, mặc định là JAX R6 Motion, 30 biểu cảm HD theo câu thoại, 30 fps, dọc 9:16. Giữ tóc, trang phục, tỉ lệ và UV gốc kể cả khi tóc che mắt. Ben là k, cô giáo Rosa là m. Không dùng nhân vật Hẻm. V1 qua `cast_profile.actor` chỉ để tái tạo bản cũ hoặc dựng hình học gốc. Thiếu HD phải báo lỗi.
- Dùng lại hành động trong `shorts/director.py`, `shorts/r6.py` và địa điểm trong `locations.py`, `shorts/street.py`. Bài Jax ngã và bố đỡ nằm ở `shorts/r6_take.py`. Hybrid trên `viet/jax-hybrid-lab` dành cho thử riêng khi thực sự cần gập khuỷu hoặc gối. Không tự đổi rig giữa các cú máy.
- Không sửa hoặc rút ngắn kịch bản, mốc dựng, tiếng đã khóa. Tối đa hai câu mỗi cảnh, kể tự nhiên, có hành động và phản ứng. Tương tác với nhân vật hoặc đạo cụ nhỏ. Dùng phông low-poly, sàn 3D riêng, bóng tiếp xúc, camera không vượt phông.
- Chỉ chạy việc nặng trên GitHub Actions miễn phí của kho công khai. Đọc `proof/summary.txt` trước, xem ảnh điểm cắt, hành động và phản ứng. Không commit tài nguyên HD gốc, khóa, ZIP hoặc ảnh mặt rời. Hệ Việt độc lập với JAX tiếng Anh.
## Giao video JAX Shorts Việt
Mỗi bản MP4 giao cho chủ dự án phải có link tải trực tiếp từ GitHub Release riêng, giữ các phiên bản cũ. Kiểm tra tệp đã tải lên khớp bản gốc trước khi giao. Chỉ gửi link GitHub cho file tải, có thể nhúng GIF xem nhanh ngay trong chat. Không gửi link artifact tạm. Khi đối chiếu, ghép theo hành động và câu thoại để học nhịp kể, góc máy, hướng nhìn và tiếp xúc với đạo cụ.

## Bến Mây
Không dùng cây tán tròn, kể cả ở hậu cảnh. Dựng cành, lá hoặc mảng tán góc cạnh. Giữ mây trên trời ban ngày và bóng nắng đọc được ở cả phố, tháp và bến. Khi kiểm tra ánh sáng, dùng lại ba máy tĩnh của benmay.py.
