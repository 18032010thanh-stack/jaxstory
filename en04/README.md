# Nhà gia đình · EN04

**[Mở bản mặc định](JAX-EN04-Balanced.blend) · [Bản gọn](JAX-EN04-Light.blend) · [Nhà gốc có đủ đồ](JAX-Family-Home.blend) · [Kịch bản 40 giây](script.md) · [Phong cách 04](../docs/storytelling.md)**

## Bản mặc định · thêm lại đồ trong nhà

![Cùng vị trí máy, bên trái là bản gọn đã đổi màu, bên phải là bản nội thất vừa](review/Furnishings.jpg)

Bên trái là bản gọn đã đổi màu, bên phải là bản dùng cho EN04. [balanced.py](balanced.py) lấy đúng 21 món từ bản đầy đủ. Giữ toàn bộ 539 đối tượng của bản gọn và vị trí cũ của mọi món. [Danh sách](balanced.json) tính từng chồng sách và loa riêng.

- Phòng khách có ghế đơn, đèn cây, kệ sách, cây và đôi loa. Giữ khoảng trống trước sofa.
- Bếp có hai ghế quầy, máy pha cà phê, cốc, máy nướng, nồi, lò vi sóng, thớt và cây cán bột. Khay bánh vẫn ở giữa. Chưa đưa bàn ăn và bàn trà trở lại.
- [Phòng khách](review/Living.jpg) · [Bếp](review/Kitchen.jpg) · [Máy an ninh](review/Security.jpg).

## Cùng ngôi nhà · hai bảng màu

![Trái là màu gốc, phải là màu sáng, cùng camera](review/Compare.jpg)

**Bên trái là bản trước. Bên phải là bản đổi màu.** So từ đúng máy Living và Kitchen. Tường và mảng tường sau TV đổi sang trắng ngà, trần cùng khung cửa trắng, kính xanh sáng, tủ bếp xanh nhạt. Giữ nguyên sàn gỗ, sofa, TV, thảm, đèn thả, khay và 12 bánh.

- [Ảnh trước khi đổi màu](original/review) · [Bản gọn gốc](original/JAX-EN04-Light.blend) và [bản đủ gốc](original/JAX-Family-Home.blend) là hai file ở mốc 18dd4e9. [recolor.py](recolor.py) mở trực tiếp hai file này trong Blender 4.3.2, gán vật liệu mới cho bề mặt đã chọn và lưu bản sao.
- [Kết quả đối chiếu](palette-check.json) sau khi mở lại hai bản. Bản gọn giữ 539 đối tượng, bản đủ giữ 786. Kiểm tra vị trí, góc, kích thước, tọa độ đỉnh, cấu trúc lưới, máy quay, đèn và phơi sáng. Giữ cả 13 máy và 21 nguồn sáng trong mỗi file. Độ sáng mới đến từ màu, độ phản xạ và độ tự sáng của vật liệu.
- Chó trong file cũ còn nguyên để không đổi cảnh. Chờ chủ dự án gửi repo thú cưng có hoạt ảnh. Không đầu tư thêm vào mẫu tạm.
- Dùng bản gọn khi cần sàn trống hơn. [Ảnh góc an ninh](review/Security.jpg) cho thấy mối liên hệ giữa phòng khách, đảo bếp và hành lang.

## Thử góc có nhân vật

| 03 · Rủ bố ăn vụng | 04 · Bố canh bánh |
|---|---|
| ![Bố và Jax](review/Conspiracy.jpg) | ![Bố canh cửa](review/Lookout.jpg) |

[framing.py](framing.py) dùng cảnh tạm để thử bố V4, Jax R6, ẩn chó tĩnh và thử máy quay. Các file nhà giữ nguyên hệ thống máy quay gốc. Trong phim, cắt từ lúc bố gật đầu sang lúc đã canh cửa. Góc an ninh được dành cho đoạn hé lộ thủ phạm. [Nguyên tắc chọn cảnh](../docs/storytelling.md#dựng-hành-động-hài).

## Tham khảo và nguồn

Thiết kế dựa vào [thuyết minh Jacobs House I](https://usonia1.com/description/) và [ảnh kiến trúc, nội thất](https://usonia1.com/gallery/). Lấy bố cục chữ L, mái đua thấp, nhịp kính rộng, lõi giữa nhà và cách phòng sinh hoạt nối với hành lang riêng. Điều chỉnh cửa, khoảng giữa bếp và đảo theo người bố R6. Đảo, vị trí tủ, thiết bị và màu nội thất là lựa chọn riêng cho JAX. Bảng màu và khung hình dựa trên đoạn 00:05,8–00:11,8 của *How my DAD met my mom*. [Đối chiếu](../docs/environment.md).

- Đồ nhỏ, nội thất, khay, bánh và chó lấy từ bộ Kenney CC0 trên mạng. [Nguồn và mã kiểm tra từng file](assets/sources.json) · [Bản lưu dùng lại](assets/kenney.zip) · [Danh mục nhà đủ](inventory.json).
- Vật liệu gạch [Poly Haven](https://polyhaven.com/a/red_brick_03) CC0. [Nguồn gỗ và vật liệu dùng chung](../assets/environment/manifest.json). Kiến trúc dựng trong [house.py](house.py) trên nền công cụ môi trường của dự án.
- [GitHub Actions · bản đổi màu](https://github.com/18032010thanh-stack/jaxstory/actions/runs/52478057484) · [Bản có thêm đồ](https://github.com/18032010thanh-stack/jaxstory/actions/runs/52478364494). [Bản trước khi đổi màu](https://github.com/18032010thanh-stack/jaxstory/tree/18dd4e9cc6e73a82d0177d132e8cabe395bb6df9/en04).

## Tái lập

Chạy từ gốc dự án. Xuất ba file vào thư mục tạm, không ghi đè file đã duyệt. Chỉ dựng ảnh kiểm tra nặng trên GitHub Actions miễn phí. Workflow `en04-house.yml` dùng nhãn `[house-check]` trong tiêu đề commit có thay đổi mã dựng cảnh hoặc workflow, xuất 3 ảnh nhà và 2 ảnh có diễn viên. Lệnh bash run home-legacy chỉ để tái lập cách dựng cũ, bao gồm phép thử lối đi lịch sử. Quy trình đổi màu và thử khung hình không chạy phép thử đó.

```bash
bash run home
blender -b -t 4 --disable-autoexec out/home/JAX-Family-Home.blend --python-exit-code 1 -P en04/check.py
```
