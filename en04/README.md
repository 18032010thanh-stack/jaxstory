# Nhà gia đình · EN04

**[Mở bản quay gọn](JAX-EN04-Light.blend) · [Nhà gốc có đủ đồ](JAX-Family-Home.blend) · [Kịch bản 40 giây](script.md) · [Phong cách 04](../docs/storytelling.md)**

Cả hai file dùng Blender 4.3.2, có sẵn vật liệu, ảnh đóng gói và máy quay. Đây là bối cảnh tĩnh. Bố, mẹ, Jax và hoạt hình chưa được đưa vào file. Mặc định dùng bản gọn. Phòng khách chỉ để sofa, thảm, kệ và TV. Bếp giữ thiết bị cố định, đảo bếp, đèn và khay bánh. Chó là nhân vật tĩnh để lấy tỉ lệ, đặt tại điểm diễn. Không có thị trấn ngoài cửa sổ.

![Góc máy cố định nhìn từ bếp về phòng khách](review/Security.jpg)

| Phòng khách | Bếp |
|---|---|
| ![Khoảng trống trước sofa](review/Living.jpg) | ![Phía Jax đến lấy bánh](review/Kitchen.jpg) |
| ![Khay ba hàng bốn bánh](review/Tray.jpg) | ![Biscuit ở góc thấp](review/Dog.jpg) |

## Giữ vị trí qua từng tập

- File nhà gốc giữ cả khu ăn, phòng tắm, giặt, ba phòng ngủ và hành lang. Dùng bản này để lựa đồ khi tập khác cần. Không phải quay hết. [Xem mặt bằng và các phòng](review/Full.jpg).
- Bản EN04 xuất phát từ chính file nhà gốc. Bỏ hẳn 102 trong 146 đối tượng gốc của asset nhập về. 44 mục còn lại tính cả 12 bánh, cửa, đèn, tủ lắp ghép, chó và khay. Số này không phải số vật nhân vật phải chạm. Script so ma trận thế giới của mọi đối tượng còn lại. Các món giữ nguyên vị trí, hướng và kích thước.
- Khi làm tập sau, sao chép bản gọn. Từ nhà gốc, dùng **File → Append → Object** để lấy lại đúng nhóm đồ kèm các phần con, hoặc bổ sung nhóm cần giữ trong hàm `needed` của [light.py](light.py) rồi dựng lại. Tránh nhập trùng phòng hoặc di chuyển gốc. Thử lại các đường đi và góc máy bị ảnh hưởng.
- Trong **15 Cameras**, chọn Living, Kitchen, Tray, Security hoặc Dog. Máy Plan xem bản đầy đủ từ trên, tắt 02 Roof và các chụp đèn khi xem mặt bằng. Ảnh kiểm tra dùng đèn sáng để soi bố cục. Trước khi quay, cần phiên bản ánh sáng đêm, xác nhận hướng nhìn của bố, vị trí miệng chó và kiểm tra phần khung bị đèn thả che.

## Kiểm tra đường đi

[Biên bản tự động](light.json) ghi tọa độ và số mẫu. Dùng bao hộp theo trục khi nhân vật hạ tay, lấy dư so với bề rộng và chiều sâu rig đứng. Bố đi phía sau đảo, Jax vòng phía trước tránh Biscuit. Tính cả các mặt bếp, đèn, tường và chó, bỏ qua sàn và thảm thấp. Hai dải kiểm tra không cắt vật cản tại 405 điểm của bố và 394 điểm của Jax. Chưa đo quay người, vung tay, với bánh, chó tới sofa hay nhiều người đi cùng lúc. Khi diễn, phải xem lại điểm chạm theo [ghi chú từng cú máy](script.md).

## Tham khảo và nguồn

Thiết kế dựa vào [thuyết minh Jacobs House I](https://usonia1.com/description/) và [ảnh kiến trúc, nội thất](https://usonia1.com/gallery/). Lấy bố cục chữ L, mái đua thấp, nhịp kính rộng, lõi gạch, trần gỗ và cách phòng sinh hoạt nối với hành lang riêng. Điều chỉnh cửa, khoảng giữa bếp và đảo theo người bố R6. Đảo, vị trí tủ, thiết bị và màu nội thất là lựa chọn riêng cho JAX. Cảnh trong nhà ở khoảng 00:22–00:25 của phim tham chiếu gợi ý cách dành sàn trống và phân khu gạch, gỗ.

- Đồ nhỏ, nội thất, khay, bánh và chó lấy từ bộ Kenney CC0 trên mạng. [Nguồn và mã kiểm tra từng file](assets/sources.json) · [Bản lưu dùng lại](assets/kenney.zip) · [Danh mục nhà đủ](inventory.json).
- Vật liệu gạch [Poly Haven](https://polyhaven.com/a/red_brick_03) CC0. [Nguồn gỗ và vật liệu dùng chung](../assets/environment/manifest.json). Kiến trúc dựng trong [house.py](house.py) trên nền công cụ môi trường của dự án.
- [GitHub Actions bản gọn](https://github.com/18032010thanh-stack/jaxstory/actions/runs/52474243872) · [Bản đầy đủ](https://github.com/18032010thanh-stack/jaxstory/actions/runs/52473640190). Lưu ảnh xem nhanh trong kho để xem sau khi tệp tạm hết hạn.

## Tái lập

Chạy từ gốc dự án. Dựng hai file vào thư mục tạm, không ghi đè file đã duyệt. Chỉ dựng ảnh kiểm tra nặng trên GitHub Actions miễn phí. Workflow `en04-house.yml` dùng nhãn `[house-check]` trong tiêu đề commit có thay đổi mã dựng cảnh hoặc workflow, xuất 5 ảnh bản gọn.

```bash
bash run home
blender -b -t 4 --disable-autoexec out/home/JAX-Family-Home.blend --python-exit-code 1 -P en04/check.py
```
