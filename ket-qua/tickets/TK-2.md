# TK-2 · Model dự đoán nhầm bụi cây và dải phân cách nhiều điểm LiDAR thành Cyclist/Car

- **Mã:** TK-2
- **Batch:** lo5, lo1 (xuất hiện rải rác trên cả 5 lô PointPillars)
- **Mức:** nang (nặng)
- **Trạng thái:** mở (Coach ghi: tiếp nhận / cần thêm bằng chứng / từ chối)
- **Kiểu:** E6
- **Hiện tượng:** Model sinh nhiều box ma `Cyclist` (và một số `Car`) đè lên bụi cây giải phân cách và tán cây lề đường có mật độ điểm LiDAR rất dày (`200–600` điểm/box, mỗi lô PointPillars có `5–7` box `Cyclist` chứa `> 200` điểm), khiến quy tắc lọc ít điểm (`< 5` điểm) không thể phát hiện.
- **Bằng chứng:** `audit_log.csv` dòng 9 (`lo1 s01f59:p12`, `pp_id = 265`), dòng 19 (`lo5 s05f19:p23`, `pp_id = 207`), dòng 20 (`lo5 s01f40:p21`, `pp_id = 590`), dòng 22 (`lo5 s01f18:p13`, `pp_id = 270`, `593` điểm LiDAR), và dòng 27 (`lo1 s03f49:p28`, `pp_id = 708`). Khi đối chiếu trên `cam01`, `cam05`, `cam06`, `cam08`, vị trí hình chiếu 3D chỉ có hàng cây cắt tỉa trên dải phân cách hoặc bồn cây vỉa hè, hoàn toàn không có người hay xe.
- **Ví dụ:** `lo5` frame `s05f19` box `p23` (`Cyclist`, `pp_id = 207`, nhìn rõ trên `cam01` là bụi cây giữa dải phân cách); `lo5` frame `s01f18` box `p13` (`Cyclist`, `pp_id = 270`, `cam08` là hàng cây bụi ven đường); `lo1` frame `s03f49` box `p28` (`Car`, `pp_id = 708`, `cam01` là bồn cây phân cách).
- **Tác động:** Ít nhất `25–35` box `Cyclist`/`Car` giả trên 5 lô (`~10–15 %` số box `Cyclist` có điểm `pp_score < 0,45`), làm giảm mạnh precision của lớp `Cyclist` và kéo sai trung vị độ cao đáy `Cyclist` lên cao hơn mặt đường `+0,15…+0,30` m do bồn cây cao hơn mặt nhựa.
- **Đề nghị:** Đội model nâng ngưỡng điểm tin cậy tối thiểu riêng cho `Cyclist`/`Pedestrian` (ví dụ `score ≥ 0,45` thay vì `0,10–0,20`), bổ sung hard-negative mining trên dữ liệu dải cây xanh đô thị, hoặc kết hợp nhánh semantic camera/intensity LiDAR để phân biệt tán lá với người đi xe.
- **Đã làm:** Nhóm đã mở camera xác nhận trên cả `lo1` và `lo5`, phân biệt rõ đây là lỗi lẻ của model (`E6`) chứ không phải lỗi cả lô để không phạt nhầm `lo5` sang Rework, và ghi nhận chi tiết trong `audit_log.csv` cùng `qc.csv`.
