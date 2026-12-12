# TK-1 · Model tự bắt nhầm phản xạ mui xe thu dữ liệu thành Car ở bán kính < 2,2 m

- **Mã:** TK-1
- **Batch:** lo1, lo3, lo4, lo5, lo6 (cả 5 lô PointPillars; tiêu biểu `lo3` và `lo5`)
- **Mức:** nang (nặng)
- **Trạng thái:** mở (Coach ghi: tiếp nhận / cần thêm bằng chứng / từ chối)
- **Kiểu:** E6
- **Hiện tượng:** Model PointPillars sinh tổng cộng `30` box ma `Car` đè trực tiếp lên vị trí gốc cảm biến LiDAR của xe thu dữ liệu (`r = √(x² + y²) < 2,2` m) trên cả 5 lô model (`lo1`: 6, `lo3`: 7, `lo4`: 5, `lo5`: 5, `lo6`: 7; trung bình `1,0` box ma mỗi frame), trong khi lô đối chứng `lo2` không có box ego giả nào ở gốc `(0, 0)`.
- **Bằng chứng:** Thống kê tọa độ trong `model_defect_report.md` Mục 2 (cột `< 15 m`, nhãn `ego`), đối chiếu với T1 `prelabel_report.md` (`s02f30:p9`, `pp_id = 8`, `pp_score = 0,39` tại `(0,12; -1,30)` m). Trên BEV quanh `(0, 0)` chỉ có vòng phản xạ tia LiDAR chạm mui/cản xe thu dữ liệu chứ không có phương tiện nào khác.
- **Ví dụ:** `lo3` frame `s04f59` box `p2` (`Car`, `x = -0,57` m, `y = -0,04` m, `r = 0,57` m); `lo5` frame `s02f33` box `p17` (`Car`, `x = 0,06` m, `y = -0,41` m, `r = 0,42` m); `lo5` frame `s01f40` box `p18` (`Car`, `x = 0,26` m, `y = 0,41` m, `r = 0,49` m).
- **Tác động:** `30` box `Car` giả ngay sát tâm xe tự hành (`0–2` m). Nếu Release trực tiếp cho huấn luyện hoặc hệ thống phanh khẩn cấp mà không lọc, xe sẽ báo vật cản ảo ngay trước mũi/trên thân xe ở mọi frame.
- **Đề nghị:** Đội model bổ sung bước cắt bỏ điểm phản xạ thân xe thu dữ liệu (ego-vehicle mask, ví dụ hình chữ nhật `|x| < 2,5` m và `|y| < 1,2` m theo kích thước thân xe VF) trước khi đưa point cloud vào PointPillars, đồng thời lọc hậu xử lý loại mọi box có tâm nằm trong vùng thân xe ego.
- **Đã làm:** Nhóm giữ nguyên quy tắc chỉ sửa lỗi cả lô bằng biến đổi toàn cục trong `lo1_fixed.json`, `lo3_fixed.json`, `lo4_fixed.json`, `lo6_fixed.json` (không xóa thủ công từng box lẻ trên lô không sửa để bảo toàn dấu vết thống kê), ghi nhận đầy đủ `30` box vào báo cáo lỗi model và mẫu QC.
