# Môi trường JAX Shorts Việt

Áp dụng cho In This Town × Kreelux trong quy trình 5 bước. Đọc cùng AGENTS.md. Các tiêu chí dưới đây dùng để duyệt mỹ thuật. Một lần chạy thành công chỉ xác nhận các phép thử ghi trong báo cáo.

## 1. Chọn tài nguyên trước khi dựng

- Liệt kê những gì máy quay thấy theo lớp gần, giữa và xa. Ưu tiên món tương tác, vật gần ống kính và đồ giúp nhận ra địa điểm. Chọn từ bảng ảnh so sánh ở cỡ điện thoại trước khi dựng thủ công. Ghi lý do khi dùng hình khối tự tạo.
- Tìm module miễn phí trong Roblox Creator Store khi phạm vi sử dụng cho phép, Poly Haven CC0, Sketchfab CC BY hoặc CC0 và Kenney CC0. Không dùng NC, tài nguyên không rõ quyền hoặc đưa model giới hạn trong Roblox sang engine ngoài khi chưa có quyền.
- Nếu nhập vào Studio, loại script, công cụ, âm thanh, prompt, remote và sự kiện thực thi. Neo các phần vào cảnh. Giữ bản sạch để dùng lại. Với JAX chỉ nạp hình học và vật liệu đã kiểm tra.
- Lưu nguồn, tác giả, giấy phép, liên kết, điều chỉnh và tên tệp trong CREDITS.md. Khóa phiên bản tải. Giữ khóa API ngoài Git và nhật ký. Phân biệt bản đồ màu với normal, roughness, metallic và AO đã thực sự nối vào shader.

## 2. Dựng kiến trúc và nội thất

- Mỗi loại địa điểm có hàm dựng lại được. Tách khối chắn camera, sàn, đạo cụ và người. Dùng điểm đặt có tên cho cửa, ghế, quầy, bàn, giường. Giữ vị trí cố định giữa các góc của cùng cảnh.
- Giữ phong cách game low-poly. Tạo chiều sâu từ mái, gờ cửa, hiên, khung kính, vật liệu và bóng tiếp xúc. Dùng lại cây bằng instance hoặc mesh chung, lá góc cạnh, cấm tán cầu tại Bến Mây.
- Mở phía đặt camera, kéo dài sàn ra trước, chặn lối lọt qua cửa sổ. Dùng vải, gỗ, vữa đúng bề mặt. Đặt vật ở nơi sử dụng và kiểm tra chân đỡ. Vật được cầm hoặc chạm phải có hình học 3D.
- Chụp 3–4 góc từng địa điểm trước khi khóa máy. Xem thử 5–10 ảnh khi thay đổi lớn về mỹ thuật, xin duyệt trước khi áp dụng hàng loạt. Lưu commit để quay lại.

## 3. Ánh sáng theo nơi và thời điểm

| Hoàn cảnh | Dấu hiệu cần thấy |
|---|---|
| Phố ngày | Mây, nắng cao, bóng rõ, khoảng xa dịu dần |
| Nhà ban ngày | Ánh sáng qua cửa sổ, bóng đồ vật, đèn thật trong phòng |
| Phòng ấm | Đèn chiếu tại chỗ, sắc da dễ đọc, vân vật liệu không cháy sáng |
| Chạng vạng và đêm | Giảm sáng trời, kính xanh tối, nguồn từ đèn và cửa sổ, bù sáng nhẹ gần mặt |
| Phòng lạnh | Ánh sáng lạnh nhưng mắt và biểu cảm vẫn rõ |

Khóa bảng màu và hướng sáng theo địa điểm. Chỉ đổi khi câu chuyện yêu cầu. Không làm mờ để giấu lỗi. Kiểm tra cả vùng tối và bề mặt bóng ở cỡ điện thoại.

## 4. Đời sống và đạo cụ

Ghi ai có lý do ở đây, làm gì và đứng lớp nào. Quán có khách, người phục vụ, đồ ăn và dụng cụ. Lớp có người học, đề, phấn. Phố có người đi bộ và xe phù hợp. Giữ đường diễn chính thông thoáng. Với ảnh tĩnh, chọn tư thế đang làm việc. Cho phép khung trống để kiểm tra riêng bối cảnh hoặc vì chủ đích truyện. Khi làm video mới kiểm tra đường đi, phản ứng so le, nhịp hài và hoạt động nền. Mốc 40–60% thời lượng có hai người trở lên là tham khảo, không suy ra từ số ảnh thử.

