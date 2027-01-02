# Kinh nghiệm sản xuất Red Head

Tổng hợp từ video nguồn người dùng cung cấp, bản đã giao, mã và nhật ký GitHub. Cảnh nguồn được đối chiếu bằng các mốc hình đại diện và bản đồ cảnh đã lưu. Trạng thái bên dưới phân biệt bài học, kiểm tra kỹ thuật và phê duyệt hình ảnh. [Nguồn và commit](SOURCES.json)

## Cách làm nội dung nguyên bản

| Tập tham chiếu | Điều rút ra | Áp dụng vào tập mới |
| --- | --- | --- |
| **SLIPPER** · EP01, 46 giây, đã giao de-CH | Đạo cụ ở giữa chuyện phải thấy ngay. Chạm dép có hậu quả, sau đó nhân vật nhận ra mình mắc kẹt. Giữ cùng rig và vai qua các trạng thái. | Tạo đạo cụ độc lập và hậu quả mới. Cho thấy tay, vật và phản ứng theo thứ tự. Không dùng lại luật biến hình, bố cục hay thoại của tập này làm cảnh mới. |
| **PICK DAD** · 37,8 giây, đã giao de-CH | Một bố cục rõ làm nổi sự khác nhau giữa các ứng viên. Nhịp đưa đạo cụ và phản ứng nói lên cú đùa. Một cú cắt rõ có thể đổi không gian ngay lập tức. | Có thể dùng bố cục lặp với một biến đổi có lý do. Giữ phản ứng nhìn rõ và đánh dấu cú cắt trong kiểm tra chuyển động. |
| **TEACHER 39** · đã giao de-CH | Đèn mic bàn tắt trong khi mic áo vẫn bật là thông tin kể chuyện. Một khung cận chỉ hữu ích nếu vật cần thấy không bị chữ, tay hoặc màu tối che mất. | Chọn một dấu hiệu thấy được để người xem tự suy ra điều nhân vật chưa biết. Dùng góc khác nếu góc cũ che hành động. Chỉnh độ sáng bằng hình đã render trong bối cảnh Roblox 3D. |
| **VOICE cảnh 1** · preview kỹ thuật | Có thể dựng cabin, cockpit và ngoại thất theo vai trò trong câu chuyện, dùng một asset máy bay có giấy phép. Workflow tách kiểm scene và render 540p. | Asset bên ngoài chỉ dùng khi thực sự giúp cảnh, có nguồn và giấy phép. Ưu tiên tự dựng hình đơn giản và lấy đúng rig đã có. Lượt GitHub VOICE chưa chứng minh hình đã được duyệt. |

Một Short Redhead nên trả lời được bốn câu khi xem tắt tiếng. Nhân vật muốn gì? Bạn nhìn vào đâu? Hành động nào tạo ra hậu quả? Vì sao biểu cảm hoặc phản ứng cuối gây cười? Cách kể có thể học lại. Câu chuyện, vật thể, thoại, chuyển động cụ thể và cú chốt phải do tập mới tự xây.

## Lỗi và cách chặn

