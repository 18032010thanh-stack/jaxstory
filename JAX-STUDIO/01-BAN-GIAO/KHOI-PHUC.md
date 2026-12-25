# Khôi phục và làm việc tiếp

## Có mạng

Dùng bản mới trên GitHub nếu chủ dự án muốn tiếp tục từ phiên bản mới nhất. Chạy trong thư mục trống. Không nhập khóa riêng vào chat.

```sh
git clone --branch studio/jax-series https://github.com/18032010thanh-stack/jaxstory.git jax-work
git -C jax-work rev-parse HEAD
git -C jax-work status -sb
```

So sánh HEAD với e0a05047a08c63f98bb0e967a557cb9f5d536f6d. Nếu khác, kiểm tra thay đổi và chỉ thị chủ dự án trước khi dùng bản lưu.

## Mất mạng hoặc cần đúng phiên bản lưu

Cài Git, giải nén, mở terminal ở thư mục JAX-STUDIO chứa 00-START.md. Dùng thư mục đích mới.

```sh
git clone --branch studio/jax-series ./04-LICH-SU/JAX-STUDIO.bundle jax-restored
git -C jax-restored rev-parse HEAD
git -C jax-restored rev-parse origin/main
git -C jax-restored fsck --full
git -C jax-restored status -sb
```

Hai SHA theo thứ tự là `e0a05047a08c63f98bb0e967a557cb9f5d536f6d` và `abc8858a8b07549bd776fa5288bf66007d35a7aa`. Thư mục jax-restored chứa cả lịch sử. Bản clone này trỏ origin tới tệp bundle cục bộ. Sau khi có mạng và được phép đồng bộ, giữ lại nguồn lưu và thêm GitHub bằng lệnh dưới đây. Việc lấy thông tin nhánh không tự ghi đè bản làm việc.

```sh
git -C jax-restored remote rename origin snapshot
git -C jax-restored remote add origin https://github.com/18032010thanh-stack/jaxstory.git
git -C jax-restored fetch origin main studio/jax-series
git -C jax-restored log --oneline --left-right HEAD...origin/studio/jax-series
```

Để xem riêng mã EP05 V1, dùng `git -C jax-restored worktree add --detach ../ep05-v1 6777ea27a8e30ed229b4ea6a0915b2edea7a84a3`. Không thay đổi tập đang làm.

## Kiểm chứng

Ngay sau khi giải nén, chạy `python VERIFY.py` hoặc `python3 VERIFY.py` ở gốc JAX-STUDIO để so từng tệp với SHA256SUMS. Có thể kiểm tra ZIP trước khi giải nén bằng PowerShell `Get-FileHash ./JAX-STUDIO-FULL-e0a0504.zip -Algorithm SHA256` hoặc `sha256sum JAX-STUDIO-FULL-e0a0504.zip` trên Linux và so với mã trên GitHub Releases.

Sau khi được phép, từ gốc bản clone, có thể chạy các lệnh đọc trạng thái và kiểm tra nhẹ dưới đây với Python 3.10+, Git và OpenSSL 3. Các bước này không xuất phim.

```sh
python studio/pipeline.py status
python studio/check_pipeline.py
python studio/catalog.py check
python studio/check_library.py
```

Cần cấp quyền GitHub cho AI qua kết nối chính thức nếu muốn AI sửa mã sau khi duyệt. Tệp studio/automation/owner.pub chỉ là khóa công khai. Cất khóa ký riêng, thông tin xác thực, tài khoản, quyền truy cập và cấu hình Secrets ngoài gói. Không đồng bộ đè bằng force push. Nếu tạo kho mới, cần cấu hình lại Actions và các địa chỉ cố định theo tên kho, kiểm tra giấy phép, quyền truy cập tài nguyên ngoài và đường dẫn tệp phim đã xuất.
