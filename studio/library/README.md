# Thư viện JAX Studio · Bến Mây

## Nhân vật

| Vai | Mã | Dữ liệu và chuyển động |
|---|---|---|
| [Jax](characters/jax/README.md) | j | [Mẫu gốc](../../jax_donut/A/avatars_classic/jax/) · [Nội suy V1](characters/jax/motion.py) |
| Ben | k | [Mẫu](characters/ben/) |
| Cô Rosa | m | [Mẫu](../../jax_donut/A/avatars_classic/rosa/) |
| Ba | d | [Mẫu](../../jax_donut/A/avatars_classic/dad/) |
| Má | a | [Mẫu](../../jax_donut/A/avatars_classic/mom/) |
| Remy | b | [Mẫu](../../jax_donut/A/avatars_classic/remy/) |
| Theo | n | [Mẫu](characters/theo/) |

Dùng [cast_profile.py](../../jax_donut/cast_profile.py) để tra mã vai và kiểm tra tệp gốc. Chạy `python -B jax_donut/cast_profile.py jax` từ gốc kho khi chỉ cần Jax. Các tệp nhân vật nằm ở vị trí mà mã dựng đọc trực tiếp.

## Chọn bộ chuyển động

- **Bến Mây** dùng [Jax V1](characters/jax/README.md) cùng 11 nét mặt có sẵn. Mẫu động tác này được gọi trong [mã dựng V2](../ben-may-film/retake.py).
- **Shorts R6** có [đường nội suy và ghép tư thế](../../jax_donut/shorts/r6.py), [lệnh diễn xuất](../../jax_donut/shorts/director.py) và [bài Jax ngã, ba đỡ](../../jax_donut/shorts/r6_take.py). Xem [quy trình](../../PIPELINE.md) khi làm tập dùng bộ mặt HD.

## Bản đã dựng

[Tới liền!](../toi-lien/README.md) · [Kịch bản theo vai](../toi-lien/Kich-ban.md) · [Phụ đề](../toi-lien/Toi-lien.srt)

### Điểm đổi tiền

[52 ảnh](../ben-may-52/README.md) · [14 cảnh thử V2](../ben-may-film/qa-v2/README.md) · [Phim V2 Full HD không tiếng](../ben-may-film/qa-fullhd/README.md) · [Nguồn tài nguyên](../../CREDITS.md)
