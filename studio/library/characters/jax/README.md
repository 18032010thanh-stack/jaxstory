# Jax · Nội suy chuyển động V1

[Thư viện](../../README.md) · [Mẫu gốc](../../../../jax_donut/A/avatars_classic/jax/) · [Mã chuyển động](motion.py) · [Dựng cảnh](../../../ben-may-film/retake.py)

Jax dùng mã vai `j`, giữ tóc, trang phục và mặt V1. Các giá trị liên tục dùng đường cong tăng tốc rồi giảm tốc của [beat.track](../../../../jax_donut/shorts/beat.py). Nét mặt đổi theo mốc. Khi dựng, [star](../../../../jax_donut/score_action.py) cộng nhịp thở, bước chân và chớp mắt. Chưa nội suy hình dáng mắt, miệng giữa hai nét mặt.

## Động tác đã dùng trong phim

Khung cục bộ bắt đầu từ 0, tính ở 30 khung hình/giây. Cột cuối mở ảnh đầu, giữa và cuối từng cú máy trong bản thử.

| Mẫu | Khung | Điều khiển | Cảnh |
|---|---:|---|---|
| `pen` | 0–108 | Tiến tới, giảm bước, nâng bút và nhìn sang bên | [18](../../../ben-may-film/qa-v2/c18.jpg) |
| `noodles` | 0–123 | Ngẩng đầu rồi quay sang khi đổi món | [21](../../../ben-may-film/qa-v2/c21.jpg) |
| `cup_offsets` | 0–59 | Chỉnh góc vai phải lúc hạ ly theo mốc của động tác uống | [25](../../../ben-may-film/qa-v2/c25.jpg) |
| `essay` | 0–98 | Cúi nhìn bài rồi ngẩng lên. Trả về `None` ở khung 16–69 khi chuyển sang cảnh chèn | [29](../../../ben-may-film/qa-v2/c29.jpg) |
| `fish` | 0–107 | Quay đầu nhìn lên, đổi sang nét mặt vui | [45](../../../ben-may-film/qa-v2/c45.jpg) |
| `turn` | 0–119 | Đầu quay trước thân, hai tay giơ lên rồi cúi đầu | [52](../../../ben-may-film/qa-v2/c52.jpg) |

## Dùng lại

Từ gốc kho, chạy đoạn sau để lấy giá trị giữa hai mốc. Góc quay theo cung ngắn. Với hành động độc lập, tạo bộ mốc riêng cho từng cú máy.

```python
from studio.library.characters.jax.motion import interpolate, sample

look = interpolate(5, [(0, -20), (10, 30)], angle=True)
pose = sample("turn", 99)
```

Khi dựng với `score_action.star`, truyền `**pose` cùng các tham số còn thiếu. Ví dụ với đoạn quay lại, gọi `star("jax", 1.17, 5.1, t=n/30, u=n/120, **sample("turn", n))`. Đặt vị trí và đạo cụ theo cảnh. Kiểm tra bàn tay khi thay đạo cụ. Riêng `cup_offsets(beat)` trả về hai góc cộng thêm. Dùng mốc `beat` từ hàm `drink` trong mã dựng V2.

## Kiểm tra

- `python -B -m unittest studio.library.characters.jax.test_motion` kiểm tra dữ liệu nhân vật, giới hạn từng động tác, góc quay, nét mặt và chuyển động vai.
- `python -B -m studio.library.demos.jax Ben-May-52-V2-FullHD-Silent.mp4 Jax-Noi-Suy.html` tạo trang xem ngoại tuyến từ [tệp phim đã phát hành](https://github.com/18032010thanh-stack/jaxstory/releases/download/ben-may-52-v2-fullhd-silent/Ben-May-52-V2-FullHD-Silent.mp4). Cần Python 3.11 trở lên và FFmpeg.
- Đối chiếu 620 mốc cục bộ với công thức trước khi chuyển vào thư viện. Các giá trị khớp, gồm cả 54 khung chèn không gọi Jax ở cảnh 29.
- [Lượt kiểm tra trước](https://github.com/18032010thanh-stack/jaxstory/actions/runs/52341576205) và [sau khi tách mã](https://github.com/18032010thanh-stack/jaxstory/actions/runs/52354363293) có 183 ảnh mẫu. 176 ảnh trùng từng điểm ảnh. 7 ảnh ở cảnh 10, 13 và 29 lệch tối đa 5 trên 255 ở một kênh màu. Ảnh khác ở cảnh 29 là cảnh má viết bài. Phim Full HD đã phát hành được giữ nguyên.
