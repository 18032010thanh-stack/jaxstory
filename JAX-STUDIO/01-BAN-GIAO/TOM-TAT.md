# JAX STUDIO · Mốc bàn giao e0a0504

## Nguồn kiểm chứng

- [studio/jax-series](https://github.com/18032010thanh-stack/jaxstory/tree/e0a05047a08c63f98bb0e967a557cb9f5d536f6d) có 1225 tệp ở phiên bản này và 236 commit. Đây là gốc làm việc.
- [main](https://github.com/18032010thanh-stack/jaxstory/tree/abc8858a8b07549bd776fa5288bf66007d35a7aa) có 29 tệp và 7 commit. Có START_HERE.md và công cụ Blender riêng.
- render/studio dành cho dựng được phép. Đẩy vào đó có thể chạy Actions. Bản sao không tạo nhánh render.
- [Kiểm tra thư viện](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51842484259) tại 1a99eb8. Commit kế tiếp e0a0504 chỉ cập nhật tài liệu tiếp quản.

## Quyết định đang có hiệu lực

| Hạng mục | Quyết định |
|---|---|
| EP01–04 | Giữ các bản đã duyệt, EP03 V2.1 và EP04 V3.1 |
| EP05 | Chọn V1, giữ nguyên. Mã EP05 hiện hành là V3 lưu trữ. Mã V1 ở commit 6777ea27a8e30ed229b4ea6a0915b2edea7a84a3 |
| EP06 | V2 đã duyệt |
| EP07 | V2 đã kiểm tra nội bộ. Chưa thấy quyết định duyệt cuối trong hồ sơ Git |
| EP08–16 | V1 bị loại vì bắt nạt rập khuôn và tương tác cứng. Giữ bằng chứng kỹ thuật. Không tự phục hồi |
| EP08 mới | [Bản viết lại](../02-KICH-BAN/EP08-Bo-oi-den-luot-bo-roi.md) chờ duyệt. Chưa có phim mới |
| EP17–22 | Tạm dừng. Không nối lại hàng đợi cũ |
| Ý tưởng và gói AI | 20 kịch bản cũ dùng để đối chiếu. AI1–AI3 có S01–S15. Chưa có gói trả về của AI4. Tệp trong 05-GOI-GOC là dữ liệu lịch sử |

## Nhân vật và tài nguyên

Dùng [skill](../studio-jax-series/.agents/skills/jax-studio/SKILL.md) và [thư viện](../studio-jax-series/studio/library/jax20/README.md). Dùng jax20_ai1 cho cả ba nhóm. Jax giữ nguyên, a là Mimi, b là Ziggy, father_new là bố, d là bạn. lead_m và lead_f chưa chốt tên. Ngoại hình và trang phục AI1 được duyệt độc lập với diễn xuất và bản phim. Tìm 74 mục JAX20 trong 551 mục, gồm 5 nhân vật, 5 trang phục, 15 bối cảnh tách riêng, 29 đạo cụ, 5 hiệu ứng và 15 cảnh nghiên cứu. Xem nguồn và giấy phép trước khi dùng. Bối cảnh lớn cần đối chiếu công trình thật.

## Đạo diễn và âm thanh

- Mở bằng đẩy Jax ở khung đầu. Thể hiện chủ đích, mất thăng bằng, chống đỡ, tiếp đất, chế giễu, phá hoại và mất mát cụ thể. Xem thí dụ EP02 trong studio/episodes/ep02.py và ep02.json. EP02 lịch sử đẩy ở khung 94. Quy định mới dùng khung 0.
- Phân biệt động cơ từng người. Dựng không gian trước chuyển động. Kể bằng ánh mắt, hành động và phản ứng qua lại. Ưu tiên máy tĩnh hoặc zoom nhẹ. Kiểm tra tiếp xúc và xem ở tốc độ thật. BUG_049 và BUG_050 còn mở.
- Tập mới nguyên bản, dọc 1080 × 1920, 30 fps, không thoại, chữ tiếng Anh, tối đa 40 giây. Màn hình so sub theo EP02. LIVE phân biệt chủ và người xem. Đăng ký tự nguyện. Số sub tiếp tục tăng qua một triệu.
- Làm mới nhịp hiệu ứng, phản ứng và bản phối mỗi tập. Giữ tiếng click nhanh, kiểm tra đồng bộ, khả năng sử dụng nguồn âm thanh và nghe trọn bản cuối. Dùng nguồn có quyền. Nguồn ngoài Git cần được cung cấp riêng khi thiếu quyền.

## Sản xuất

Đọc [năm bước](../studio-jax-series/studio/automation/PIPELINE.md) và [chỉ thị chủ dự án](../studio-jax-series/OWNER_DECISIONS.md). Khi giao tập mới, đề xuất hai ý tưởng rồi chờ chọn. Khi chỉ yêu cầu sửa một kịch bản, trình bản sửa đó. Không tự ghi duyệt. Sau ý tưởng là chuẩn bị, xem thử, hoàn thiện và lưu hồ sơ. Chỉ miễn đúng bước có chữ ký hợp lệ. Không yêu cầu khóa riêng. Chỉ dùng tài nguyên miễn phí, tác vụ nặng trên GitHub Actions. Ưu tiên kiểm tra rủi ro trước và dựng lại đúng cảnh bị ảnh hưởng. n8n chỉ giám sát nếu cần.

studio/build.json còn spec ep16. Đây là dữ liệu cũ. Trạng thái kỹ thuật studio-reviewed và lịch sử năm bước không thay thế quyết định chủ dự án. Xem rejected_cuts, editorial_hold và next_action trong studio/series.json. Chỉ đăng hoặc giao phim khi được yêu cầu. Giao video phải có đường dẫn GitHub đã kiểm tra.
