# Báo cáo nhóm · Day 25 · Nhóm T050

- **Mã nhóm:** `T050` · **Lớp / Level:** `L2B`
- **Phân công & điều phối 3 vòng:** xem chi tiết tại [TEAM.md](../../TEAM.md) (`P1` DAHoang, `P2` NGUYENTHANHDATHH, `P3` kimoanh, `P4` hainam, `P5` dang-van-ly).
- **Hệ thống Task CVAT 3D (`http://localhost:8080`):** 6 task `D25-T050-lo1` … `D25-T050-lo6` (Task ID `38` … `43`, Job ID `37` … `42`), gắn đủ 5 nhãn cuboid (`Car`, `Truck`, `Bus`, `Cyclist`, `Pedestrian`) kèm 3 thuộc tính (`pp_id`, `pp_score`, `warn`) và `1 092` box pre-label trên `36` frame (`1 060` box trong bán kính ngang `50` m).

## 1. Tổng hợp chẩn đoán, phép sửa, QC và quyết định 6 batch

| Batch | Chẩn đoán ban đầu | Phép sửa giữ lại (`final_file`) | Kết quả QC (`random.seed("T050")`, `n = 60`) | Quyết định | Nguyên nhân gốc |
|---|---|---|---|---|---|
| `lo1` | **`L-XY`** — cả `Car` (`-0,35; +0,35` m, gain `1,458`) và `Cyclist` (`-0,40; +0,35` m, gain `1,686`) cùng lệch ngang `~0,50` m | `--dx -0.35 --dy 0.35` trên `220` box → `lo1_fixed.json` (`gain` sau sửa `= 1,000`) | `10` box: `5 OK`, `1 nhe`, `1 chinh` (`E3`), `3 nang` (`E6` cây/mui ego); `0` lỗi `E7` chính | **Release** | `cảm biến` |
| `lo2` | **`L-NONE`** — `Car` `4,39 × 1,83 × 1,56` m, `base − ground = +0,079` m, có đủ `Truck`/`Bus` | Giữ nguyên pre-label gốc (`final_file = ""`) | `11` box: `5 OK`, `3 nhe` (`E3`), `1 chinh` (`E4`), `2 nang` (`E6` gốc cây) | **Release** | — |
| `lo3` | **`L-YAW`** — riêng `Cyclist` có `7/10 = 70,0 %` cặp song song với `Car` trong `8` m ngược hướng `> 135°` | `--class Cyclist --dyaw 3.1416` trên `38` box → `lo3_fixed.json` (giảm còn `3/10 = 30,0 %`) | `8` box: `4 OK`, `2 nhe` (`E3`), `0 chinh`, `2 nang` (`E6`); `0` lỗi `E1` | **Release** | `quy trình` |
| `lo4` | **`L-SIZE`** — riêng `Car` (`n = 135`) bị co `0,85×` còn `3,54 × 1,49 × 1,27` m (`0 %` trong Bảng 4.3, `48` cờ `E3`) | `--class Car --scale-l 1.1765 --scale-w 1.1765 --scale-h 1.1765 --keep-base` → `lo4_fixed.json` (`64,4 %` trong bảng, `1` cờ `E3`) | `11` box: `8 OK`, `1 nhe` (`E3`), `1 chinh` (`E7`), `1 nang` (`E6`); `0` lỗi `E3` chính | **Release** | `quy trình` |
| `lo5` | **`L-NONE`** — lô PointPillars đối chứng (`Car` `4,12 × 1,74 × 1,50` m, `69,1 %` Bảng 4.3, `base − ground = +0,143` m) | Giữ nguyên pre-label gốc (`final_file = ""`) | `12` box: `5 OK`, `2 nhe`, `0 chinh`, `5 nang` (`E6` bụi cây — lỗi chung model `TK-2`) | **Release** | `model` |
| `lo6` | **`L-Z`** — mọi class lơ lửng trên mặt đất cục bộ (`Car +0,518` m, `77,8 % E2`; `Cyclist +0,555` m, `71,4 % E2`) | `--dz -0.43` trên `192` box → `lo6_fixed.json` (`base − ground` còn `+0,088` m / `+0,125` m) | `8` box: `3 OK`, `1 nhe` (`E3`), `0 chinh`, `4 nang` (`E6` cây/mui ego); **`0` lỗi `E2`** | **Release** | `cảm biến` |

