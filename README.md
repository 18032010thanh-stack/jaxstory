# JAX STUDIO · In This Town × Kreelux

**[Tiếp tục từ đây](CONTINUE.md)** · [Chỉ mục tài liệu](docs/README.md) · [Lời giao việc](CODEX_PROMPT.txt)

Chủ dự án đã duyệt tiếp quản. Ưu tiên yêu cầu mới nhất. Không lặp lại báo cáo tiếp quản hoặc kiểm tra năng lực. Bến Mây giữ mặt V1, chỉ ảnh tĩnh. Các mục HD bên dưới dành cho dự án khác.

## Hệ thống HD dùng chung và thử nghiệm trước đây

[Quy trình 5 bước](PIPELINE.md) · [Bảng cảnh mẫu](jax_donut/shorts/example.json) · [30 biểu cảm](jax_donut/shorts/faces.txt) · [Kiểm tra trên Actions](.github/workflows/shorts.yml)

Từ thư mục `jax_donut`, chạy `python -B -m shorts check shorts/example.json` để kiểm tra bảng cảnh mà không tải mô hình. Các bước dựng hình dùng GitHub Actions. Xem [hướng dẫn](AGENTS.md) khi tiếp quản.

Bảy nhân vật dùng các định nghĩa gốc của JAX Shorts 2df1195 và [Town Story Engine](https://github.com/CocajolaOffical/town-story-engine/tree/709befbdfc002d8065014fffa1e86fe174f5b930/assets/avatars_classic). Xem [giấy phép](jax_donut/Town-Story-Engine-LICENSE.txt). Nhánh này kế thừa [thử nghiệm R6](https://github.com/18032010thanh-stack/jaxstory/releases/tag/jax-r6-motion-01). Tốc độ và số token của bài thử chỉ áp dụng cho đoạn đã đo.

Các phiên bản đã giao giữ nguyên trên nhánh riêng, gồm `viet/diem-v3` và `viet/vien-bi-01-04`. Các tệp dựng V1 cũ vẫn dùng quy trình cũ.

## Ảnh kiểm tra

[7 nhân vật](studio/qa/r6/cast.jpg) · [Jax và Ben](studio/qa/r6/words.jpg) · [Bố đỡ Jax](studio/qa/r6/rescue.jpg) · [Số đo](studio/qa/r6/summary.txt)

Các bảng ảnh là bằng chứng kiểm tra tại độ rộng 270 px. Tên và số dưới ảnh chỉ dùng cho QA. Khung hình sản xuất không có nhãn này.
Nguồn ảnh kiểm tra [GitHub Actions](https://github.com/18032010thanh-stack/jaxstory/actions/runs/52252158951).
