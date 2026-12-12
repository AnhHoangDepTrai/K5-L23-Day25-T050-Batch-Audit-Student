# Kế hoạch kiểm định · Nhóm T050

Lớp L2B · người giữ kế hoạch: P1 · máy chung chạy script: P2. Lúc lập kế hoạch nhóm mới xem số box theo class và danh sách frame (`python check_setup.py --data data --counts`):

| Lô | Frame | Car | Cyclist | Pedestrian | Truck | Bus |
|---|---:|---:|---:|---:|---:|---:|
| lo1 | 6 | 142 | 69 | 9 | 0 | 0 |
| lo2 | 6 | 82 | 34 | 14 | 11 | 4 |
| lo3 | 6 | 138 | 38 | 7 | 0 | 0 |
| lo4 | 6 | 135 | 30 | 5 | 0 | 0 |
| lo5 | 6 | 123 | 49 | 10 | 0 | 0 |
| lo6 | 6 | 128 | 59 | 5 | 0 | 0 |

Chỉ Car (≥ 82 box/lô) và Cyclist (≥ 30 box/lô) luôn đủ box để kết luận lỗi cả lô (ngưỡng cỡ mẫu `n ≥ 12` box trong bán kính 50 m). Các lớp có dưới 12 box/lô chỉ ghi làm bằng chứng phụ và đưa lỗi lẻ vào phiếu lỗi.

## 1. Giả thuyết (≥ 3, mỗi giả thuyết có cách bác bỏ)

- **H1 (L-Z):** Có lô mà đáy box của mọi class bị nâng hoặc hạ cùng một lượng, vì lỗi cả lô thường là một phép dịch z áp cho cả lô. **Bác bỏ** nếu trung vị (đáy box − mặt đất quanh box) của Car và Cyclist ở mọi lô đều nằm trong ±0,35 m, và chênh giữa các lô không quá 0,15 m.
- **H2 (L-SIZE):** Có lô mà Car bị co hoặc giãn đều theo một hệ số. **Bác bỏ** nếu ở mọi lô, trung vị dài, rộng, cao của Car nằm trong Bảng 4.3, tỉ lệ Car nằm trong Bảng 4.3 ≥ 0,30, và các lô lệch nhau không quá 5 %.
- **H3 (L-XY):** Có lô mà box lệch ngang so với đám điểm LiDAR theo cùng một hướng. **Bác bỏ** nếu phép dịch chung (dx, dy) làm Car và Cyclist ôm nhiều điểm nhất có độ lớn < 0,25 m, hoặc làm số điểm trong box tăng < 15 %.
- **H4 (L-YAW):** Có lô mà Cyclist bị quay ngược 180°. **Bác bỏ** nếu trên các cặp song song (`< 45°` hoặc `> 135°`, loại xe cắt ngang ngã tư `45°–135°`) với Car gần nhất trong 8 m, tỉ lệ Cyclist lệch yaw > 135° ≤ 60 % (cần ≥ 10 cặp song song), và 2 lần xem camera không thấy Cyclist nào ngược hướng.
- **H5 (lỗi lẻ, không phải lỗi cả lô):** Box ma (E6) và box sai class (E4) rải rác ở mọi lô với tỉ lệ gần nhau. **Bác bỏ** (tức là có lỗi cả lô dạng L-OTHER) nếu một lô có tỉ lệ E6 cao gấp hơn 2 lần trung vị của các lô khác.

## 2. Thống kê sẽ tính (script)

| Chỉ số | Theo class | So với | Ngưỡng cảnh báo |
|---|---|---|---|
| Trung vị đáy box (z − h/2) | Car, Cyclist, Pedestrian | đáy tham chiếu trong README (Car −1,74 …) | chỉ là bằng chứng phụ, vì mặt đường mỗi cảnh chênh nhau tới ±0,4 m |
| Trung vị (đáy box − `ctx.ground_z`) | mọi class (kết luận khi n ≥ 12) | các lô khác, 0 m | \|trung vị\| > 0,35 m → L-Z |
| Trung vị dài/rộng/cao, tỉ lệ nằm trong Bảng 4.3 | mọi class (kết luận khi n ≥ 12) | Bảng 4.3, các lô khác | tỉ lệ trong bảng < 0,30, hoặc ≥ 2 trung vị nằm ngoài bảng → L-SIZE |
| Lệch tâm box so với tâm điểm trong box (`ctx.points_in`) và phép dịch chung tốt nhất (dò lưới ±0,6 m) | Car, Cyclist | 0, các lô khác | \|dịch\| ≥ 0,25 m, số điểm tăng ≥ 15 % và hai class dịch giống nhau (≤ 0,15 m) → L-XY |
| Tỉ lệ Cyclist quay ngược (> 135°) trên cặp song song với Car gần nhất trong 8 m (`ctx.neighbors`) | Cyclist | các lô khác | > 60 % với ≥ 10 cặp song song → nghi L-YAW, phải xem camera ≥ 2 lần |
| Tỉ lệ box bị cảnh báo theo mã E2, E3, E6 | mọi class | các lô khác | gấp > 2 lần trung vị các lô → xem thêm |

