# Quyết định cho 6 batch · Nhóm T050

Seed QC: `random.seed("T050")` · lệnh: `python scripts/qc_sample.py draw data --group T050 --fixed ket-qua --out ket-qua/qc.csv` · số box: `60` (`lo1`: 10, `lo2`: 11, `lo3`: 8, `lo4`: 11, `lo5`: 12, `lo6`: 8; toàn bộ `60/60` box hợp lệ trong bán kính ngang `50` m trên tệp cuối).

| Batch | Quyết định | Lỗi hàng loạt | Số lỗi `chinh` trong mẫu | Số lỗi `nang` | Nguyên nhân gốc | Số liệu |
|---|---|---|---:|---:|---|---|
| lo1 | **Release** | `L-XY` (đã sửa `dx=-0,35; dy=+0,35`) | 1 | 3 | `cảm biến` | Sau sửa `lo1_fixed.json`: `best_shift=(0,00; 0,00)` (gain `1,000`), QC `10` box có `0` lỗi `E7` đáng kể (`3 E6` cây/mui ego, `1 E3`). |
| lo2 | **Release** | `L-NONE` (giữ bản gốc) | 1 | 2 | — | Không có cờ ở `batch_report.json`; `Car` chuẩn `4,39×1,83×1,56` m, đáy `+0,079` m; QC `11` box đạt `8/11` tốt/lệch nhẹ (`2 E6`, `1 E4`). |
| lo3 | **Release** | `L-YAW` trên `Cyclist` (đã sửa `dyaw=+3,1416`) | 0 | 2 | `quy trình` | Sau sửa `lo3_fixed.json`: tỉ lệ `Cyclist` ngược hướng song song giảm từ `7/10 (0,700)` xuống `3/10 (0,300)`; QC `8` box có `0` lỗi `E1` (`2 E6`). |
| lo4 | **Release** | `L-SIZE` trên `Car` (đã sửa `scale=1,1765; keep-base`) | 1 | 1 | `quy trình` | Sau sửa `lo4_fixed.json`: trung vị `Car` từ `3,54×1,49×1,27` m (`0%` Bảng 4.3) lên `4,16×1,75×1,50` m (`64,4%`), cờ `E3` giảm `48 → 1`; QC `9/11` tốt (`1 E6`, `1 E7`). |
| lo5 | **Release** | `L-NONE` (giữ bản gốc) | 0 | 5 | `model` | `batch_report.json` không có cờ cả lô (`Car` đáy `+0,143` m, `69,1%` trong Bảng 4.3); `5/12` lỗi `E6` trong QC là lỗi FP bụi cây của model lặp ở mọi lô (`TK-2`). |
| lo6 | **Release** | `L-Z` (đã sửa `dz=-0,43`) | 0 | 4 | `cảm biến` | Sau sửa `lo6_fixed.json`: `base − ground` của `Car` hạ từ `+0,518` m xuống `+0,088` m (cờ `E2` giảm `91 → 37`); QC `8` box còn **`0` lỗi `E2`** (`4 E6` cây/mui ego của model). |

Luật quyết định nhóm dùng: **Giữ đúng bảng luật quyết định theo thứ tự ưu tiên trong README** (không máy móc áp ngưỡng gợi ý `> 30 %` đơn lô của `qc_sample.py` cho mã `E6`). Cụ thể:
1. Sau khi sửa 4 lô hỏng (`lo1, lo3, lo4, lo6`), `batch_report_sau_sua.json` xác nhận **`0/6` lô còn cờ lỗi cả lô**, và trên mẫu QC `60` box các mã lỗi tương ứng với lỗi cả lô đã triệt tiêu hoàn toàn (`lo1`: `0` lỗi `E7` chính/nặng; `lo3`: `0` lỗi `E1`; `lo4`: `0` lỗi `E3` chính/nặng; `lo6`: `0` lỗi `E2`).
2. Ở `lo5` (`E6 5/12 = 41,7 %`) và `lo6` (`E6 4/8 = 50,0 %`), mã lặp duy nhất vượt `30 %` trong mẫu nhỏ là **`E6` (box ma trên bụi cây dải phân cách và phản xạ mui xe thu dữ liệu)** — hiện tượng xuất hiện đồng đều trên cả 5 lô xuất từ cùng model PointPillars (`lo1`: `3/10`, `lo3`: `2/8`, `lo4`: `1/11`, `lo5`: `5/12`, `lo6`: `4/8`). Theo đúng dòng 3 của bảng quyết định trong README (*"Các lô khác của cùng model cũng lệch y như vậy → Đó là lỗi của model: ghi vào báo cáo lỗi model, lô vẫn **Release**"*), nhóm ghi nhận vào `model_defect_report.md` và các phiếu `TK-1`, `TK-2`, đồng thời quyết định **Release** cho cả 6 lô sau sửa.
