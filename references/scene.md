# Từ kỹ thuật gốc đến cảnh mới

Tìm trong dự án và kho cục bộ trước. Trên máy gốc, đọc `~/AGENTS.md`, `~/codex-knowledge/SO-KIEN-THUC.md` nếu có, rồi xem `~/codex-repos` và `~/codex-movie-look`. Ghi nguồn, tác giả, quyền dùng, tệp thực sự nạp và chi phí. Tài sản dựng bằng code cũng cần kiểm tỷ lệ, tiếp đất và bóng.

- `chua-v2/scene.py` là nguồn các hàm dựng hình và vật liệu đã tinh gọn trong `scripts/studio.py`. Hai cặp ảnh màu và nhám của Rob Tuytel, Poly Haven CC0, có tên, URL và SHA-256 trong [SOURCES.tsv](../assets/SOURCES.tsv). Màu đọc sRGB, độ nhám đọc Non-Color. Điều chỉnh tỷ lệ vân theo kích thước vật. Dùng vân tạo bump nhẹ, tránh làm bề mặt như đá vụn.
- Từ v3 học cách khớp màu Cycles với hình học chuyển động và giữ chi tiết ở khung cuối. Các báo cáo v4–v7 xác nhận phần hình nền được kế thừa. Lấy chất lượng ánh sáng, độ mịn và chất liệu của cảnh hoàn thiện làm mốc.
- Tham khảo `blender-skills` 7738b6a (MIT), phần cinematic light rigs. Khi có người, rà lại `realcast` e8b1678, `zack-explainer` 00e08d6 và `handcraft` af2c578 (MIT). Bản `conceptual-smooth-rigging` 82c346f chưa thấy LICENSE, chỉ tham khảo nguyên tắc. Xác minh lại nếu đổi phiên bản. Không đóng gói code hay tài sản chưa rõ quyền.
- Mẫu so tại máy gốc gồm `~/codex-movie-look/chua-v2/work/mau-373.png` (37,300 giây, trước khi vạch che đảo) và `~/codex-movie-look/chua-v2/khung-B-chinh-dien.png`. Chỉ đặt bên ngoài video để so chất lượng. Ảnh cuối thật của clip gốc có bảng che.

## Từ prompt đến hình

Chọn một chuyển động nhìn rõ trong góc máy đã chốt. Bố trí chủ thể, đường dẫn mắt, tiền cảnh và hậu cảnh để điểm nhấn còn đọc được trên điện thoại. Tạo đường viền nhận diện, bo mép theo tỷ lệ. Xử lý tiếp đất, vết mòn và độ nhám biến thiên. Kiểm độ dày kính và lớp phủ, tránh mặt phát sáng trùng với nguồn sáng có sẵn.

Đặt nguồn sáng có lý do trong cảnh. Giữ màu vùng tối có chủ ý. Dùng phản xạ, hơi mỏng, nguồn phát sáng và hạt khi phù hợp. Giảm mật độ thể tích nếu nó xóa vân. Tách nền bằng độ sâu trường ảnh, quản lý màu ngay trong Blender. Chỉ dựng trạng thái hoàn thiện.

Ví dụ, với đồng hồ cổ, ánh viền chạy trên mép đồng, gỗ xước và men lam làm rõ kim giây. Với nhà kính sau mưa, áp cùng nguyên tắc lên vòm, giọt nước, độ trong của lá và bóng nan mái. Thay chuyển động kim bằng giọt nước rời đầu lá, thay bàn thợ bằng lối đi ướt. Không mang chủ thể hoặc bối cảnh từ cảnh mẫu sang brief mới.
