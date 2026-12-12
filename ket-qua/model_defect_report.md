# Báo cáo lỗi model · Nhóm T050

## 1. Tóm tắt

Trong 6 lô nhận kiểm định (`1 060` box trong bán kính `50` m), nhóm phát hiện **4 lô mắc lỗi cả lô** và **2 lô sạch** (`lo2`, `lo5`): **`lo1`** bị dịch ngang toàn lô `L-XY` khoảng `(+0,35; -0,35)` m (đã sửa bằng `--dx -0.35 --dy 0.35` trên `220` box); **`lo3`** bị quay ngược `180°` riêng trên class `Cyclist` (`L-YAW`, `7/10 = 70,0 %` cặp song song với `Car` trong `8` m ngược hướng, đã sửa bằng `--class Cyclist --dyaw 3.1416` trên `38` box); **`lo4`** bị co kích thước riêng class `Car` còn `0,85×` (`L-SIZE`, trung vị `3,54 × 1,49 × 1,27` m, `0/135` box lọt Bảng 4.3, đã sửa bằng `--class Car --scale-l 1.1765 --scale-w 1.1765 --scale-h 1.1765 --keep-base`); và **`lo6`** bị nâng độ cao toàn lô `L-Z` khoảng `+0,43` m (`Car` lơ lửng `+0,518` m, `Cyclist` `+0,555` m so với mặt đất cục bộ, đã sửa bằng `--dz -0.43` trên `192` box). Sau khi sửa, tổng số cờ box trên cả 6 lô giảm từ **`516` xuống `392`** và `batch_report_sau_sua.json` không còn lô nào bị cảnh báo lỗi cả lô. Phần lỗi còn lại lặp giống nhau trên cả 5 lô xuất từ model PointPillars (`lo1, lo3, lo4, lo5, lo6`) là lỗi nội tại của model: tự bắt mui xe thu dữ liệu ở `< 2,2` m (`30` box `E6`), bắt nhầm bụi cây/dải phân cách thành `Cyclist` (`E6`), không dự đoán được `Truck`/`Bus` (`0` box so với `10` box ở `lo2`, gây `E4`), và ước lượng chiều dài `Car` ngắn hơn chuẩn ~`8 %` (`4,02–4,16` m so với `4,39` m ở `lo2`).

## 2. Lỗi theo class × khoảng cách × batch

Bảng dưới thống kê `số box bị cờ / tổng số box trong dải cự ly (chi tiết mã cờ)` trong bán kính `50` m trên dữ liệu gốc trước sửa (kèm đối chiếu sau sửa ở các lô hỏng), trích từ `ket-qua/flags.csv`, `ket-qua/batch_report.json` và kiểm tra tự bắt xe ego (`r < 2,2` m):

