# Kiểm tiếp xúc trên từng khung

Nếu không có bàn tay người, ghi `"hands": false` trong hồ sơ JSON đúng cú pháp, báo N/A. Kim đồng hồ không phải bàn tay. Nếu có tay người thì dùng `"hands": true` và khai báo các cặp trong `scene.json`.

```json
{
  "hands": true,
  "contacts": [
    {"hand":"Palm.L","targets":["Coat","Skin"],"touch":[[45,91]],"tolerance_mm":0.5},
    {"hand":"Palm.R","targets":["Desk","Tool"],"touch":[],"tolerance_mm":0.5}
  ]
}
```

Tên phải trùng object lưới. Dùng lưới tay rời hoặc tách vùng tay từ chính mesh đã biến dạng và chia mặt, giữ đúng biến đổi và trọng số. Cả da lộ, áo có độ dày, ngón tay, vật cầm và vật cản đều cần xét. Tách cặp riêng nếu phải chạm chính xác một vật cụ thể. Khoảng thời gian [đầu, cuối) tính từ 0. Ví dụ trên yêu cầu chạm trái trong khung 45–90, phải không được xuyên bàn hay dụng cụ. Chọn ngưỡng theo đơn vị thật và ý đồ, kiểm `scene.unit_settings.scale_length`.

`scripts/contact.py` chạy trước render, lấy mesh đã áp modifier, dùng BVH trong tọa độ thế giới, ghi `hands.csv` từng khung. Chặn cặp mặt giao nhau và khe hở vượt ngưỡng lúc cần chạm. Nếu hỏng, dò tia dọc hướng ép lòng bàn tay, lấy giao điểm đầu tiên trên tất cả đích, sửa tư thế và chạy lại. Chuẩn hóa trọng số từng đỉnh trước khi sửa cổ tay. Kiểm bằng mắt ở góc chính và nghiêng, đặc biệt chỗ vào và rời tiếp xúc.

Giới hạn của phép đo là khoảng cách đỉnh tay tới bề mặt gần nhất. Không chứng minh toàn bộ khối nằm ngoài nhau khi bao chứa kín, không tìm tiếp xúc liên tục giữa hai thời điểm, không tự đánh giá trượt hay lực nắm. Với lưới kín có nguy cơ lọt hoàn toàn, bổ sung kiểm trong/ngoài, tăng mẫu thời gian và soi cận cảnh.
