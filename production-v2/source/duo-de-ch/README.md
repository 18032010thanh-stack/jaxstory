# SLIPPER và PICK DAD · bản thử de-CH

Nhánh studio/slipper-pick-dad-de-ch. Nguồn hình, kịch bản và bản phối V1 ở 528cd2d. Dữ liệu nhận dạng gốc ở 80a4d15. Hai thư mục công cụ V2 chỉ cung cấp hàm phục hồi tài nguyên và bảng đối chiếu tên, mã kiểm tra của các tệp Blender. Mốc hình lấy từ V1. Không dùng phần kéo dài.

| Tập | Cảnh | Khung 30 fps | Thời lượng | Chi tiết chọn nâng cấp |
|---|---:|---:|---:|---|
| SLIPPER | 8 | 1.380 | 46 giây | Quai và đế dép, xà phòng, giày bố và giỏ đồ |
| PICK DAD | 7 | 1.134 | 37,8 giây | Gấu bông, mắt khâu, viền điện thoại, màn hình và phím |

## Các lỗi đã gặp và cách chặn

- Giữ các khớp, tiếp xúc và biểu cảm V1. Gắn tóc Redhead và trang phục đã duyệt từ TEACHER lên vai chính. Phải đổi tóc khi cầm dép ở khung nguồn 221 và về lại ở khung 2661. Không thay vai mẹ thật.
- Không làm cảnh tả thực. Dùng hình khối Workbench và góc máy dịch nhẹ, giữ riêng ảnh gấu trong truyện và ba lớp nước của spa. Ba đạo cụ cảnh 7 SLIPPER vẫn là hình học tạm V1 đã chỉnh chất liệu.
- Đặt hình màn điện thoại và tờ bài vào thư mục vật liệu. Cảnh 6 và 7 vẫn tham chiếu màn hình của cảnh 5. Kiểm tra cả bảng chữ đã biến thành lưới như biển spa và nhãn bàn chải.
- Ghép đủ khung gốc trước khi lật một lần. Chữ trong cảnh chuẩn bị ngược trước và phụ đề vẽ sau khi lật. Dùng tiếng Đức chuẩn Thụy Sĩ, thử giọng Đức phổ thông Piper Thorsten trên CPU. Lấy nền từ hai tệp trước V1 người dùng cung cấp, trừ thoại Anh bằng TIGER và cộng giọng Đức đã lưu từ lượt 53085681874. Giữ tỉ lệ nhạc và hiệu ứng. Không thay bằng tiếng V1 khi thiếu tệp. Không chạy mã tạo nhạc hay hiệu ứng.
- Khi sửa hình PICK DAD, bắt buộc kiểm tra 7 cảnh và cả hai bản âm thanh trước khi render. SLIPPER chỉ đổi tiếng và phải trùng mã băm luồng hình đã duyệt. So lại mốc nguồn, vai, biểu cảm và camera giữa hai lượt. Dùng lại kết quả theo mã đầu vào nếu bộ nhớ đệm còn. Khi lỗi hãy sửa nguồn gây lỗi và đẩy lại. Không bỏ qua điều kiện để xuất phim.
- Trước khi đồng bộ, giải mã cả hai bản để kiểm tra thời lượng, kích thước, số khung và âm thanh. QA.json đánh dấu khung ít chuyển động và lời đọc nhanh. Bảng ảnh Review.jpg phục vụ duyệt thủ công. Xem tắt tiếng để kiểm tra ý đồ, độ hài, ánh sáng, chữ và tiếp xúc tay. Nghe lại nhịp thoại trước khi đăng.


## Quy tắc vận động cho các lần dựng sau

Người đi trên đất phải bước thật bằng IK hoặc chuyển động khớp tương đương. Giữ mục đích và nhịp hài, không kéo cả nhân vật để khớp quỹ đạo video tham chiếu. Kiểm tra bàn chân trong không gian 3D ở từng lần trụ, nhấc và đổi chân. Máy quay di chuyển không được tính là nhân vật đã bước. Không ép bước cho nhân vật đứng một chỗ. Chỉ dùng ngoại lệ có tên vai, đoạn khung và lý do trong kịch bản như bay, dịch chuyển, bật nhảy, sập cửa rơi hoặc bị hất. Không miễn cho cả cảnh. Nhân vật trượt phải được sửa trước khi xuất hình.

PICK DAD chạy locomotion.py trên vị trí gốc và đỉnh đế chân của rig R6. Các kiểm thử gồm đi, đứng, trượt, đổi vị trí đột ngột và giới hạn ngoại lệ theo vai. Đây là kiểm tra kỹ thuật, vẫn cần xem dáng đi. Kiểm tra tóc cả khi đổi mẫu đầu ở khung 315 và 496. Giữ nguyên đầu hói của hiệu trưởng vì đó là điểm chốt. Bảng Review.jpg bổ sung đúng các khung từng lỗi.

Kết quả ghép âm từ GitHub Actions 53098963460 lưu tối đa 90 ngày. Khi hết hạn phải nhập lại từ file được phép hoặc dùng bản đã ghép được xác thực. Không công khai nguồn rời. Không tự động đọc lại bằng TTS.

S05 từng báo mất trụ ở khung 1218–1226. Cảnh chờ đến lượt dùng khoảng cách di chuyển để luân phiên khóa chân, xoay khớp hông và nhấc chân bước. Ở S06_FIELD_G, khung 1688 cắt sang đội hình bóng đá. Chỉ ngắt so sánh giữa hai góc tại đúng điểm cắt. Vẫn kiểm tra chuyển động ở cả hai phía và ở trường quay S06_COURT_F.