## 2. Danh mục dẫn chứng trong thư mục bài nộp

- **T1 · Đo mốc đối chiếu:** [prelabel_report.md](../../ket-qua/prelabel_report.md) — đo trên frame `s02f30` (Task 30 `D14-2A202604061-A`, ngoài 6 lô nên tốn `0` lượt ngân sách): công sửa `3,5` so với vẽ mới `11,0` (tiết kiệm `68,2 %`).
- **T2 · Kế hoạch & ngân sách:** [audit_plan.md](../../ket-qua/audit_plan.md) — 5 giả thuyết bác bỏ được bằng số, phân bổ `40` lượt mở box.
- **T3 · Script đo cả lô:** [batch_checks.py](../../src/batch_checks.py), [batch_report.json](../../ket-qua/batch_report.json), [flags.csv](../../ket-qua/flags.csv), [script_note.md](../../ket-qua/script_note.md).
- **T4 · Nhật ký mở box, sửa và xác minh:** [audit_log.csv](../../ket-qua/audit_log.csv) (`31/40` lượt `opened=Y`, còn dư `9`), [fix_log.csv](../../ket-qua/fix_log.csv), [batch_report_sau_sua.json](../../ket-qua/batch_report_sau_sua.json) (`0` lô còn cờ; tổng cờ box giảm `516 → 392`), và 4 tệp [lo1_fixed.json](../../ket-qua/lo1_fixed.json), [lo3_fixed.json](../../ket-qua/lo3_fixed.json), [lo4_fixed.json](../../ket-qua/lo4_fixed.json), [lo6_fixed.json](../../ket-qua/lo6_fixed.json).
- **T5 · Báo cáo lỗi model & phiếu lỗi:** [model_defect_report.md](../../ket-qua/model_defect_report.md) và 4 phiếu [TK-1.md](../../ket-qua/tickets/TK-1.md), [TK-2.md](../../ket-qua/tickets/TK-2.md), [TK-3.md](../../ket-qua/tickets/TK-3.md), [TK-4.md](../../ket-qua/tickets/TK-4.md).
- **T6 · QC & quyết định:** [qc.csv](../../ket-qua/qc.csv), [decision.md](../../ket-qua/decision.md), [diagnosis.json](../../ket-qua/diagnosis.json).
- **T8 · Slide phản biện:** [present.pdf](../../ket-qua/present.pdf) (5 slide bảng biểu và đồ thị số liệu).

## 3. Kết luận sau đối chiếu / phản biện và điều nhóm bỏ sót

- **Vì sao giữ nguyên phán quyết `Release` cho cả 6 lô:** Cả 4 phép sửa hình học (`lo1`, `lo3`, `lo4`, `lo6`) đều đưa chỉ số thống kê cả lô về đúng dải đối chứng của `lo2` và `lo5` (`batch_report_sau_sua.json` không còn cảnh báo nào). Đối với `lo5` (`E6 5/12`) và `lo6` (`E6 4/8`), nhóm chứng minh bằng số liệu trên toàn bộ 5 lô PointPillars rằng các box ma `E6` (gồm `30` box phản xạ mui xe ego `< 2,2` m và `~30` box bụi cây dải phân cách `200–600` điểm LiDAR) là lỗi nội tại của model chứ không phải lỗi riêng của một lô, do đó theo đúng bảng luật README nhóm giữ **Release** và bàn giao 4 phiếu lỗi `TK-1` … `TK-4` cho đội model.
- **Điều nhóm bỏ sót / chưa kiểm:** (1) Chưa đo được tỉ lệ bỏ sót vật thật toàn cục (`E5` — recall) trên toàn bộ 36 frame do cả lượt mở có mục tiêu lẫn mẫu QC 60 box chỉ lấy mẫu trên tập box đã được sinh ra; (2) Toàn bộ `1 092` box gốc để trống cờ che khuất (`occluded = null`, mã `E8`) chưa được gán lại; (3) Các box ngoài bán kính `50` m (`31` box ở `lo2`, `1` box ở `lo1`) nằm ngoài phạm vi kiểm định tự động.
