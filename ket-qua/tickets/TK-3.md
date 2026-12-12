# TK-3 · Model bỏ sót hoàn toàn lớp Truck/Bus (gán nhầm thành Car) và ước lượng hụt chiều dài Car

- **Mã:** TK-3
- **Batch:** lo1, lo3, lo4, lo5, lo6 (đối chiếu với `lo2`)
- **Mức:** chinh (đáng kể)
- **Trạng thái:** mở (Coach ghi: tiếp nhận / cần thêm bằng chứng / từ chối)
- **Kiểu:** E4
- **Hiện tượng:** Trên toàn bộ `30` frame của 5 lô PointPillars (`lo1, lo3, lo4, lo5, lo6`), model dự đoán **`0` box `Truck` và `0` box `Bus`** (so với `11 Truck` và `4 Bus` trong `6` frame của `lo2`), gán nhầm các xe van/xe tải nhẹ thành `Car` (`E4`) đồng thời ước lượng trung vị chiều dài `Car` chỉ đạt `3,99–4,12` m (ngắn hơn `~8 %` so với `4,39` m ở `lo2` và chuẩn VF `4,42` m).
- **Bằng chứng:** Thống kê số lượng theo class từ `check_setup.py --data data --counts` và bảng `class_table` của `batch_checks.py` (`lo1 Car l = 4,04` m; `lo3 Car l = 4,02` m; `lo5 Car l = 4,12` m; `lo6 Car l = 3,99` m; chỉ `53–69 %` box `Car` lọt Bảng 4.3 do nhiều box có `l < 3,80` m hoặc `w < 1,70` m). Ở `audit_log.csv` dòng 15 (`lo3 s03f14:p19`, `pp_id = 224`, `cam06`) và T1 (`s02f30:p12`, `pp_id = 11`), hình ảnh camera là xe tải nhỏ/xe van thương mại cao `> 1,8` m nhưng model vẫn gán nhãn `Car`.
- **Ví dụ:** `lo3` frame `s03f14` box `p19` (`Car`, `pp_id = 224`, `l = 4,43` m, `h = 1,81` m — trên `cam06` là xe tải van chở hàng dán chữ sau thùng); T1 frame `s02f30` box `p12` (`pp_id = 11`, xe van cao `2,32` m bị model gán `Car` cao `1,50` m).
- **Tác động:** Làm mất hoàn toàn nhãn `Truck`/`Bus` trong pre-label (`100 %` xe tải/buýt phải sửa nhãn `E4` hoặc vẽ mới `E5`), và khiến khoảng `30–40 %` box `Car` ở cự ly trung–xa hơi hụt chiều dài/chiều rộng (`0,10–0,35` m) so với thân xe thật.
- **Đề nghị:** Đội model kiểm tra lại cấu hình head phát hiện đa lớp trong script xuất `pp_prelabel.py` (có đang chỉ bật class `Car/Cyclist/Pedestrian` và tắt head `Truck/Bus` hay không) và hiệu chỉnh lại kích thước anchor `Car` từ chuẩn KITTI (`3,9 × 1,6 × 1,56` m) sang chuẩn đội xe VF (`4,42 × 1,80 × 1,55` m).
- **Đã làm:** Nhóm giữ nguyên kích thước ở `lo1, lo3, lo5, lo6` theo đúng quy tắc README ("Các lô khác của cùng model cũng lệch y như vậy -> lỗi của model, ghi vào báo cáo lỗi model, lô vẫn Release"), và chỉ nhân hệ số `1,1765×` cho riêng `lo4` nơi `Car` bị co bất thường xuống `3,54` m (`0 %` trong Bảng 4.3).
