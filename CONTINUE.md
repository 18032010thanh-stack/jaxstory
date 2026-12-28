# Codex tiếp tục từ đây · JAX Studio

**Đã duyệt tiếp quản.** Trao đổi bằng tiếng Việt. Dùng nhánh [viet/ben-may-assets](https://github.com/18032010thanh-stack/jaxstory/tree/viet/ben-may-assets). Đọc trang này là đủ để nối việc. Chỉ mở tệp liên quan trực tiếp đến yêu cầu mới. Bỏ báo cáo bảy mục, kiểm tra năng lực, đọc lại lịch sử và xin tiếp quản lại.

**Mốc hiện tại** — [Tới liền!](studio/toi-lien/README.md) là tập mới của Jax ở Bến Mây. [Tải V2 chuyển động](https://github.com/18032010thanh-stack/jaxstory/releases/download/toi-lien-jax-v2/Toi-lien-JAX-V2-FullHD.mp4) · [Đường đi và chân trụ](studio/toi-lien/qa-v2/motion.json) · [V1](https://github.com/18032010thanh-stack/jaxstory/releases/download/toi-lien-jax-v1/Toi-lien-JAX-FullHD.mp4) · [Kịch bản](studio/toi-lien/Kich-ban.md) · [SRT](studio/toi-lien/Toi-lien.srt). 35 cảnh, 66 cú máy, 3.164 khung, 1080 × 1920, 30 fps. Phim có chữ trên hình, chưa ghép tiếng. Dùng [bảng dựng của tập](studio/toi-lien/shots.json) khi sửa. Giữ giọng kể đời thường miền Nam và nhân vật V1. Chưa có bản thu để căn lời.

**Tập trước · Điểm đổi tiền** — Chủ dự án đã duyệt V2. Đã ghép đủ 52 cảnh và dựng [bản hình V2 Full HD không tiếng](studio/ben-may-film/qa-fullhd/README.md). [Tải MP4](https://github.com/18032010thanh-stack/jaxstory/releases/download/ben-may-52-v2-fullhd-silent/Ben-May-52-V2-FullHD-Silent.mp4) · 2 phút 59 giây · 1080 × 1920 · 30 fps · 5.370 khung · 149 cú máy. Giữ mặt V1. Dùng [bảng dựng Full HD](studio/ben-may-film/fullhd-plan.json) khi tra vị trí cảnh trong bản này. Chưa dùng âm thanh hay phụ đề. Chỉ ghép tiếng khi có yêu cầu.

**[Thư viện nhân vật](studio/library/README.md)** — [Jax V1 có nội suy chuyển động](studio/library/characters/jax/README.md). Đã tách động tác ở cảnh 18, 21, 25, 29, 45 và 52 thành mã dùng lại. Mặt V1 đổi theo mốc. Giữ riêng hệ Shorts R6. Bản phim đã phát hành không thay đổi.

**Bản thử đã duyệt** — [Bản duyệt V2 của 14 cảnh](studio/ben-may-film/qa-v2/README.md) · [Tải MP4 thử](https://github.com/18032010thanh-stack/jaxstory/releases/download/ben-may-14-v2-review/Ben-May-14-V2-Silent.mp4) · 52,97 giây · 540 × 960 · 30 fps. Giữ mặt V1 và thời lượng từng cảnh, chưa ghép tiếng. Bản thử tách riêng, 38 cảnh khác giữ nguyên.

**Phim nền** — [Bản hình chuyển động V1 không tiếng](studio/ben-may-film/README.md) đã dựng đủ 52 cảnh Điểm đổi tiền ở Bến Mây. [Tải MP4](https://github.com/18032010thanh-stack/jaxstory/releases/download/ben-may-52-silent-v1/Ben-May-52-Silent.mp4) · 2 phút 59 giây · 720 × 1280 · 30 fps. Chủ dự án yêu cầu chỉ render hình. Giữ bản này riêng, chưa ghép tiếng hay phụ đề. Khi chỉnh cảnh phim, tra `scene` trong [bảng 128 cú máy](studio/ben-may-film/picture-plan.json) và xem hai phía điểm cắt. Mốc hình dùng dữ liệu thời gian đã lưu, chưa kiểm tra đồng bộ với bản thu.

**Bộ ảnh đã duyệt** — Đã dựng [52 ảnh ngày và đêm, mỗi cảnh một ảnh](studio/ben-may-52/README.md) cho Điểm đổi tiền ở Bến Mây. [Tải ZIP](https://github.com/18032010thanh-stack/jaxstory/releases/download/ben-may-52-v1/Ben-May-52.zip) · [364 ảnh kiểm tra](studio/qa/ben-may-52/README.md). Giữ riêng [bộ 10 ảnh mẫu](studio/ben-may-assets/README.md) và các album cũ.

Khi sửa ảnh tĩnh, mở đúng dòng trong [danh sách khung](jax_donut/episode52.py) và [thông tin ảnh](studio/ben-may-52/shots.json), so với JPG cùng số. Giữ góc và các mốc khác nếu không được yêu cầu đổi. Workflow hiện gọi `environment_check.py` và `stills.py --album52` khi đẩy mã dựng hình. Lưu ý [hướng dẫn trước](docs/NEXT.md) mô tả workflow cũ. Chưa có yêu cầu mới thì không dựng lại.

Giữ JAX và mặt **V1**, phong cách game low-poly, cây không tán tròn, lời và thời lượng đã khóa. Chỉ đổi hình, ghép tiếng hoặc xuất lại khi có yêu cầu. Chỉ dùng tài nguyên miễn phí và GitHub Actions miễn phí cho việc nặng. Tìm, so sánh và ghi nguồn asset trước khi tự dựng. Giữ kiểm tra chất lượng sản phẩm. Không đưa khóa, ZIP riêng hoặc tư liệu chưa được phép lên kho công khai.

Mã dựng bộ 52 ở [e75780d](https://github.com/18032010thanh-stack/jaxstory/commit/e75780d). Làm việc từ đầu nhánh mới nhất để giữ cả album. [Mục lục tra cứu khi cần](docs/README.md).
