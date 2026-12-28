# JAX Shorts Việt · Hệ thống 5 bước

[Tiếp tục Bến Mây](https://github.com/18032010thanh-stack/jaxstory/blob/viet/ben-may-assets/CONTINUE.md) · Dùng mặt V1 cho Điểm đổi tiền. Bỏ bước nạp HD và ghép video đối với ảnh tĩnh. Chỉ tra cứu bước liên quan khi cần.

## 1. Khóa câu chuyện

Theo In This Town, mở bằng một chuyện đời thường có điều bất thường, cho khán giả thấy luật qua hành động. Gài chi tiết để cuối phim có thể hiểu lại cảnh đầu. Dùng câu nói tự nhiên, tối đa hai câu cho cả cảnh dù đổi góc nhiều lần. Giữ nhịp hài hoặc căng thẳng theo câu chuyện. Không ép theo số từ hay thời lượng cố định. Khi có bản tham chiếu đã khóa, đối chiếu từng cảnh, không tự co thời lượng.

## 2. Chốt mốc lời và danh sách cú máy

Lời kể đã duyệt quyết định đồng hồ. Đọc [mẫu](jax_donut/shorts/example.json) để tạo `jax_donut/shorts/plan.json` cho tập mới. Mốc trong mẫu là dữ liệu thử. Khi làm phim, lấy mốc từ bản thu và đối chiếu âm tiết đầu mỗi cú máy.

- `frames` là tổng số khung ở 30 fps. `words` ánh xạ từ kèm số lần xuất hiện sang khung tuyệt đối, làm tròn từ giây nhân 30. Dùng mốc mở đầu cho đoạn im lặng nếu có. `cut_on_word` phải trùng `start`.
- Theo Kreelux, mỗi cú máy có một đường camera riêng. `start` tính cả, `end` không tính. Khóa cuối tối đa ở `end-start-1`. Không nội suy qua điểm cắt. Mỗi `scene` là một mã cảnh duy nhất, có thể chứa nhiều cú máy. Mỗi câu trong `lines` chỉ khai báo một lần.
- Khóa camera gồm khung cục bộ, x, y, z của điểm nhìn, độ rộng, yaw, elev, roll, lens. Đơn vị stud và độ. Y hướng lên, mặt nhân vật mặc định nhìn +Z. Xoay theo cung ngắn. Dùng toàn cảnh để định vị, cận để thấy phản ứng, hai người trong khung khi trao vật hoặc giúp nhau.

## 3. Đạo diễn và dựng hình
Trước khi dựng đạo cụ, chạy bước [tìm và so sánh asset miễn phí](ENVIRONMENT.md) và kiểm tra bằng check_builders.py.

Áp dụng [quy tắc môi trường](ENVIRONMENT.md) từ lúc chọn địa điểm đến kiểm tra góc máy.

- Đặt nhân vật bằng `at = [x,z,yaw]`. Cứ mỗi thay đổi mới thêm một dòng `cues = [[khung cục bộ,hành động,tên mặt HD,giá trị], ...]`. Khóa đầu ở 0. Mặt giữ tới mốc kế tiếp. Xem [tên gốc](jax_donut/shorts/faces.txt).
- `idle` thở nhẹ, giá trị 0. `look` đặt hướng đầu tương đối. `turn` quay thêm theo góc đã cho, đầu đi trước. `walk` và `run` tiến số stud đã chọn. `react` ngả người rồi trở về. `reach` nâng tay phải theo góc. `hold` gắn tấm thẻ nhỏ vào tay trong khoảng lệnh đó. Đảm bảo vị trí đầu mỗi cú máy khớp cú trước nếu cùng hành động.
- Dùng [R6](jax_donut/shorts/r6.py) để tùy chỉnh động tác nâng cao. [Bài ngã và đỡ](jax_donut/shorts/r6_take.py) là đoạn đã dàn riêng cho Jax và bố, dùng `"rescue_at": 162` thay cho toàn bộ trường `cast` để bắt đầu đúng khung 162, giữ nguyên dáng và mặt hai người. Ví dụ cú máy dài 44 khung sẽ lấy từ 162 đến hết 205. Dùng 98 cho lúc chống tay, 116 cho phản ứng sau ngã. Đặt camera riêng và dùng bối cảnh đủ chiều sâu như `street`. Toàn bài có 300 khung. Tiếp xúc phụ thuộc khoảng cách, tư thế và tầm với. Không kéo dài tay. Kiểm tra lại khi thay người, tư thế hoặc mốc. Không có giả lập vật lý tự động.
- Phố 3D dùng `street`. Tường trường dùng `board_wall`, `canteen`, `corridor`, `windows`. Sàn và đạo cụ ở trong không gian 3D. Khi camera vượt mép phông, đổi đường máy hoặc góc phông. Không tương tác với vật chỉ có trong ảnh.
- Chỉ viết thay đổi theo cảnh, không chép lại thư viện. Nội suy giảm số khóa cần viết. Đo token bằng cùng bộ đếm trên các tệp chỉ đạo mới và tách riêng thư viện dùng chung. Chưa có kết luận tiết kiệm token từ bài R6 đầu tiên.

## 4. Kiểm tra trên GitHub Actions miễn phí

Từ `jax_donut`, dùng `python -B -m shorts check shorts/plan.json` để kiểm tra dữ liệu nhẹ. Trên nhánh `viet/shorts-<tên>` đặt `shorts/REQUEST` theo [workflow](.github/workflows/shorts.yml). Đẩy thay đổi của tập và chế độ cùng một commit.

| Chế độ | Kết quả |
| --- | --- |
| check | Kiểm tra nhẹ, không dùng ảnh HD |
| qa | Kiểm tra 7 vai, 30 ảnh HD, chuyển động 300 khung và ảnh mẫu |
| proof | QA và ảnh đầu, giữa, cuối mỗi cú máy, mốc camera, diễn xuất và 0,25 giây/lần trong 3 giây đầu |
| render | QA và toàn bộ khung PNG theo thứ tự, mặc định 540×960 cho bản dựng hình |

Ba chế độ dùng ảnh cần ZIP gốc. Đối chiếu SHA và nhánh của run với commit vừa đẩy, lấy HEX trong artifact `public-1-HEX` của lần chạy đó. Tại gốc kho có Git đã xác thực và Python có cryptography, chạy `python jax_donut/shorts/transfer.py send RUNID-1 HEX /duong-dan-rieng` trong lúc máy chờ. Thư mục riêng chứa Roblox HD Faces.zip. Máy chỉ nhận 30 ảnh đã mã hóa cho run này. Dọn nhánh tạm `lab-inbox-RUNID-1` sau khi nhận và xác minh nhánh chỉ chứa gói sealed của lần này. Không lưu khóa hoặc tệp ảnh gốc vào Git. Sau khi xong, trả REQUEST về check.

Đọc summary rồi xem hình. Kiểm tra rõ mặt, hướng nhìn, ánh sáng, mép ảnh, chân trượt, tay xuyên hoặc che mặt, điểm cầm, phản ứng, hướng trục máy và nhịp gây cười. Số đo khối tay chân không phát hiện được mọi lỗi thị giác. Thay đổi lớn cần thử cảnh ngắn trước. Khi sửa, xem cả khung trước và sau điểm cắt.

## 5. Ghép và giao

Workflow Shorts dừng ở hình và báo cáo. Dùng bước ghép của từng tập để ghép đúng thứ tự, âm thanh đã khóa và phụ đề. Kiểm tra số khung, độ dài, đồng bộ và toàn bộ bản cuối. Chỉ giao khi được phép. Giữ bản cũ, đưa MP4 lên GitHub Release riêng, tải lại và xác minh SHA-256. Gửi đường dẫn tải GitHub, có thể nhúng GIF xem nhanh.
