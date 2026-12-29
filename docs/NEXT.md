# Quy trình cũ của bộ ảnh thử Bến Mây

Chỉ tra cứu khi được yêu cầu. Làm theo [hướng dẫn bàn giao](../CONTINUE.md) để chọn phiên bản và phạm vi công việc.

## Đúng nhánh

Dùng đầu nhánh `viet/ben-may-assets`. Nếu đang ở main hoặc có thay đổi riêng, tạo worktree mới tại đường dẫn trống. Không reset hoặc ghi đè việc đang làm.

```sh
git fetch origin refs/heads/viet/ben-may-assets
git worktree add -b viet/ben-may-next ../ben-may-next FETCH_HEAD
```

Đổi tên nhánh mới nếu tên đó đã dùng. Đẩy riêng tài liệu không kích hoạt dựng hình. [Workflow ảnh](../.github/workflows/diem-stills.yml) hiện chỉ chạy trên `viet/ben-may-assets` khi thay đổi `jax_donut/**` hoặc chính workflow. Nếu triển khai trên nhánh mới, thêm đúng nhánh đó vào bộ lọc trong cùng commit. Kiểm tra SHA của lần chạy. Tránh sửa workflow đóng gói ảnh cũ chỉ để thử.

## Chọn đúng đầu việc

| Muốn chỉnh | Nơi cần mở |
|---|---|
| 01 toàn cảnh, 02 phố chợ, 03 bến thuyền | [benmay.py](../jax_donut/benmay.py) dựng phố, cầu, thuyền, xe máy và ba máy tĩnh. [landmarks.py](../jax_donut/landmarks.py) đặt người, xe, vị trí và đèn. |
| 04 phòng khách, 05 phòng ăn | [score_sets.py](../jax_donut/score_sets.py) dựng phòng. [score_story.py](../jax_donut/score_story.py) đặt bàn ghế. [light_test.py](../jax_donut/light_test.py) chứa bố cục riêng của ảnh thử. |
| Đổ bóng hoặc bề mặt | [engine.py](../jax_donut/engine.py), [lighting.glsl](../jax_donut/lighting.glsl), [point_shadows.py](../jax_donut/point_shadows.py). Mỗi đèn điểm có sáu hướng đo độ sâu. Cảnh ngoài phố ban đêm dùng 23 đèn. |
| Mẫu có sẵn và nguồn | [assets.json](../jax_donut/assets.json) ghi 33 ứng viên cho 7 lựa chọn. [fleet_assets.py](../jax_donut/fleet_assets.py) nạp xe và thuyền. [props_cc.py](../jax_donut/props_cc.py) nạp nội thất. [sources.json](../jax_donut/sources.json) giữ URL và mã kiểm tra. |
| Gương mặt và phục trang | [cast_profile.py](../jax_donut/cast_profile.py), [art.py](../jax_donut/art.py), [stage.py](../jax_donut/stage.py). Giữ V1 và thư viện hiện tại. Không cần ZIP HD cho bộ này. |

## Sau khi chủ dự án duyệt triển khai toàn tập

1. Dùng [locks3.py](../jax_donut/locks3.py), [mốc](../jax_donut/diem/locks.csv) và [lời](../jax_donut/diem/v2_lines.json). Giữ 5.370 khung ở 30 fps, tương đương 179 giây. 52 cảnh có 60 khoảng khóa và 35 điểm chuyển bổ sung cần xem hai phía.
2. [town3.py](../jax_donut/town3.py) điều phối cảnh truyện. Chuyển phần thiết lập dùng chung từ light_test vào nơi dựng từng cảnh. Gọi light_set đúng nơi, đúng thời điểm, đặt lại sau khi chuyển cảnh. Tránh gọi populate nguyên xi vào cảnh đã có Jax, Ben hoặc người khác. Chọn người nền riêng để không nhân đôi nhân vật, xe và đèn. Tư thế của bộ 10 ảnh chỉ dùng để thử vật liệu.
3. Gọi [environment_check.py](../jax_donut/environment_check.py) trong Actions cho ảnh kiểm tra toàn tập. Workflow hiện chạy fleet_check và light_test, chưa gọi chương trình kiểm tra và xuất toàn tập. Đọc summary, đối chiếu từng bảng, kiểm tra thủ công đạo cụ, chân, tay, mặt và hai phía điểm cắt. [314 ảnh kiểm tra trước](../studio/qa/ben-may/README.md) thuộc bản cũ. Chú ý thực đơn ở 1064 và 1089, mép phố P02, tường P16 và chồng đĩa P19.
4. Khi đủ chất lượng, dùng [stills.py](../jax_donut/stills.py) ghi ra `market-proof/`. Cấu hình hiện tại lấy 161 ảnh truyện và 19 ảnh bối cảnh. Xem lại các góc ghi đè trong stills.py. Lưu kết quả vào thư mục và release mới. Không ghi đè album hay tag trước. [Album cũ](../studio/diem-ben-may/README.md) có mục lục và lời theo cảnh.
5. Nếu cần thêm model, áp dụng [quy tắc tìm asset](../ENVIRONMENT.md). Kiểm tra hồ sơ bằng asset_gate và check_builders. Không sửa mốc cũ để vượt kiểm tra. Những kiểm tra này áp dụng cho sản phẩm, không dùng để sát hạch Codex.

## Ghi chú kỹ thuật

- Mặt đường và tường dùng texture Poly Haven. Mẫu có đủ dữ liệu dùng normal và ARM. Các mẫu GLB thiếu normal riêng dùng pháp tuyến hình học và thông số của model.
- Chỉ đọc khóa Sketchfab từ nguồn bảo mật nếu thực sự cần tải thêm. Các mẫu đã chọn đã có sẵn trên GitHub hoặc trong manifest. Không cần xin lại khóa để xem, chạy thử hay tiếp tục với tài nguyên hiện có.
- Bản dựng 10 ảnh và bộ kiểm tra đều là ảnh tĩnh. Chưa có phê duyệt chuyển động từ các ảnh này.
