# Pre-label có tiết kiệm công không · Nhóm T050

Frame Day 24 đã đo: `s02f30` (Task 30 `D14-2A202604061-A`, Job 29 — không nằm trong 6 lô Day 25 nên tốn `0` lượt ngân sách) · bản CSV sau khi sửa: `local/t1_final.csv` · lệnh: `python scripts/prelabel.py cost local/t1_pre.csv local/t1_final.csv --frame s02f30`

| So sánh | Giữ nguyên | Sửa | Xóa | Thêm | Công sửa (0,3·xóa + 1·thêm + 0,5·sửa) |
|---|---:|---:|---:|---:|---:|
| pre-label → bản bạn sửa (`t1_final.csv`) | 8 | 2 | 5 | 1 | **3,5** |
| pre-label → Day 24 v1 (`day24_v1.csv`) | 7 | 3 | 5 | 1 | **4,0** |
| bản bạn sửa → Day 24 v1 | 9 | 2 | 0 | 0 | **1,0** |

Vẽ mới toàn bộ tốn `1 × 11 = 11,0` đơn vị công. Sửa pre-label tiết kiệm được: **`68,2 %`** so với bản nhóm sửa (`1 − 3,5 / 11 = 0,682`) và **`63,6 %`** khi đối chiếu trực tiếp với `day24_v1.csv` (`1 − 4,0 / 11 = 0,636`); sau một lượt sửa nhanh trên 10 box đầu, công lệch còn lại so với bản chuẩn Day 24 v1 giảm từ `4,0` xuống chỉ còn **`1,0`**.

Một lỗi `checks.py` bắt được: **`E3` kích thước ngoài Bảng 4.3** trên box `s02f30:p15` (`pp_id = 14`, `Car` ở cự ly `41,9` m có `l = 3,45` m `< 3,8` m và `h = 1,27` m `< 1,4` m) và **`E2` lệch đáy** trên các box cây/cột ven đường (`p10`, `p13` có `z ≈ -0,18` m, đáy lơ lửng `> 0,6` m trên mặt đường). · Một lỗi nó bỏ sót: **`E6` box ma nhiều điểm trên bụi cây giải phân cách và tự bắt mui xe thu dữ liệu** (`p9` `pp_id = 8` tại `(0,12; -1,30)` m ngay trên mui xe ego có đủ điểm phản xạ nên không bị cờ `< 5` điểm, cùng **`E4` nhầm class `Truck`/xe tải nhẹ thành `Car`** ở `p12` `pp_id = 11` và **`E5` bỏ sót `Cyclist`** bị khuất một phần ở `(-8,40; 14,20)` m).

## 3 box tôi tin

| Frame | box_id | Class | pp_score | Vì sao tin |
|---|---|---|---:|---|
| `s02f30` | `p1` (`pp_id=0`) | Car | 0,97 | Cự ly gần `7,5` m (`x=5,01; y=5,60`), mật độ điểm LiDAR dày đặc rõ chữ L thân xe, kích thước `4,04 × 1,87 × 1,59` m nằm giữa Bảng 4.3, đáy `-1,80` m sát mặt đường. |
| `s02f30` | `p2` (`pp_id=1`) | Car | 0,94 | Cự ly trung bình `21,0` m (`x=4,46; y=-20,54`), xe chạy cùng làn thẳng hướng `yaw = 1,60` rad, kích thước `4,35 × 1,87 × 1,50` m sát chuẩn sedan VF (`4,42 × 1,80 × 1,55` m). |
| `s02f30` | `p3` (`pp_id=2`) | Car | 0,93 | Cự ly `23,6` m (`x=-1,82; y=-23,48`), `pp_score > 0,90`, đám điểm nóc và sườn xe phủ đều từ đáy `-1,77` m tới đỉnh `-0,20` m, giữ nguyên không cần chỉnh. |

## 3 box tôi không tin

| Frame | box_id | Class | pp_score | Vì sao không tin |
|---|---|---|---:|---|
| `s02f30` | `p9` (`pp_id=8`) | Car | 0,39 | Tâm `(0,12; -1,30)` m cách gốc LiDAR `< 1,5` m — lỗi kinh điển của PointPillars tự bắt phản xạ nắp capo/mui xe thu dữ liệu (`E6` box ma). |
| `s02f30` | `p10` (`pp_id=9`) | Cyclist | 0,36 | Nằm trên dải cây xanh lề đường `x = -13,80` m, đáy box `-1,06` m lơ lửng cao hơn mặt đường `~0,65` m (`E6` box ma trên bụi cây/tán lá, `pp_score < 0,45`). |
| `s02f30` | `p15` (`pp_id=14`) | Car | 0,33 | Ở xa `41,9` m điểm LiDAR thưa nên model ước lượng hụt chiều dài và chiều cao (`3,45 × 1,70 × 1,27` m — lỗi `E3` dưới ngưỡng Bảng 4.3), bắt buộc phải kéo lại kích thước. |

Tôi tin model ở **class `Car` trong cự ly `< 30` m có `pp_score ≥ 0,85`** vì trên `s02f30` cả `7/7` box `Car` thỏa điều kiện này đều là xe thật, đúng hướng `yaw`, đúng đáy mặt đường và giữ nguyên được ngay mà không tốn công sửa; ngược lại với `Cyclist`/`Pedestrian` có `pp_score < 0,50` hoặc `Car` ở `< 2,2` m (mui xe ego) và `> 35` m thì tỉ lệ box ma (`E6`) và hụt kích thước (`E3`) rất cao.
