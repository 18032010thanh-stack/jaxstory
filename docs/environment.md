# Phong cách môi trường JAX Storytime

Giữ hình khối và biểu cảm Roblox của nhân vật. Dựng không gian có tỷ lệ, công năng và chiều sâu như một nơi có người sống. Khi nhìn một khung hình tắt tiếng, người xem cần nhận ra nhân vật đang ở đâu, nhìn gì và sắp tương tác với vật nào.

## Nhà gia đình · V2 đã duyệt

Áp dụng cho các tập sau. Dùng [nhà đủ nội thất](../en04/JAX-Family-Home.blend) để lấy cảnh và bản Balanced cho EN04. Hai ảnh dưới là ảnh duyệt trực tiếp từ lần thử V2. Các ảnh so màu trước đó chỉ lưu lịch sử.

### Thiết lập trong Blender 4.3.2

- Dùng [lighting.py](../en04/lighting.py). Các file đã đóng gói có sẵn V2. Khi tạo lại nhà từ nguồn, lệnh `bash run home` gọi thiết lập này một lần. Giữ nguyên máy, phơi sáng và vị trí nội thất.
- Sau khi nạp bố V4 và trước khi xuất mỗi cú máy, gọi `lighting.set_room(scene, False)` cho phòng khách hoặc `lighting.set_room(scene, True)` cho bếp. Xem cách dùng trong [framing.py](../en04/framing.py). Mỗi lần đổi phòng sẽ đọc lại màu đèn gốc. Không cộng dồn màu khi đổi cảnh. File nhà mở ở chế độ bếp, nhân vật được nạp riêng.
- Tường phòng khách #FFEFD8, bếp #FFE6B4, trần #FAF8F5, mặt đảo #D1B494. Vật liệu tường, trần và tủ bếp không tự phát sáng. Dùng ba nguồn sáng hắt trần 430, 360 và 465 W. Công suất đèn có sẵn nhân 0,88 bên phòng khách và 0,77 bên bếp.
- Màu thân bố V4 trong không gian RGB tuyến tính là (0,224 / 0,061 / 0,015) ở phòng khách và (0,145 / 0,035 / 0,009) ở bếp. Khi quay bếp, nhân màu đèn phía bếp theo từng kênh với (1,05 / 1,015 / 0,79). Các phòng phía sau dùng cùng bảng màu, tận dụng đèn riêng theo công năng.

### Mốc hình

| Cảnh hai bố con | Cảnh nhóm ở bếp |
|---|---|
| ![Bố nghe Jax nói](../en04/review/Conspiracy.jpg) | ![Khay bánh nằm giữa hai người](../en04/review/Lookout.jpg) |

Mốc đối chiếu là video *How my DAD met my mom* do chủ dự án cung cấp. Các tiêu cự sau là lựa chọn thử trong Blender cho JAX, không phải dữ liệu ống kính của phim gốc.

