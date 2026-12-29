---
name: movie-look
description: Dùng khi người dùng yêu cầu tạo một đoạn phim 3D hoặc dựng cảnh điện ảnh từ một mô tả ngắn, bằng Blender và code cục bộ. Hỏi form kỹ thuật trước khi dựng, xuất trực tiếp hình hoặc video sạch ở chất lượng cuối. Không dùng cho biên tập hoặc hậu kỳ clip có sẵn.
---

# Movie Look

## Hỏi trước khi dựng

Ở lượt đầu, gửi [form kỹ thuật](templates/form.txt) cho người dùng điền. Điền trước các phần đã biết, hỏi gộp những mục còn thiếu. Chờ câu trả lời trước khi viết cảnh hoặc render. Nếu người dùng đã gửi cả form thì xử lý trực tiếp. Chấp nhận cách diễn đạt tự nhiên và lựa chọn được người dùng giao cho Codex. Không tự nhận một đề xuất chưa được trả lời là thông số đã chốt.

```text
Chủ đề =
Thời lượng (giây) =
Tỉ lệ khung =
Phong cách sáng/màu =
Góc máy =
Điểm nhấn cuối =
```

Ví dụ, khi nhận “Tạo cho t đoạn phim 3D cảnh tàu đêm”, điền sẵn chủ đề tàu đêm. Hỏi rõ **“Bạn muốn phim dài bao nhiêu giây?”** cùng các trường còn thiếu trong một lần. Nếu người dùng chỉ nói “ngắn”, hãy hỏi số giây cụ thể. Không tự lấy thời lượng của mẫu. Để người dùng trả lời ngay trong chat. Không bắt họ điền lại nội dung đã rõ. Khi đã đủ thông số, tự thực hiện đến thành phẩm.

Sau khi đủ dữ liệu, Codex tự lưu form UTF-8 dưới tên `prompt.txt` với đúng nhãn trên. Ghi thời lượng video bằng số và tỉ lệ dạng W:H. Nếu chỉ đặt ảnh tĩnh, ghi 1 giây làm khoảng lấy tư thế và chỉ xuất `--still`. Không yêu cầu người dùng viết cấu hình hoặc chạy lệnh.

## Một cảnh hoàn thiện từ khung đầu

1. Đọc hướng dẫn dự án. Tìm repo, tài sản và mã sẵn có trước. Xác minh giấy phép, chi phí và phiên bản. Đọc [hướng dẫn chuyển chủ đề](references/scene.md). Dùng công cụ cục bộ, 0 credit.
2. Xác định hình khối nhận diện, bề mặt chủ đạo, nguồn sáng, đường máy và hành động kết. Áp kỹ thuật mẫu vào chủ thể và bối cảnh người dùng yêu cầu. Viết mô tả tích cực. Giữ cảnh hoàn chỉnh liên tục, không cho thấy khối dựng thô, trình diễn lớp, đường quét hoặc chia trước/sau. Không thêm header, chữ đè, icon, phụ đề, thoại, âm nền, nhạc, hook hay hậu kỳ.
3. Từ thư mục skill, đặt `JOB` là thư mục cảnh mới, `OUT` là thư mục kết quả và `FORM` là đường dẫn form đã điền. Đọc [giao diện mã](references/render.md) rồi chạy.

```bash
source scripts/env.sh
python3 scripts/brief.py "$JOB" --form "$FORM"
```

4. Codex hoàn thiện `scene.json`, viết `$JOB/build.py` riêng cho chủ đề và `motion.py` nếu dùng máy cố định. Bước này chuyển form thành hình học, vật liệu, ánh sáng và chuyển động. Tuyệt đối không chỉ đổi tên ví dụ. Khi có tay, chạy [kiểm tiếp xúc](references/contact.md) trên từng khung. Khi máy thay đổi vị trí, vật thể che nhau hoặc thay đổi bóng, dùng chế độ animated.
5. Render trực tiếp thành phẩm. Với video, chạy hai lệnh dưới. Đặt `REF` là ảnh đối chiếu do người dùng cung cấp hoặc ảnh mẫu trong dự án. Có thể truyền nhiều ảnh. Khi thiếu mẫu ngoài, dùng khung đích đã kiểm và ghi rõ giới hạn. Với ảnh tĩnh dùng lệnh đầu kèm `--still`, đối chiếu `still.png` trực tiếp.

```bash
python3 scripts/render.py "$JOB" "$OUT"
python3 scripts/compare.py "$OUT" "$REF"
```

6. Xem [checklist](references/checklist.md), sửa lỗi và chạy lại trước khi giao. Chỉ dừng chờ duyệt hình khi người dùng yêu cầu, kèm hình. Giao thành phẩm, bản so, tệp dựng, mã nguồn và báo cáo giới hạn.

## Chạy lại ví dụ đóng gói

Chỉ dùng lệnh này để tái tạo đúng [bài kiểm thử đồng hồ](templates/example.txt) ở thư mục mới. Với chủ đề khác, làm theo các bước trên.

```bash
source scripts/env.sh
python3 scripts/brief.py ./watch --form templates/example.txt --example
python3 scripts/render.py ./watch ./result
python3 scripts/render.py ./watch ./result --verify
```
