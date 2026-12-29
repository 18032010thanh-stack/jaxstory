# Phong cách môi trường JAX Storytime

Giữ hình khối và biểu cảm Roblox của nhân vật. Dựng không gian có tỷ lệ, công năng và chiều sâu như một nơi có người sống. Khi nhìn một khung hình tắt tiếng, người xem cần nhận ra nhân vật đang ở đâu, nhìn gì và sắp tương tác với vật nào.

## Ba cảnh mốc của Bố bị giật dây

Các ảnh dưới là mẫu định hướng 3D. Mốc thời gian thuộc video tham chiếu người dùng cung cấp. Giữ rig R6 của JAX, bố V4 tóc đen và Jax áo xanh.

### Bếp nối phòng khách · 00:22–00:25

![Jax đưa chuối tại chỗ giao sàn gạch và sàn gỗ](../previews/environment/kitchen.png)

Jax đưa chuối trong nhà. Dải chuyển sàn gạch sang gỗ, sofa quay về TV và cửa sổ nhìn ra phố giúp định vị hai người. Giữ lối sang sân, hướng nhìn và vị trí chuối qua các cú cắt. Nếu chuối xuất hiện ngoài sân sau đó, cần cho thấy cách nó ra đó.

### Sân sau · 02:03–02:09

![Góc thấp thấy robot gạch và robot xe giữ bố](../previews/environment/yard.png)

Cỏ có vân nhỏ, hàng rào gỗ thấp, tán cây phân mảng xanh và nhà lân cận tạo nhiều lớp. Giữ khoảng trời phía trên vai. Phân biệt robot gạch qua mạch vữa và viên gạch lệch màu, robot xe qua cửa đỏ, kính, đèn và bánh. Đổi góc khi cánh cửa che mắt hoặc cổ tay mất sau vật thể. Mẫu này dùng robot tĩnh. Khi chuyển động phải thử khóa tay, đầu gối và chân chạm đất. Xử lý trạng thái vô hình của Echo theo kịch bản.

### Phòng giật dây · 11:32–11:45

![Bố nhìn xuống Jax, có dây, giường gỗ và đèn đầu giường](../previews/environment/room.png)

Tường ấm có vân nhẹ, giường gỗ có đệm, đèn đầu giường và thảm đỏ. Giữ lối trống để bố quỳ và đặt con xuống. Chọn góc đủ cao để Jax không che mặt bố. Kiểm tra đường dây, tóc sáng màu, các góc tường và tiếp xúc ở cả góc ngược.

## Quy trình cho mỗi bối cảnh mới

1. Chọn ảnh công trình thực tế hoặc mốc phim cùng công năng. Vẽ sơ đồ cửa, lối đi, hướng sáng, vật nhân vật chạm và hướng máy. Giữ bố cục xuyên cảnh. Dùng kích thước nhân vật để kiểm tra cửa, ghế và khoảng với tay.
2. Tra thư viện trước, rồi tìm asset miễn phí có quyền sử dụng rõ ràng. Chỉ tự dựng phần còn thiếu hoặc phần cần biến hình. Ghi nguồn và giấy phép. Ưu tiên hình dáng dễ đọc và chi tiết nhìn thấy trong khung.
3. Dựng tiền cảnh, vùng hành động, hậu cảnh. Phân biệt gỗ, vải, gạch, cỏ bằng hướng vân, tỷ lệ và độ phản sáng. Tránh cây hộp xanh ngọc lặp đều, thảm cỏ một màu, đồ đạc vô dụng, bóng oval giả hoặc độ bóng nhựa đồng loạt.
4. Dùng camera phối cảnh cho cảnh kể chuyện. Chọn tiêu cự theo bố cục. Bám hướng sáng cửa sổ, trời hoặc đèn trong cảnh, giữ bóng tiếp xúc. Tránh cháy da, tóc và vật trắng. Thử nhìn ở kích thước điện thoại.
5. Trước chuyển động, so ảnh dựng với mẫu và ghi điểm cần sửa. Ưu tiên một góc kể chuyện và thêm góc kiểm tra khi có nguy cơ che mặt, hở tường hoặc xuyên vật. Khi có tiếp xúc mới, xem cả trước, trong và sau va chạm. Chỉ render dài sau khi đã kiểm tra hình và có duyệt sản xuất. Tác vụ nặng chạy trên GitHub Actions miễn phí.

Cần tiếp tục cải thiện độ đa dạng tán cây, chi tiết sinh hoạt và vùng sáng trên da. Giữ mục tiêu kể chuyện rõ khi thêm chi tiết.

## Dùng lại trong Blender 4.3.2

- [Bộ dựng cảnh](../scripts/environment.py) dùng `build_set("kitchen")`, `build_set("yard")` hoặc `build_set("room")` một lần sau khi khởi tạo rig trên cảnh trống bằng `motion.init(False)`. Hàm này thiết lập vật liệu, ánh sáng và camera phối cảnh. Đặt vị trí máy theo từng cảnh. Hàm `sample` thêm tư thế, khung hình và các robot tĩnh riêng cho ảnh thử.
- [Danh mục nguồn](../assets/environment/manifest.json) gồm cây sồi của Kenney và bốn bản màu Poly Haven CC0. Hạt bề mặt được phối lại cho vải, tường và gạch. Tài nguyên đi cùng kho, không cần tải khi dựng.
- Chạy từ gốc nhánh. Hai lệnh đầu kiểm tra tệp và khởi tạo cảnh, ba lệnh cuối là các lựa chọn xuất từng ảnh. Chỉ cần chạy cảnh đang sửa.

```bash
python3 scripts/check.py
bash run environment --check
bash run environment kitchen
bash run environment yard
bash run environment room
```

Ảnh Cycles ít mẫu xuất vào `out/environment/`. Ba ảnh mẫu lưu trong kho đã qua Open Image Denoise, ảnh thô từ lệnh trên có thể còn hạt. Kiểm tra tự động chỉ xác nhận tài nguyên và thiết lập kỹ thuật. Bộ lệnh pilot cũ vẫn tái tạo bản thử 30 giây theo thiết lập ban đầu.
