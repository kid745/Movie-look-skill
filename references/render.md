# Giao diện dựng cảnh

Cần Python 3, NumPy, OpenCV, FFmpeg/ffprobe có libx264 và Blender Cycles CPU có Open Image Denoise. Máy thử dùng Python 3.12, Blender 4.5.3 LTS, NumPy 2.6.0, OpenCV headless 5.1.0, FFmpeg 6.1.1, phông DejaVu Serif cho số La Mã. `source scripts/env.sh` mở thư viện cục bộ nếu có. Máy khác dùng môi trường Python có `numpy` và `opencv-python-headless`. Đặt `BLENDER` tới binary tương thích. Script ưu tiên Blender của chùa v2 rồi mới tìm trong PATH. `THREADS` mặc định 4. Các đường dẫn lệnh tính từ thư mục skill.

## Đầu vào Codex cần viết

- Giữ nguyên `brief` do `scripts/brief.py` tạo trong `scene.json`. Viết `prompt` thành mô tả cụ thể, đặt `hands` là boolean cho bàn tay người. Nếu sửa form, cập nhật mã và cấu hình tương ứng rồi dùng thư mục đầu ra mới.
- Viết `build.py` với hàm `build(cfg)` trong môi trường Blender. Xem [ví dụ](../templates/build.py) và [thư viện](../scripts/studio.py). Bắt đầu từ cảnh trống, dựng camera phối cảnh, thế giới, đèn, vật liệu và lưới hoàn chỉnh. Dùng seed cố định, đặt `sc.camera`, tắt compositor.
- Dùng `--still` để xuất `still.png` từ tư thế cuối. Dùng `--draft` nếu cần kiểm thử nhanh ở 360 px cạnh ngắn, 3 mẫu. Bản chuẩn 30 fps lấy cạnh ngắn khoảng 1080 px, hai cạnh chẵn đúng tỉ lệ, 16 mẫu Cycles. Tăng mẫu trong `scripts/cache.py` khi cảnh còn nhiễu. Dùng thư mục riêng cho bản nháp.

### Máy chuyển vị hoặc diễn hoạt trong Blender

Đặt `"animated": true`. Có bàn tay người thì tự bật. Trong `build.py`, tạo keyframe hoặc định nghĩa `pose(n,cfg)` để gán biến đổi tuyệt đối tại khung n, bắt đầu từ 0. Tránh cộng dồn dịch chuyển để dựng được tư thế cuối độc lập. Blender render từng khung bằng Cycles. Không cần `motion.py`. Kiểm dung lượng đĩa và [tiếp xúc](contact.md) trước khi dựng.

### Máy có tâm chiếu cố định

Áp dụng cho cảnh sản phẩm với phần tĩnh chiếm đa số và vật chuyển động không bị vật khác che. Cycles tạo một ảnh 16 bit. Bộ dựng lấy mẫu RGB 8 bit theo tiêu cự, chiếu các vật chuyển động từ không gian 3D rồi chuyển từng khung trực tiếp sang trình mã hóa. Viết `motion.py` theo [ví dụ](../templates/motion.py).

- `lens(u)` nhận tiến độ từ 0 đến 1, trả về hệ số tiêu cự và dịch tâm ngang, dọc. Phạm vi hợp lệ thỏa `zoom >= 1 + 2 * max(abs(dx), abs(dy))`. Chuyển động này không sinh thị sai.
- `draw(image, project, t, duration, cfg)` ghi tại chỗ vào ảnh RGB uint8. `project(points)` nhận các điểm XYZ thế giới, trả về XY pixel từ ma trận Blender. Thời gian tính bằng giây. Gọi lặp cùng khung phải trả đúng ảnh. Thay cả hình học lẫn quy luật chuyển động khi đổi chủ thể.

## Dựng lại

Nếu dừng giữa chừng, chạy lại cùng lệnh. Script kiểm khóa và sự hiện diện các tệp trước khi tái dùng kết quả Cycles. Đổi thư mục nếu thay tài sản ngoài gói hoặc phiên bản Blender. Không chạy hai lượt ghi cùng thư mục. MP4 tạm chỉ được đổi tên sau khi kiểm tra. Xem `cache/scene.log`. Tệp Blender lưu cảnh và tài sản, cần giữ mã Python để tái hiện chuyển động do hàm tính.

`python3 scripts/render.py "$JOB" "$OUT" --verify` giải mã và kiểm lại bản chuẩn trên cache hiện hữu. Giữ `--draft` nếu kiểm bản nháp.