| Batch | Class | < 15 m | 15–30 m | 30–50 m | Nguồn số |
|---|---|---:|---:|---:|---|
| lo1 (trước sửa) | Car | 11/29 (`E2`:9, `E6`:2, ego:6) | 22/55 (`E2`:18, `E3`:1, `E6`:6) | 24/57 (`E2`:23, `E6`:4) | `flags.csv` + `batch_report.json` (`L-XY`) |
| lo1 (sau sửa) | Car | 11/30 (`E2`:10, `E6`:2, ego:6) | 21/54 (`E2`:19, `E3`:1, `E6`:3) | 22/58 (`E2`:22, `E6`:0) | `batch_report_sau_sua.json` (`E6` giảm 12→5) |
| lo1 | Cyclist | 7/9 (`E2`:7) | 23/35 (`E2`:21, `E6`:2) | 8/25 (`E2`:7, `E6`:2) | `flags.csv` (`audit_log.csv` dòng 9: `E6` tán cây) |
| lo1 | Pedestrian | 0/1 (0) | 2/3 (`E2`:2, `E3`:1, `E6`:1) | 4/5 (`E2`:3, `E6`:1) | `flags.csv` |
| lo2 | Car | 1/17 (`E2`:1) | 3/17 (`E2`:3) | 4/27 (`E2`:3, `E3`:1) | `flags.csv` (lô sạch đối chứng, 0 box ego) |
| lo2 | Cyclist | 0/3 (0) | 5/16 (`E2`:4, `E3`:4) | 4/11 (`E2`:1, `E3`:4) | `flags.csv` |
| lo2 | Truck / Bus | 0/3 (0) | 1/3 (`E2`:1) | 1/4 (`E3`:1 trên Bus) | `flags.csv` (lô duy nhất có `Truck`:8, `Bus`:2) |
| lo2 | Pedestrian | 1/3 (`E2`:1) | 0/5 (0) | 1/5 (`E2`:1, `E6`:1) | `flags.csv` |
| lo3 | Car | 11/31 (`E2`:3, `E3`:1, ego:7) | 6/43 (`E2`:5, `E6`:2) | 23/64 (`E2`:22, `E6`:2) | `flags.csv` |
| lo3 (trước → sau) | Cyclist | 4/9 (`E2`:4; ngược yaw) | 5/15 (`E2`:5; ngược yaw) | 6/14 (`E2`:6; ngược yaw) | `batch_report.json` (`L-YAW`: 7/10 → sau sửa 3/10) |
| lo3 | Pedestrian | 0/0 (0) | 1/3 (`E2`:1) | 2/4 (`E2`:1, `E3`:1) | `flags.csv` |
| lo4 (trước sửa) | Car | 17/28 (`E2`:10, `E3`:15, ego:5) | 24/51 (`E2`:14, `E3`:18, `E6`:4) | 24/56 (`E2`:12, `E3`:15, `E6`:5) | `flags.csv` (`L-SIZE`: 48 cờ `E3`, 0% trong Bảng 4.3) |
| lo4 (sau sửa) | Car | 13/28 (`E2`:11, `E3`:0, ego:5) | 15/51 (`E2`:15, `E3`:1, `E6`:3) | 13/56 (`E2`:13, `E3`:0) | `batch_report_sau_sua.json` (`E3` giảm 48→1) |
| lo4 | Cyclist / Ped | 3/4 (`E2`:3) | 10/18 (`E2`:10) | 3/13 (`E2`:3, `E3`:1) | `flags.csv` (`Cyclist` không bị co kích thước) |
| lo5 | Car | 11/29 (`E2`:8, ego:5) | 17/36 (`E2`:13, `E6`:8) | 16/58 (`E2`:15, `E6`:2) | `flags.csv` (lô PointPillars sạch đối chứng) |
| lo5 | Cyclist | 3/4 (`E2`:3; `E6` bụi cây) | 9/24 (`E2`:9; `E6` bụi cây) | 6/21 (`E2`:6) | `flags.csv` + `audit_log.csv` dòng 19, 20, 22 |
| lo5 | Pedestrian | 2/2 (`E2`:2, `E3`:1) | 3/6 (`E2`:3, `E3`:1) | 2/2 (`E2`:2, `E3`:1) | `flags.csv` |
| lo6 (trước sửa) | Car | 30/32 (`E2`:29, `E6`:1, ego:7) | 32/51 (`E2`:32, `E6`:3) | 32/45 (`E2`:30, `E6`:4) | `flags.csv` (`L-Z`: 91/128 box bị cờ `E2`) |
| lo6 (sau sửa) | Car | 14/32 (`E2`:8, `E6`:1, ego:7) | 17/51 (`E2`:16, `E6`:3) | 15/45 (`E2`:13, `E6`:2) | `batch_report_sau_sua.json` (`E2` giảm 91→37) |
| lo6 (trước → sau) | Cyclist / Ped | 9/9 → 5/9 (`E2`) | 27/34 → 21/34 (`E2`) | 8/21 → 9/21 (`E2`) | `flags.csv` vs `batch_report_sau_sua.json` |

**Xu hướng theo khoảng cách:** Ở `< 15` m, lỗi nặng chủ yếu là box tự bắt mui xe ego (`5–7` box `Car`/lô ở `r < 2,2` m). Ở `15–30` m, lỗi tập trung ở `Cyclist` bắt nhầm dải cây phân cách (`200–600` điểm LiDAR nhưng `z` cao hơn mặt đường `0,3–0,7` m nên kéo theo cờ `E2`). Ở `30–50` m, mật độ tia LiDAR thưa khiến độ dốc mặt đường xa dao động mạnh (`E2` tăng lên `22–30` box/lô) và kích thước xe ở xa bị ước lượng hụt.

## 3. Nguyên nhân gốc

| Batch | Nguyên nhân (nhãn / model / cảm biến / quy trình) | Bằng chứng |
|---|---|---|
| lo1 | `cảm biến` (lệch gốc tọa độ extrinsic XY hoặc `quy trình` đổi hệ trục) | Cả `Car` (`-0,35; +0,35` m), `Cyclist` (`-0,40; +0,35` m) và `Pedestrian` cùng lệch ngang một vector không đổi `~0,50` m trên mọi frame, kể cả vị trí box phản xạ mui xe ego (`s01f29` lệch đúng `(-0,3536; +0,3536)` m so với bản Day 14). |
| lo2 | Không có lỗi cả lô (`L-NONE`) | Đáy box sát mặt đất (`Car +0,079` m, `Cyclist +0,116` m), kích thước `Car` chuẩn `4,39 × 1,83 × 1,56` m, có đủ `Truck`/`Bus`, `5/5` box soi vòng 2–3 đều `OK`. |
| lo3 | `quy trình` (hoặc hậu xử lý `model` cộng nhầm `+π` vào góc yaw của riêng class `Cyclist`) | Chỉ riêng class `Cyclist` bị lật đầu–đuôi `180°` (`7/10 = 70,0 %` cặp song song ngược hướng; `s03f45:p2`, `s05f24:p9`), trong khi `Car` cùng frame (`s03f14:p19`, `s04f59:p12`) vẫn đúng hướng mặt trước. |
| lo4 | `quy trình` (hoặc anchor/hậu xử lý `model` nhân nhầm hệ số `0,85×` giữ cố định đáy cho riêng `Car`) | Chỉ riêng `Car` (`n = 135`) bị co đều cả 3 cạnh về `3,540 × 1,486 × 1,274` m (`= 0,85×` các lô khác) trong khi đáy `z − h/2 = -1,699` m vẫn chạm mặt đường và `Cyclist` cùng lô (`1,901 × 0,684 × 1,769` m) hoàn toàn bình thường. |
| lo5 | Không có lỗi cả lô (`L-NONE`); chỉ có lỗi lẻ của `model` | Các thống kê cả lô trùng khớp nhóm đối chứng, nhưng tồn tại lỗi nội tại của PointPillars: box ma `E6` trên bụi cây (`s05f19:p23`, `s01f18:p13`), tự bắt mui xe ego (`5` box `< 2,2` m), thiếu class `Truck`/`Bus`. |
| lo6 | `cảm biến` (sai độ cao lắp đặt LiDAR `z` hoặc `quy trình` dịch trục `z` `+0,43` m) | Mọi class trong lô cùng bay cao khỏi mặt đất cục bộ một lượng gần bằng nhau: `Car +0,518` m, `Cyclist +0,555` m (so với `+0,05…+0,14` m ở các lô sạch), hạ `--dz -0.43` đưa toàn bộ lô về sát mặt đường. |