- **00:05,8–00:08,8.** Tường trắng ngà, trần trắng có viền sáng, sàn gỗ ấm và khung cửa trắng. Cận bố trước, sau đó mở ra để thấy người bên cạnh và khoảng cửa mẹ xuất hiện. Trong cảnh thử riêng, máy Conspiracy 18,4 mm cho bố cao bên phải, Jax thấp bên trái, mắt hai người hướng vào nhau. Đặt mặt gần vùng giữa, tránh phần rìa gây méo.
- **00:09,8–00:11,8.** Bếp ít chi tiết, tường kem, tủ xanh nhạt. Mặt bàn ở thấp, chủ thể lớn, hậu cảnh sáng. Chuyển từ cả nhóm sang cận khi mặt bố đổi sắc. Trong cảnh thử riêng, dùng Lookout 28 mm cho quan hệ hai người và khay bánh, Reaction 38 mm cho nhịp khựng của bố. Máy cao Security dành cho đoạn bằng chứng. Không lấy máy xem mặt bằng để kể cả cảnh.
- Giữ tường, trần và mặt người sáng kể cả khi lời kể nói tới buổi tối. Gợi giờ qua màu cửa sổ, âm thanh và một lần đổi đèn. Tránh trần gỗ nâu và gạch tối sau tóc đen. Cho vật cần nhìn tách khỏi nền bằng màu, vị trí và hướng mắt.
- Mỗi góc chỉ cần một điểm thu hút chính. Xem khung có nhân vật ở kích thước điện thoại. Dừng khi đọc được động tác, ánh mắt và nhịp gây cười. [Cách lược bỏ hành động phụ](storytelling.md#dựng-hành-động-hài).

## Khi chủ dự án chỉ yêu cầu đổi màu

Lấy đúng file Blender đã chọn làm đầu vào. Đổi vật liệu của các bề mặt cần chỉnh. Giữ nguyên tường, cửa, nan trần, sàn, đồ đạc, đạo cụ, vị trí đèn và thiết lập máy. Luôn xuất hình từ chính máy cũ để xem thay đổi. Thử vị trí máy khác hay thêm diễn viên trong cảnh xem thử độc lập. [Ví dụ đối chiếu V1, chỉ dùng để tham khảo góc máy](../en04/review/v1/Compare.jpg).

## Nhà gia đình · phiên bản cho từng tập

- Xem [bản EN04](../en04/README.md). Giữ một nhà gốc để lưu tọa độ. Tách bản quay theo kịch bản. Chỉ dùng phòng xuất hiện trong phim, giữ lối diễn thông và ưu tiên khoảng trống trước sofa. Dùng bản nội thất vừa làm mặc định. Xếp vật phụ theo cụm ở rìa khung, chẳng hạn kệ sách và đèn cạnh ghế, hoặc máy pha cà phê và cốc cạnh tường. Giữ khu vực diễn thoáng. Không đặt hạn mức 3–4 món cho cả phòng. Khi khung quá trống, khôi phục đồ có sẵn đúng tọa độ thay vì dựng lại nhà. Bếp chỉ đưa vào khi có hành động ở bếp.
- Nội thất nhỏ và đạo cụ nhỏ phải lấy từ asset trên mạng có nguồn, quyền dùng và bản lưu kiểm chứng. Tái sử dụng bản đã tải. Không tự vẽ hay dựng thay nếu thiếu. Loại vật thừa ra khỏi bản quay để không còn vật cản ẩn. Khi cần khôi phục, lấy đúng vật và tọa độ từ bản gốc.
- Xem tiếp xúc từ góc khán giả khi nó quyết định tình huống. Bỏ qua xuyên hình thoáng qua hoặc ngoài khung. Chỉ kiểm tra góc bổ sung khi cảnh chính khó đọc.

## Ba cảnh lưu của Bố bị giật dây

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

1. Tham khảo công trình thật hoặc mốc phim cùng công năng. Chọn bố cục theo người diễn và hành động chính. Chỉ đo chỗ đi qua khi kích thước là một phần của tình huống.
2. Tra thư viện trước, rồi tìm asset miễn phí có quyền sử dụng rõ ràng. Có thể tự dựng kiến trúc lớn theo mẫu thực tế. Với đồ nhỏ áp dụng quy tắc nguồn ở trên. Ghi nguồn và giấy phép. Ưu tiên hình dáng dễ đọc và chi tiết nhìn thấy trong khung.
3. Dựng tiền cảnh, vùng hành động, hậu cảnh. Phân biệt gỗ, vải, gạch, cỏ bằng hướng vân, tỷ lệ và độ phản sáng. Tránh cây hộp xanh ngọc lặp đều, thảm cỏ một màu, đồ đạc vô dụng, bóng oval giả hoặc độ bóng nhựa đồng loạt.
4. Dùng camera phối cảnh cho cảnh kể chuyện. Chọn tiêu cự theo bố cục. Bám hướng sáng cửa sổ, trời hoặc đèn trong cảnh, giữ bóng tiếp xúc. Tránh cháy da, tóc và vật trắng. Thử nhìn ở kích thước điện thoại.
5. Dùng một ảnh có diễn viên để đánh giá hướng mắt và bố cục. Nếu hình đã rõ, chuyển qua nhịp diễn. Chỉ render dài khi đã duyệt sản xuất. Tác vụ nặng chạy trên GitHub Actions miễn phí.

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

Đọc VISUAL_REVIEW/SKILL.md từ gốc kho trước khi dựng. Chạy cổng preview trước ảnh chốt, render trước phim dài và deliver sau khi xem bản ghép. Lưu lỗi mới cùng ảnh minh họa.

### Bố áo ba lỗ và đèn hắt

[Trước và sau ở hai phòng](../VISUAL_REVIEW/COMPARISONS/Honey-before-after.jpg) · [Ảnh gốc và biên bản](../VISUAL_REVIEW/REVIEW_HISTORY.json)

Trong cảnh thử riêng, bố áo ba lỗ dùng Honey. Không gán màu Cocoa của bản cũ cho Honey vì đầu, tay và thân cùng dùng vật liệu này. Đèn hắt hướng lên ở z = 6,15 cắt ngang áo và cánh tay. Với chế độ tank trong framing.py, giữ nguyên vị trí, màu và công suất đèn, dùng Light Linking để đèn hắt chỉ chiếu trực tiếp lên nhà. Ánh sáng phản xạ vẫn tới nhân vật. Khi nạp dàn vai mới, kiểm tra bộ nhận sáng không chứa diễn viên.

Ảnh thử ở máy Conspiracy cũ bị cắt đỉnh tóc. Bản Conspiracy-Lift chỉ nâng điểm ngắm máy tạm 0,78 đơn vị để thử. Không đổi máy trong nhà gốc. Góc Lookout dùng nguyên thiết lập. Khi dùng nhân vật này ở cảnh khác cần đối chiếu lại.