## 3. Ngân sách 40 lần mở box

| Batch | T1 đã mở | Vòng 2 | Vòng 3 | Dự phòng | Tổng |
|---|---:|---:|---:|---:|---:|
| lo1 | 0 | 3 | 2 | 2 | 7 |
| lo2 | 0 | 3 | 2 | 1 | 6 |
| lo3 | 0 | 3 | 2 | 2 | 7 |
| lo4 | 0 | 3 | 2 | 1 | 6 |
| lo5 | 0 | 4 | 2 | 1 | 7 |
| lo6 | 0 | 3 | 2 | 2 | 7 |
| **Cộng** | 0 | 19 | 12 | 9 | **40** |

T1 đo trên frame Day 24, không thuộc 6 lô hôm nay, nên không tốn lượt.

Cách rút box: ở mỗi lô, vòng 2 mở các box bị cảnh báo nặng nhất của đúng class bị nghi (có nhiều điểm, ở gần dưới 30 m). Lô có cờ mở tối đa 3 box để xác nhận. Lô không có cờ mở 2–3 box ngẫu nhiên với `random.seed("T050")`, trong đó có ít nhất 1 Cyclist để kiểm hướng. Vòng 3 mở lại 2 box **khác** sau khi sửa để xác minh.

## 4. Khi nào dừng, khi nào kết luận

- Script cảnh báo một batch: mở tối đa 3 box, xem góc nhìn bên (side view) và camera để xác nhận trước khi sửa cả batch.
- Coi batch không có lỗi hàng loạt khi không rule nào vượt ngưỡng và 2–3 box mở ngẫu nhiên không cùng một lỗi. Vẫn mở ngẫu nhiên 2 box để tránh bỏ sót.
- Kết luận là lỗi hàng loạt khi chỉ số vượt ngưỡng trên một class có ≥ 12 box, lệch rõ so với ≥ 3 lô khác, và ≥ 2/3 box mở ra thấy cùng một lỗi. Sau khi sửa, chỉ số phải về khoảng của các lô khác thì mới giữ phép sửa, không thì hoàn tác.
- Lệch giống nhau ở mọi lô (ví dụ Car ngắn hơn 4,42 m ở cả 6 lô) là lỗi của model: ghi vào `model_defect_report.md`, không sửa cả lô.

## 5. Thay đổi sau khóa (ghi giờ và lý do)

- thay đổi 15:25: tinh chỉnh `batch_rule_yaw` chỉ tính tỉ lệ ngược hướng trên các cặp `Cyclist–Car` song song (`< 45°` hoặc `> 135°`, loại xe cắt ngang ngã tư `45°–135°`) và nâng ngưỡng `batch_rule_base` từ `0,30` m lên `0,35` m (cỡ mẫu `n ≥ 12`) vì xe cắt ngang ở giao lộ làm loãng tỉ lệ `lo3` (`7/17` so với `7/10`) và làn xe đạp/vỉa hè cao hơn mặt đường nhựa phân vị 5 khoảng `0,15–0,31` m.
- thay đổi 16:05: ở vòng 2, `P5` mở `4` box tại `lo5` (dùng `1` lượt từ quỹ dự phòng `9` lượt; tổng cả nhóm dùng `31/40` lượt, còn dư `9` lượt dự phòng) vì cần mở thêm `1` box `Cyclist` (`s01f18:p13`) trên camera để xác nhận các box `Cyclist` bất thường ở `lo5` đều là lỗi lẻ bắt nhầm bụi cây (`E6`) của model chứ không phải lỗi cả lô.