| Nhóm lỗi đã xảy ra | Chặn trước render | Kiểm lại trên video thật |
| --- | --- | --- |
| **Cắt nội dung, đổi vai, batch audio trước hình** | Kế hoạch có đủ khoảng khung, vai và bốn trường cause/action/reaction/mute_read. Làm đúng cảnh đang mở; giữ nhịp tác giả phê duyệt và không tự cộng thời lượng. | Xem nguyên cảnh tắt tiếng, so từng nhịp đã ghi. |
| **Mất tóc hoặc đổi nhầm trang phục** | Ghim rig, tóc, mặt và vật liệu theo actor. Ở PICK DAD, lỗi xuất hiện khi đổi mesh đầu ở ordinal 315 và 496. Native phải kiểm đúng biến thể đầu trên cảnh liên quan. | Xem cận các lần đổi mặt và kiểm màu da, tóc, áo sau đóng gói. Hói có chủ đích như hiệu trưởng giữ nguyên. |
| **Chân trượt, khớp xoắn, người lơ lửng hoặc dáng đi dị dạng do chép frame** | Action R6 chỉ là nền. Chỉnh IK/chuyển trọng lượng, kiểm chân trụ hai bên trong hệ tọa độ mặt đỡ, độ dài chi và thứ tự trụ/vung. Kiểm bản thật đã mở lại. Cảnh 5 PICK DAD từng bị chặn ở nguồn 1218–1226. | Nhìn tốc độ thật để thấy chân có bước, trọng lượng đổi đúng và người không trôi. |
| **Cắt góc bị tính thành teleport** | Đánh dấu biên cắt đúng frame. Chỉ ngắt phép so sánh xuyên biên đã khai báo. PICK DAD khung 1688 là ví dụ. | Kiểm hai phía cắt và sự rõ ràng của không gian. |
| **Tay hụt, xuyên vật hoặc nhân vật ngồi lơ lửng** | Dùng điểm tiếp xúc gắn với mặt thật, đo khoảng cách đúng cặp. Kiểm va chạm mesh/BVH của Family nếu có vật cản. Khi ngồi, kiểm đùi và mặt ghế/bảng trong phạm vi đỡ thật. Một ngón chân thấp không chứng minh có chỗ tựa. | Xem bàn tay, đạo cụ, mặt đỡ và phần chạm trong cùng chuyển động. |
| **Camera cắt mất đồ, che mắt, sai góc hoặc cảnh 3D ngả realistic** | Kiểm cam, điểm mục tiêu, khuôn hình quanh cú cắt. Ghim style Roblox 3D và ánh sáng theo bối cảnh. | Xem cả cảnh, nhiều khung lân cận ở đoạn có hạt hoặc bóng chớp. So tối/sáng và độ đọc ở điện thoại. |
| **Chữ lật, bản sai ngôn ngữ** | Ghim de-CH trước sinh thoại và SRT, dùng ss. Nếu đề bài yêu cầu lật ngang, lật đúng một lần. Chữ 3D chuẩn bị để đọc xuôi sau lật, phụ đề đặt sau lật. | Xem chữ trên bản đã ghép, không dựa vào dữ liệu font hoặc khung trước lật. |
| **Thoại Đức nhỏ, nền trộn lẫn lời gốc** | Đo thoại riêng theo cửa sổ câu nói, đúng cấp độ và không clip. Dùng nguồn có quyền, chỉ tuyên bố tách sạch khi kiểm chứng được. Có thể ghép tiếng lại với hình đã duyệt khi không đổi hình. | Nghe thoại và hiệu ứng ở chỗ quan trọng. Ghi rõ nếu còn lời nguồn hoặc giảm chất lượng hiệu ứng. |
| **Renderer sai đầu vào, job trùng, file ngoài hash** | Ghim donor, Blender, scene và tài nguyên. Kiểm đường dẫn, packed data và nội dung đã tải trước bước nặng. Không gán nhầm artifact từ attempt cũ. Render lại đúng phạm vi. | Verify file tải được, SHA, frame count, fps, kích thước, phát được từ đầu tới cuối. |
| **Chờ GitHub, nhầm output lịch sử thành kết quả mới** | Một lượt kiểm theo run/job thật. Tái dùng đúng phần qua chứng cứ. Nếu chỉ đang chờ runner thì gửi link, không chạy thêm để báo có tiến độ. | Trạng thái phải ghi rõ draft, QA kỹ thuật đạt, preview đã render, đã duyệt độc lập hoặc đã giao. |

Xem PIPE-001 đến PIPE-015 trong [nhật ký Jax Family](https://github.com/18032010thanh-stack/jaxstory/blob/316ff3dc3e271ff29bf9cb7bb278178486d98b86/family-production/qa/PROCESS_FAILURE_LOG.md) và [log lỗi cảnh cũ](https://github.com/18032010thanh-stack/jaxstory/blob/work/jax-family-scene-20270101/jax-family-scene-runner/logs/ERROR_LOG.md). [Lượt GitHub giao SLIPPER và PICK DAD đã sửa](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53101208298). [Lượt VOICE 540p](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53116905631).

## Công thức báo lỗi

Lưu ở ledger của tập. Ghi cảnh và khoảng khung, actor hoặc vật, bằng chứng hiện tại, lỗi do ý đồ/dữ liệu/dựng/render/bàn giao, bản sửa, phần kiểm lại và người duyệt. Giữ lịch sử bản bị loại. Nếu một lỗi có dấu hiệu sớm đáng tin, đưa đúng phép kiểm đó về preflight. Nếu cần mắt hoặc tai, giữ ví dụ và tiêu chí ở bước duyệt hình hoặc nghe.
