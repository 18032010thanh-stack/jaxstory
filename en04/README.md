# Nhà gia đình JAX · V2

**[Tải nhà đầy đủ](JAX-Family-Home.blend) · [Bản quay EN04](JAX-EN04-Balanced.blend) · [Bản gọn](JAX-EN04-Light.blend) · [Chuẩn màu và ánh sáng](../docs/environment.md)**

![Mặt bằng và các phòng](review/Full.jpg)

Nhà một tầng chữ L. Mở file Blender 4.3.2, chọn máy trong nhóm 15 Cameras rồi dùng Render Image để xem màu và ánh sáng. Bản đầy đủ có 146 mục nội thất, cửa, đèn và đạo cụ nhập từ thư viện. Các ảnh và vật liệu cần dùng đã đóng gói. Bố và Jax được nạp riêng khi dựng phim. Chó trong nhà vẫn là mẫu tĩnh.

| Máy | Khu vực |
|---|---|
| Living, Kitchen, Dining | Phòng khách, bếp, khu ăn |
| Kids, Sister, Parents | Ba phòng ngủ |
| Hall, Bath | Hành lang, phòng tắm và giặt |
| Plan | Mặt bằng, ẩn nhóm 02 Roof và chụp đèn để xem |
| Security, Tray, Dog, Exterior | Góc an ninh, khay, thú cưng và ngoại thất |

## Chuẩn đã duyệt

| Phòng khách | Bếp |
|---|---|
| ![V2](review/Conspiracy.jpg) | ![V2](review/Lookout.jpg) |

Hai ảnh trên dùng bản Balanced. Bản đủ có thêm bàn ăn, bàn trà và nội thất các phòng. [Danh sách 21 món](balanced.json) bổ sung cho bản gọn giữ nguyên tọa độ gốc. Giữ riêng [hai file nguồn](original) để tái lập. [Kiểm tra](palette-check.json) đối chiếu hình học và 13 máy gốc. Ba đèn hắt trần đưa tổng số nguồn sáng mỗi bản lên 24.

## Tái lập

Chạy `bash run home` từ gốc dự án. [recolor.py](recolor.py) mở hai file gốc và áp dụng [lighting.py](lighting.py), sau đó [balanced.py](balanced.py) tạo bản quay. Kết quả ở `out/home`. Dùng [framing.py](framing.py) khi cần thử riêng hai diễn viên. [GitHub Actions](https://github.com/18032010thanh-stack/jaxstory/actions/runs/52480363307) xuất 9 hình của nhà đầy đủ. Tài liệu và ảnh V1 lưu trong [lịch sử](https://github.com/18032010thanh-stack/jaxstory/tree/cf887f4/en04).

## Nguồn

Thiết kế dựa vào [thuyết minh Jacobs House I](https://usonia1.com/description/) và [ảnh kiến trúc, nội thất](https://usonia1.com/gallery/). Lấy bố cục chữ L, mái đua thấp, nhịp kính rộng, lõi giữa nhà và cách phòng sinh hoạt nối với hành lang riêng. Điều chỉnh cửa, khoảng giữa bếp và đảo theo người bố R6. Đảo, vị trí tủ, thiết bị và màu nội thất là lựa chọn riêng cho JAX. Bảng màu và khung hình dựa trên đoạn 00:05,8–00:11,8 của *How my DAD met my mom*. [Đối chiếu](../docs/environment.md).

- Đồ nhỏ, nội thất, khay, bánh và chó lấy từ bộ Kenney CC0 trên mạng. [Nguồn và mã kiểm tra từng file](assets/sources.json) · [Bản lưu dùng lại](assets/kenney.zip) · [Danh mục nhà đủ](inventory.json).
- Vật liệu gạch [Poly Haven](https://polyhaven.com/a/red_brick_03) CC0. [Nguồn gỗ và vật liệu dùng chung](../assets/environment/manifest.json). Kiến trúc dựng trong [house.py](house.py) trên nền công cụ môi trường của dự án.
