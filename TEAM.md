# TEAM · Day 25

- Mã nhóm: T050
- Lớp: 2B

Mỗi người có một mã vai `P1` … `P5`; dùng đúng mã này trong mọi nhật ký. T4 có 3 vòng, sau mỗi vòng lô chuyển sang người kế tiếp, nên mỗi lô qua 3 người. `lo1` … `lo6` trong bảng là 6 lô; số lô trong ô là lô bạn phụ trách ở vòng đó.

## Thành viên

Mỗi người một dòng. Giữ nguyên cột MSSV vì `labkit` đối chiếu cột này với tên tệp báo cáo cá nhân.

| MSSV        | Họ và tên        | Mã vai | Phần việc |
| ----------- | ---------------- | ------ | --------- |
| 2A202604061 | Đỗ Anh Hoàng     | P1     | Trưởng nhóm — Kế hoạch kiểm định (T2), thông tin nhóm & Chẩn đoán tổng hợp (T6) |
| 2A202603258 | Nguyễn Thành Đạt | P2     | Script đo cả lô (T3) & chạy sửa 4 lô hỏng (T4) |
| 2A202604034 | Đỗ Thị Kim Oanh  | P3     | Nhật ký mở box và sửa (T4), báo cáo lỗi model & 4 phiếu lỗi (T5) |
| 2A202603309 | Nguyễn Hải Nam   | P4     | Đo mốc đối chiếu (T1), Chấm QC 60 box & Bảng quyết định (T6) |

## Chia vòng

**Nhóm 3 người**

| Vòng                   | P1       | P2       | P3       |
| ---------------------- | -------- | -------- | -------- |
| 1 · Đọc báo cáo script | lo1, lo2 | lo3, lo4 | lo5, lo6 |
| 2 · Mở box và sửa      | lo5, lo6 | lo1, lo2 | lo3, lo4 |
| 3 · Xác minh sau sửa   | lo3, lo4 | lo5, lo6 | lo1, lo2 |

**Nhóm 4 người**

| Vòng                   | P1       | P2       | P3       | P4       |
| ---------------------- | -------- | -------- | -------- | -------- |
| 1 · Đọc báo cáo script | lo1, lo2 | lo3, lo4 | lo5      | lo6      |
| 2 · Mở box và sửa      | lo6      | lo1, lo2 | lo3, lo4 | lo5      |
| 3 · Xác minh sau sửa   | lo5      | lo6      | lo1, lo2 | lo3, lo4 |

**Nhóm 5 người**

| Vòng                   | P1       | P2       | P3       | P4  | P5  |
| ---------------------- | -------- | -------- | -------- | --- | --- |
| 1 · Đọc báo cáo script | lo1, lo2 | lo3      | lo4      | lo5 | lo6 |
| 2 · Mở box và sửa      | lo6      | lo1, lo2 | lo3      | lo4 | lo5 |
| 3 · Xác minh sau sửa   | lo5      | lo6      | lo1, lo2 | lo3 | lo4 |

| Vai trò                                                                           | Thành viên |
| --------------------------------------------------------------------------------- | ---------- |
| Phụ trách hướng dẫn: kế hoạch, mã lỗi, luật quyết định, nguyên nhân gốc           | Đỗ Anh Hoàng (P1) |
| Phụ trách script: `batch_checks.py`, `fix_lot.py`                                 | Nguyễn Thành Đạt (P2) |
| Phụ trách nhật ký: nhật ký mở box và sửa, ngân sách, báo cáo lỗi model, phiếu lỗi |            |
| Phụ trách QC: QC ≥ 60 box, `qc.csv`, `decision.md`                                | Nguyễn Hải Nam (P4) |
| Thành viên thứ 5: nhắc giờ, đổi vòng, tên tệp, slide                              |            |

Làm lô nào thì ngồi máy giữ task của lô đó; máy chung giữ đủ 6 lô (xem [RULES](RULES.md)). Mỗi người ghi một quyết định mình đã đổi sau khi mở box, đưa vào slide 4.
