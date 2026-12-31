# Jax Family · Nhánh `jax-family`

**Jax tóc đỏ (`Redhead`) là nhân vật chính mặc định cho mọi tập mới.** Cậu tóc đen có ID cũ `Lead` là vai phụ. Dùng tạo hình áo đỏ đen, dây chuyền ngôi sao và quần jeans đã chốt. Quyết định này thay thế mô tả Jax áo xanh trong tài liệu cũ trên nhánh này.

Khi làm nội dung có nhân vật, đọc [prompt Jax Family](JAX_FAMILY_MAIN.md) và xem [ảnh mẫu](JAX_FAMILY_REDHEAD.jpg). Giữ vai và tạo hình trên cho đến khi chủ dự án yêu cầu thay đổi.

---

# JAX Storytime

Áp dụng cho nhánh kể chuyện `studio/jax-storytime`. Giữ riêng hàng đợi JAX Shorts.

## Hỏi trước khi làm

- Trước khi bắt đầu một thay đổi, nêu ngắn gọn phần sẽ sửa, phần giữ nguyên và kết quả sẽ gửi. Hỏi rõ những lựa chọn còn mơ hồ và chờ chủ dự án xác nhận. Nếu đã được duyệt rõ, thực hiện đúng phạm vi đó, không hỏi lại cùng một việc.
- Nếu phát sinh ý tưởng ngoài phạm vi đã duyệt, giải thích lý do và hỏi trước khi thực hiện. Không tự đổi nhà, đồ đạc, góc máy hay nhân vật khi yêu cầu chỉ liên quan đến màu và ánh sáng.
- Với bản thử theo video, đối chiếu trực tiếp đúng số ảnh và mốc thời gian được chỉ định. Xem lại kết quả và gửi ảnh cạnh nhau. Khi chủ dự án yêu cầu xem trước, giữ bản thử riêng và chờ duyệt trước khi thay bản chính hoặc đẩy lên GitHub.

## Quy tắc dựng phim

- Đọc [phong cách Hài gia đình qua lời kể của Jax, ba thủ pháp và danh mục kịch bản](docs/storytelling.md). Với EN04 dùng [kịch bản riêng](en04/script.md) và [nhà có nội thất vừa phải](en04/README.md). Giữ nguyên bản đủ để phục hồi tọa độ. Giữ đồ sinh hoạt theo cụm ở rìa và chừa vùng hành động chính. Dùng bản Balanced cho EN04, giữ Light và Full để đối chiếu. Đạo cụ nhỏ lấy từ nguồn mạng đã kiểm tra giấy phép. Không tự vẽ.

- Trước khi dựng, đọc [nguyên tắc chọn cảnh và cắt hành động](docs/storytelling.md#dựng-hành-động-hài), [chuẩn môi trường](docs/environment.md) và kịch bản của tập. Với nhà gia đình, xem hai ảnh có diễn viên của EN04 trước. Ba ảnh Puppet là tài liệu riêng của [phim cũ](docs/plan.md).
- Chọn nhân vật chính của cú máy, điều phải thấy, điều cần giấu và tư thế chốt rồi mới làm chuyển động. Ưu tiên góc nhìn, tiêu cự, ánh mắt và thời điểm cắt. Cho nhân vật phụ xuất hiện ngay giữa hành động. Cho phép lướt xuyên hoặc chồng hình nếu câu chuyện vẫn dễ hiểu. Không dùng kiểm tra va chạm hoặc khoảng trống phụ đề làm điều kiện bắt buộc cho mọi cảnh.
- Khi yêu cầu đổi màu nhà, mở đúng file đã duyệt rồi chỉ sửa vật liệu. Giữ nguyên cấu trúc, nội thất, camera và đèn. Dùng ảnh cùng góc để đối chiếu. Thử máy có diễn viên ở cảnh riêng.
- Chuẩn nhà gia đình từ EN04 trở đi là V2 đã duyệt trong [lighting.py](en04/lighting.py). Giữ tường kem, trần dịu, gỗ ấm và tủ xanh nhạt. Tắt tự phát sáng ở tường, trần và tủ. Chọn chế độ phòng sau khi nạp nhân vật theo [hướng dẫn](docs/environment.md). Giữ thân bố sáng hơn ở phòng khách và ánh sáng ấm hơn ở bếp. Hỏi trước khi đổi chuẩn. en04/house.py và scripts/environment.py là mã dựng gốc. Tìm trong thư viện và nguồn miễn phí có giấy phép rõ, lưu nguồn. Giữ bố V4 tóc đen và Jax áo xanh cho đến khi duyệt tạo hình mới. Chờ repo thú cưng của chủ dự án để dùng chuyển động có sẵn.
- Xem ảnh từ góc khán giả. Chỉ kiểm tra thêm tiếp xúc có ảnh hưởng tới hành động chính hoặc trò đùa. Sửa thứ gây hiểu nhầm trong hình. Dùng GitHub Actions miễn phí cho tác vụ nặng.
- Bản 30 giây và bộ ảnh Workbench cũ là tư liệu thử chuyển động. Giữ chúng để tái lập. Không lấy nền phẳng của chúng làm chuẩn hình ảnh. Chờ chủ dự án duyệt trước khi làm phim dài.

## Trước khi dựng phim
Đọc [skill diễn xuất](ACTING_SYSTEM/SKILL.md) và [tiến độ](ACTING_SYSTEM/COVERAGE.json). Tra cứu trước khi tạo mới. Chạy bộ kiểm tra trước khi render.

Đọc VISUAL_REVIEW/SKILL.md từ gốc kho trước khi dựng. Chạy cổng preview trước ảnh chốt, render trước phim dài và deliver sau khi xem bản ghép. Lưu lỗi mới cùng ảnh minh họa.