## 5. Camera và tiếp xúc

Dò xuống mặt sàn tại vị trí chân bằng tia, phân biệt đường, vỉa hè và bậc. Dò từ camera tới mặt ở từng khóa, kiểm tra va chạm với tường, mái hiên, lá, biển và đạo cụ. Nếu vướng, bố trí lại hoặc ẩn riêng theo cú máy. Giữ trục nhìn, khung đôi khi trao đồ, cận phản ứng và toàn cảnh định vị. Xem cả mép trên, dưới và hai bên. Ghi riêng ảnh cố ý chỉ thấy đạo cụ.

## 6. Kiểm định và bàn giao

1. Dùng dữ liệu tập thật. Tách điểm đổi máy trong cùng cảnh. Mỗi khoảng [a,b) chọn a, (a+b)//2, b−1. Nếu ngắn dưới ba khung, báo riêng. Kiểm tra hai bên điểm cắt và các khóa diễn xuất.
2. Chạy bản thử nhỏ trên GitHub Actions miễn phí. Ghép 6–8 hàng mỗi bảng, mỗi hàng cùng một cú máy. Đọc summary, kiểm tra từng ảnh và ghi mã ảnh có vấn đề.
3. Ghi trạng thái từng mục là đạt, cần sửa, chưa kiểm tra hoặc không áp dụng kèm lý do. Cảnh báo máy cần người xem. Không tự cho đạt khi thiếu phép đo. Sửa tại nguồn, thử lại góc bị ảnh hưởng và hai phía điểm cắt. Thay đổi dùng chung phải kiểm tra lại mọi nơi sử dụng.
4. Ảnh tĩnh dừng tại đây. Khi làm phim, kiểm tra thêm chuyển động giữa các mốc, tay chân, đồng bộ và bản cuối ở bước 5.

[Bản triển khai kiểm tra Điểm đổi tiền](https://github.com/18032010thanh-stack/jaxstory/tree/viet/ben-may-v1-decor/jax_donut) dùng locks3 và V1 riêng cho bộ ảnh đã duyệt. Các tập mới cần thay dữ liệu tập và hàm dựng tương ứng.

## Bắt buộc so sánh asset trước khi dựng

1. Tìm mẫu miễn phí theo loại và công dụng. Xem ít nhất hai ảnh ứng viên khác nhau. Kiểm tra giấy phép thương mại, chất liệu, hướng, tỉ lệ và khả năng che nhân vật. Ghi riêng từng loại vào `jax_donut/assets.json` trước khi dựng. [Ví dụ 33 mẫu](https://github.com/18032010thanh-stack/jaxstory/blob/viet/ben-may-assets/jax_donut/assets.json).
2. Ghi từ khóa, tác giả, URL mẫu và ảnh xem trước, giấy phép, lý do chọn, đường dẫn model và mã kiểm tra. Mẫu CC BY 4.0 cần nguồn trong CREDITS.md. Tệp tải có manifest phải được kiểm tra lần nữa sau khi tải.
3. Khi không tìm được mẫu phù hợp, ghi `choice` là `custom` và lý do loại từng mẫu vào `rejections`. Ghi đường dẫn `builder`, tên phạm vi `scope` và `fingerprint` theo thông báo kiểm tra. Giữ bằng chứng tìm kiếm trong lịch sử Git trước khi triển khai. Không thêm thủ công ngoại lệ vào legacy_builders.json.
4. Chạy `python -B check_builders.py` trong jax_donut trước khi render. Kiểm tra so với mốc cũ cho các tệp GLB, GLTF, FBX, OBJ và lệnh tạo hình cơ bản được nhận diện trong Python. Mẫu mới hoặc lệnh tạo khối mới, sửa đổi, thiếu đối chiếu sẽ dừng workflow. Khi thêm lớp tạo hình mới, đăng ký hàm trong check_builders.py. Các lệnh sẵn có ở mốc cũ được giữ để không buộc dựng lại toàn bộ thư viện.
5. Bộ kiểm tra xác minh dữ liệu, không thể xác nhận thay người dùng rằng ảnh đã được xem hay giấy phép trên trang nguồn còn hiệu lực. Trước khi giao, xem ảnh mẫu trong engine, các góc xuất hiện trên phim và ảnh trước–sau. Không tự động duyệt mỹ thuật.
