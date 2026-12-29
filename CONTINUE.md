# JAX Studio · Bàn giao cho Codex

Chủ dự án đã duyệt tiếp quản. Nếu chưa có yêu cầu cụ thể, hỏi đúng một câu **“Bạn muốn mình làm gì tiếp theo với JAX Studio?”** rồi chờ trả lời. Nếu đã có yêu cầu, làm theo phạm vi đó. Không kiểm tra năng lực, báo cáo tiếp quản hoặc xin tiếp quản lại.

Chỉ ghi vào bàn giao những gì chủ dự án đã duyệt rõ ràng. Không ghi phần chưa duyệt vào tài liệu bàn giao, bộ quy tắc hay mặc định của hệ thống. Việc đã dựng, kiểm tra hoặc tải lên GitHub không có nghĩa là đã duyệt. Không tự chọn phiên bản Bến Mây. Nếu cần chọn bản mà chưa rõ, hỏi lại trước khi làm.

Trao đổi bằng tiếng Việt. Đọc trang này là đủ để bắt đầu. Chỉ mở những tệp liên quan đến việc được giao.

## Chọn đúng bản Bến Mây

[Nhánh bàn giao](https://github.com/18032010thanh-stack/jaxstory/tree/viet/ben-may-assets) lưu hệ thống và tài liệu. Nếu chủ dự án nói “Bến Mây cũ” mà chưa xác định được bản, hỏi “Bạn muốn dùng bản Bến Mây nào? Bạn có thể gửi tên nhánh, ảnh hoặc đường dẫn bản bạn nhớ.” Tra [các nhánh đã lưu](https://github.com/18032010thanh-stack/jaxstory/branches/all?query=ben-may) khi cần. Phân biệt bản bối cảnh, bản nhân vật và bản dựng phim. Giữ nguyên bản gốc, không tự ghép thay đổi từ bản khác.

## Phạm vi đã duyệt của Điểm đổi tiền

Chủ dự án đã duyệt bộ ảnh và bản thử V2, đồng ý ghép đủ 52 cảnh và xuất Full HD không tiếng. Phê duyệt này chỉ áp dụng cho Điểm đổi tiền.

**Bản thử đã duyệt** — [Bản duyệt V2 của 14 cảnh](studio/ben-may-film/qa-v2/README.md) · [Tải MP4 thử](https://github.com/18032010thanh-stack/jaxstory/releases/download/ben-may-14-v2-review/Ben-May-14-V2-Silent.mp4) · 52,97 giây · 540 × 960 · 30 fps. Giữ mặt V1 và thời lượng từng cảnh, chưa ghép tiếng. Bản thử tách riêng, 38 cảnh khác giữ nguyên.

**Bộ ảnh đã duyệt** — Đã dựng [52 ảnh ngày và đêm, mỗi cảnh một ảnh](studio/ben-may-52/README.md) cho Điểm đổi tiền ở Bến Mây. [Tải ZIP](https://github.com/18032010thanh-stack/jaxstory/releases/download/ben-may-52-v1/Ben-May-52.zip) · [364 ảnh kiểm tra](studio/qa/ben-may-52/README.md). Giữ riêng [bộ 10 ảnh mẫu](studio/ben-may-assets/README.md) và các album cũ.

## Tra cứu hệ thống khi có việc

- [Chỉ mục](docs/README.md) · [Quy trình 5 bước](PIPELINE.md) · [Quy tắc môi trường](ENVIRONMENT.md) · [Thư viện](studio/library/README.md) · [Hệ thống Shorts Việt](https://github.com/18032010thanh-stack/jaxstory/tree/studio/viet-story).
- [Mã dựng bộ ảnh](jax_donut/episode52.py) · [Bảng 52 ảnh](studio/ben-may-52/shots.json) · [Bảng dựng Full HD](studio/ben-may-film/fullhd-plan.json) · [Quy trình GitHub Actions](.github/workflows/).
- Giữ nguyên lời, thời lượng, hình và tiếng đã khóa nếu chưa có yêu cầu thay đổi. Dùng tài nguyên miễn phí, kiểm tra nguồn và quyền sử dụng. Chỉ chạy việc nặng trên GitHub Actions miễn phí. Không đưa khóa hoặc tư liệu riêng lên kho công khai.
