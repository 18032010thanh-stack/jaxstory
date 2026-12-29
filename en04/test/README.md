# EN04 · We Tried to Steal One Cookie From Mom

[Phim thử](review/EN04.mp4) · [Kịch bản](../script.md) · [Nhịp từng vai](plan.json)

Bản dựng thử 40 giây trên nhà Balanced V2. Hình 640 × 360, 12 fps, 480 khung được tính riêng trong Blender. Kênh tiếng Anh dùng lại giọng đọc thử của Jax và mẹ trong pilot. Mẹ nói ngoài khung. Chọn phụ đề English trong trình phát nếu cần.

## Diễn xuất

- Jax dẫn mắt từ bố xuống khay. Dùng điều khiển đồng tử của pilot, cánh tay dừng bên mép khay. Chuyển hướng nhìn trước khi xoay cả người. Mẫu HM011, HM016, HM232.
- Bố dùng Dad-Tank-V2 và các mặt Misc của Face V2. Bố liếc bánh, nuốt, rồi khựng khi nghe “For the dog”. Mẫu HM010, HM015, HM027. Cú cuối gập tay xin ăn theo biến thể HM021.
- Lúc 15,3 giây, máy hạ khỏi miệng bố. Khi xem lại ở 29,3 giây, máy cao cho thấy bố sủa và Jax quay đi. Cắt từ tay phải ở ô 11 sang miệng bố trước tiếng giòn. Hai đoạn dùng chung tư thế theo thời gian và âm thanh trong dialogue.py.
- Biscuit dùng mẫu tĩnh Kenney hiện có. Cắt từ sàn sang đệm ở câu “Biscuit, up”. Chờ rig có chuyển động để diễn riêng mắt, tai và hai chân trước.
- Dùng hai thời điểm của cùng một cú máy mới để xem hành động và phản ứng. Ở cú 05, bố nhìn xuống rồi ngả đầu. Ở cú 11, Jax đổi hướng nhìn trước khi bố hiểu câu cuối của mẹ.
- Trong [acting.py](acting.py), chuyển động mắt của bố dùng họa tiết Misc 1, 14, 16, 20 và 102. Các mặt đặc biệt khác giữ hình vẽ sẵn. Các mốc liếc, chớp, nghiêng đầu và dồn trọng lượng nằm trong [stage04.py](stage04.py). Khẩu hình của Jax theo biên độ tiếng ở các câu nói trong cảnh, đóng khi chuyển sang lời dẫn.

## Tái lập

Trên nhánh studio/jax-storytime, workflow en04-test.yml nhận thay đổi ở request.txt. Dòng đầu là voices, preview hoặc render. Dòng sau có thể ghi số lượt. Dùng thông điệp commit chứa `[en04-voice]` để tạo WAV và SRT, `[en04-film]` để thử ảnh, `[en04-film] [full]` để xuất phim sau khi đã xem ảnh và lưu bằng chứng. Lấy thư mục kết quả từ nhánh studio/en04-results- theo mã run. Thử ảnh và xuất phim đều kiểm tra kế hoạch diễn xuất và hình ảnh trước khi nạp Blender.

cues.wav chứa hai tiếng sủa tạo bằng Sound. Dùng lại hiệu ứng có sẵn từ pilot/foley và ghép tiếng giòn ở hai mốc cách nhau 14 giây. Giọng thử Kokoro dùng am_fenrir cho Jax và af_heart cho mẹ.

[Ảnh duyệt](../../VISUAL_REVIEW/COMPARISONS/EN04-reactions) · [GitHub Actions](https://github.com/18032010thanh-stack/jaxstory/actions/runs/52633040937)
