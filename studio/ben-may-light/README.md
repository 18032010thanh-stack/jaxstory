# Bến Mây · Thử ánh sáng ngày và đêm

10 ảnh 720 × 1280 trên GitHub Actions. Mỗi hàng dùng cùng vị trí, tư thế V1, vật thể và máy ảnh. Ba góc đầu lấy từ benmay.views.

| Góc | Ngày | Đêm |
|---|---|---|
| 01 · Toàn cảnh | [![](01-day.jpg)](01-day.jpg) | [![](01-night.jpg)](01-night.jpg) |
| 02 · Phố chợ | [![](02-day.jpg)](02-day.jpg) | [![](02-night.jpg)](02-night.jpg) |
| 03 · Bến thuyền | [![](03-day.jpg)](03-day.jpg) | [![](03-night.jpg)](03-night.jpg) |
| 04 · Phòng khách | [![](04-day.jpg)](04-day.jpg) | [![](04-night.jpg)](04-night.jpg) |
| 05 · Phòng ăn | [![](05-day.jpg)](05-day.jpg) | [![](05-night.jpg)](05-night.jpg) |

## Cách dùng trong JAX

- Chạy fetch_decor.py trong bước tải tài nguyên của Actions trước khi nhập benmay. Sau khi tạo context, gọi props_cc.materials() để đăng ký map Poly Haven. engine.surface nhận tên texture, normal OpenGL và ảnh ARM với ba kênh AO, roughness và metallic.
- [Shader](../../jax_donut/lighting.glsl) tính phản xạ GGX và Fresnel trong không gian tuyến tính. Mẫu không có map riêng dùng vật liệu mặc định. Cảnh đêm tắt nắng, thay bầu trời, ánh sáng nền, độ sáng cửa kính và phản chiếu mặt nước. Đèn điểm giảm theo khoảng cách, chưa có shadow map riêng từng đèn.
- [Thư viện vị trí](../../jax_donut/landmarks.py) lưu x, y, z và góc quay theo độ. Dùng town.at('kiosk'), home.prop('sofa','sofa_02',width=9) hoặc home.actor('left','jax','happy') để đặt vật và người. Với phố, thêm populate() một lần sau khi đưa hình học phố vào hàng đợi.
- Gọi light_set('town','night') trước khi render, hoặc chọn day. Nội thất dùng living, dining hoặc study. [Ví dụ chạy](../../jax_donut/light_test.py) giữ lại cùng danh sách lệnh vẽ cho mỗi cặp. Các vai và xe chỉ có tư thế tĩnh.
- [Nguồn và giấy phép](../../CREDITS.md) · [Dữ liệu ảnh](metrics.json). Trường mapped ghi các vật liệu có tên gắn sẵn trong hàng đợi. Vữa và nhựa đường tự gán trong engine khi vẽ.

[GitHub Actions · 52325013338](https://github.com/18032010thanh-stack/jaxstory/actions/runs/52325013338)