## 4. So với Day 24

- **Khác biệt giữa lỗi người gán (Day 24) và lỗi model (Day 25):** Ở Day 24 (và task gốc Day 13 `D13-2A202604061`), lỗi của người gán mang tính **ngẫu nhiên theo từng người/từng thao tác chuột**: ví dụ vô tình xoay nghiêng mặt phẳng cuboid (`roll/pitch ≠ 0`, như `shape 5569` trong Job 28 làm `fetch-job` từ chối xuất), vẽ biên box rộng tay quá mức (`Car` rộng `2,1–2,2` m) hoặc bỏ sót xe ở rìa xa do mỏi mắt. Ngược lại, lỗi của PointPillars ở Day 25 có tính **hệ thống và lặp lại theo cấu trúc hình học**: model không bao giờ tạo `roll/pitch ≠ 0`, nhưng lại đồng loạt tự bắt phản xạ mui xe ego (`30` box ở `< 2,2` m trên cả 5 lô PointPillars), bắt nhầm mọi bụi cây có kích thước trụ đứng `~1,8 × 0,7` m thành `Cyclist`, và ép mọi xe tải nhỏ/van về kích thước anchor `Car` (`~4,04 × 1,73 × 1,50` m).
- **Hai điểm yếu giống nhau giữa nhóm ở Day 24 và model ở đây:**
  1. **Nhầm hướng đầu–đuôi `180°` (`E1`) trên vật thể nhỏ/xa khi không đối chiếu camera:** Ở Day 24 người gán nhìn đám điểm LiDAR đối xứng dễ đặt ngược mặt trước của `Cyclist` hoặc ô tô đỗ xa; model PointPillars cũng nhiễu hướng đầu–đuôi trên `Cyclist` (`23–48 %` cặp ở các lô sạch và `70 %` khi bị lỗi hậu xử lý ở `lo3`) vì đặc trưng pillar BEV khó phân biệt bánh trước với bánh sau.
  2. **Sai độ cao đáy `E2` và hụt chiều dài `E3` ở cự ly xa `30–50` m hoặc vật bị che khuất:** Khi xe ở xa chỉ còn vài tia LiDAR quét trúng đuôi xe, cả người gán ở Day 24 lẫn model (ví dụ `s02f30:p15` dài chỉ `3,45` m ở `41,9` m) đều có xu hướng co box ôm mỗi cụm điểm nhìn thấy thay vì suy luận đủ chiều dài thật của xe, đồng thời đặt lệch đáy khi mặt đường dốc.

## 5. Chưa xem

- **Các box ngoài bán kính ngang `50` m** (`31` box ở `lo2` và `1` box ở `lo1` trước sửa) không được đưa vào thống kê `batch_checks.py` và mẫu QC theo đúng quy ước `MAX_RANGE = 50` m của bài lab.
- **Tỉ lệ bỏ sót vật thật (`E5` — false negative) trên toàn bộ 36 frame:** Với ngân sách `40` lượt mở box (nhóm dùng `31` lượt) và `60` box QC chỉ rút trên danh sách box đã có sẵn, nhóm chỉ đếm chính xác được `E5` trên frame đối chiếu T1 (`s02f30` thiếu `1 Cyclist`) và quan sát lân cận các box đã mở, chưa quét hết 7 góc camera của toàn bộ 36 frame để thống kê recall tuyệt đối của `Pedestrian`, `Truck` và `Bus`.
- **Thuộc tính `occluded` (`E8`):** Toàn bộ `1 092` box trong 6 tệp `prelabel.json` đều để `occluded = null` (`0` khi đẩy lên CVAT); nhóm chưa chấm riêng mức độ che khuất từng phần cho các xe nối đuôi ở `30–50` m.
