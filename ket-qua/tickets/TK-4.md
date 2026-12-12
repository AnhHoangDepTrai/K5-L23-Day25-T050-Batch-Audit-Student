# TK-4 · Lỗi hậu xử lý làm đảo ngược hướng yaw 180° trên toàn bộ class Cyclist ở lo3

- **Mã:** TK-4
- **Batch:** lo3
- **Mức:** nang (nặng)
- **Trạng thái:** mở (Coach ghi: tiếp nhận / cần thêm bằng chứng / từ chối)
- **Kiểu:** L-YAW
- **Hiện tượng:** Trong `lo3`, `7/10` (`70,0 %`) `Cyclist` di chuyển song song với `Car` trong bán kính `8` m có góc `yaw` quay ngược `> 135°` so với dòng xe ô tô cùng chiều (trong khi các lô khác chỉ `0,0–47,6 %`), và xét theo làn đường (`y < 2` m đi hướng `+x`, `y > 4` m đi hướng `-x`) có tới `17/20` (`85,0 %`) `Cyclist` bị ngược hướng `180°`.
- **Bằng chứng:** `batch_report.json` mục `lo3` (`rule: batch_rule_yaw`, `parallel_pairs = 10`, `cyclist_reversed = 7`, `share_reversed_parallel = 0,700`); `audit_log.csv` dòng 13–15: khi mở `cam08` ở `s03f45:p2` (`pp_id = 277`) và `cam07` ở `s05f24:p9` (`pp_id = 483`), cả hai người đi xe máy/xe điện đều hướng đầu xe sang trái nhưng mặt trước cuboid quay ngược sang phải `180°`, trong khi `Car` `s03f14:p19` (`cam06`) đúng hướng.
- **Ví dụ:** `lo3` frame `s03f45` box `p2` (`Cyclist`, `pp_id = 277`, `yaw` gốc `3,04` rad `≈ 174°` ngược chiều xe chạy); `lo3` frame `s05f24` box `p9` (`Cyclist`, `pp_id = 483`, `yaw` gốc `3,21` rad `≈ 184°`); xác minh sau sửa trên `s03f45` box `p34` (`pp_id = 565`, `cam09`).
- **Tác động:** Ảnh hưởng toàn bộ `38` box `Cyclist` của `lo3`; nếu đưa vào huấn luyện dự đoán quỹ đạo mà không sửa, vector vận tốc/hướng đầu xe của người đi hai bánh sẽ bị đảo ngược `180°`.
- **Đề nghị:** Đội model/quy trình rà soát bước quy đổi góc `yaw` khi xuất riêng lớp `Cyclist` sang hệ trục CVAT 3D (tránh cộng dư hằng số `π` khi đổi từ hệ trục VF sang hệ trục LiDAR), và thêm kiểm tra tự động so sánh hướng `Cyclist` với dòng `Car` cùng làn trước khi bàn giao lô.
- **Đã làm:** Nhóm đã chạy `fix_lot.py` xoay `--class Cyclist --dyaw 3.1416` trên toàn bộ `38` box `Cyclist` xuất ra `ket-qua/lo3_fixed.json`; sau sửa tỉ lệ ngược hướng giảm từ `0,700` xuống `0,300` (hết cờ `L-YAW` trong `batch_report_sau_sua.json`) và xác minh lại trên `cam09` (`s03f45:p34`) thấy mặt trước box đã trùng giỏ xe phía trước.
