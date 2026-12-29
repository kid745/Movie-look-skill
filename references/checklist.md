# Checklist bàn giao

- [ ] Có form đã điền, chủ thể, thời lượng, tỉ lệ, màu và ánh sáng, góc máy và điểm nhấn cuối khớp yêu cầu. Ghi nguồn, giấy phép, chi phí.
- [ ] Xem ảnh đầu, bảng `contact.jpg`, ảnh cuối và chuyển động. Cảnh hoàn chỉnh ở mọi thời điểm. Không so sánh chia khung, không vạch, chữ đè hoặc âm thanh. Với ảnh tĩnh kiểm trực tiếp `still.png`.
- [ ] Đọc `qa.json` và ffprobe. Đúng tỉ lệ, số khung và thời lượng sau làm tròn, H.264 BT.709, một luồng hình. Soi chuyển động gần đứng, giật và lỗi mép. Kiểm các khung có cột sáng bất thường do bộ dò đánh dấu. Đây là cảnh báo để xem ảnh, không phải kết luận tự động.
- [ ] Xem `compare.png` và `exposure.csv`. So chất liệu, phản xạ, bóng tiếp xúc, độ sâu, sáng thể tích và sắc màu với mẫu. Phóng 100% `master.png` và `final.png`. PSNR chỉ đo tổn hao nén cùng cảnh, không xếp hạng mỹ thuật giữa hai chủ đề.
- [ ] Nếu có người, xem `hands.csv`, góc chính và nghiêng, ngón, cổ tay, áo, chỗ chạm. Ghi rõ giới hạn mô phỏng và phần chưa kiểm. Không tự nhận người dùng đã duyệt.
