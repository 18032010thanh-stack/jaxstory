# SICK S01: sai lệch nguồn phát hiện trước render

Run GitHub thật 53233050351, job 164850354140, native b02ca1fb… / snapshot a22d47ec…. Đây là kiểm tra native 184 pose và tia nhìn, chưa có PNG/video bản lỗi.

| ID | Lỗi thực | Khắc phục và ngăn lặp |
|---|---|---|
| SICK-S01-NATIVE-DUVET-LEGS | Nguồn F92/F240 che hai chân bằng chăn đào. Tia nhìn hiện tại k46 đếm 215/219 cell chân trái/phải; k120 79/86. Producer kiểm toàn 152 pose trên giường: 18.320/26.144 điểm chân lộ. | Tạo lớp chăn thật khớp pose, chiều cong, hỗ trợ và bề mặt. Kiểm toàn 152 pose, cả giao cắt ống tay và chăn. Bản nguồn sửa kiểm 0 điểm chân lộ; phải xác thực provider mới. |
| SICK-S01-NATIVE-CHIN-HANDS | Nguồn hai bàn tay sát dưới cằm, native tay dang hai bên. QA độc lập xác nhận khoảng ngang .4033W ở k46, .2542W ở k120. | Sửa cử chỉ tay và nhịp phản ứng đồng bộ trong toàn cảnh, giữ gối thật/tay Dad, đồng hồ, cast và clock. Kiểm current native mới rồi mới render ảnh bắt buộc. |

Trạng thái: bản provider cũ bị từ chối trước render bằng kiểm tra nguồn; job kết thúc failure hữu ý, không sinh ảnh. Bản sửa source code đã rehearsal; chưa duyệt provider/picture.
