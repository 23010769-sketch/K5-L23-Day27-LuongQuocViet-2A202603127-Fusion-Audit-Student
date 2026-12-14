# Báo cáo nhóm · Day 27

Người viết: P3 · Trần Thị Ngọc Ánh (Trưởng QC + Điều phối). Các con số lấy từ hồ sơ trong `ket-qua/`; phần nào còn chờ thành viên khác hoàn tất được ghi rõ.

## 1. Thông tin nhóm

- Tên nhóm: Nhóm Tâm - Ánh - Việt
- Nhánh thực hiện: A (chỉ chỉnh ngưỡng, dùng 6 luật có sẵn)
- Danh sách thành viên, MSSV và phân công vai: xem [TEAM.md](../../TEAM.md)

## 2. Tóm tắt ngưỡng và kết quả kiểm định

- Bảng ngưỡng đã khóa tại tag `lock-d27`: xem `ket-qua/thresholds.yaml` (P1 · Việt chốt).
- Bảng đúng/sai bộ kiểm tra và tách calibration vs đồng bộ: xem `ket-qua/check_report.md` (P2 · Tâm tổng hợp).
- Quỹ lượt mở ảnh đã dùng: chờ P2 chốt `audit_log.csv` (dự kiến ≤ 30 lượt: seq01 ≤ 6, seq02 ≤ 7, seq03 ≤ 6, seq04 ≤ 6, seq05 ~5).

Với ngưỡng mặc định của 6 luật, seq01–04 cho 8 cờ (seq01: 2, seq02: 0, seq03: 4, seq04: 2), thuộc bốn họ lỗi:

| Họ lỗi | Nơi | Con số |
| --- | --- | --- |
| Calibration | seq01 cam03 từ frame 8 | 1,10°; xe đỗ lệch trung vị 18,7 px, xe chạy 20,5 px (lệch như nhau) |
| Đồng bộ thời gian | seq03 cam05 frame 0–9 | xe chạy 12,5 px, xe đỗ 1,9 px (chỉ xe chạy lệch) |
| Cuboid / ID | seq01 t3 dài thêm 25 % từ frame 10; seq03 t2 lật yaw 180° frame 6–9; seq03 t4↔t6 đổi ID frame 12–19; seq04 t5 dài 9,5 m | `size_drift`, `yaw_flip`, `implied_speed` 84 m/s, `size_plausible` |
| Box ma | seq04 t90 frame 4–11 | < 10 điểm LiDAR trong box, tốc độ 0,0 m/s, chỉ sống 8/20 frame |

Seq02 không có cờ nào: độ lệch theo frame cao nhất 4,1 px, hiệu xe chạy − xe đỗ cao nhất 4,5 px, mọi track size_cv = 0, yaw jump 0°.

## 3. Kết quả sequence kiểm tra (sequence 05)

Chạy một lần sau tag `lock-d27`, không sửa ngưỡng (P1). `ket-qua/flags_holdout.csv` có 3 cờ:

- `calib_step` cam01 frame 12–19, 0,75° (≈ 13 px). Xe đỗ lệch 13,4 px, xe chạy 12,4 px nên là calibration, không phải đồng bộ.
- `implied_speed` track 3 (95 m/s) và track 8 (91 m/s) ở frame 14→15: một xe đỗ và một xe chạy đổi ID từ frame 15 đến 19.
- Không có cờ đồng bộ, kích thước hay box ma.

## 4. Quyết định bàn giao và điều kiện

Tổng hợp quyết định theo đơn vị nhỏ nhất (chi tiết trong `ket-qua/qc6.csv` và `ket-qua/decision.md`):

- Release: toàn bộ seq02; seq01 cam03 frame 0–7; seq05 cam01 frame 0–11; mọi track không có cờ.
- Rework `SNS`: seq01 cam03 từ frame 8; seq03 cam05 frame 0–9 (đồng bộ); seq05 cam01 từ frame 12. Điều kiện: hiệu chỉnh hoặc đồng bộ lại, trung vị lệch < 8,7 px (0,5°).
- Rework `LBL`: seq01 t3 frame 10–19, seq03 t2 frame 6–9, seq03 t4/t6 frame 12–19, seq04 t5, seq05 t3/t8 frame 15–19.
- Rework `MDL`: box ma seq04 t90 frame 4–11.
- Hold: seq03 cam05 frame 10–19 (xe chạy còn 5,0 px so với xe đỗ 2,1 px), kiểm lại sau khi đồng bộ.

Các quyết định trên dựa trên số đo của script; dòng nào bị lượt mở ảnh CVAT bác bỏ sẽ được sửa trước mốc 135′.

## 5. Tổng hợp đóng góp và phần nâng cao (nếu có)

- Chi tiết đóng góp cá nhân và Exit ticket nằm trong từng tệp `report/team/<MSSV>_<HoTen>.md`.
- P1 Việt: track health, ngưỡng, cờ seq01–05, tag `lock-d27`. P2 Tâm: nhật ký mở ảnh, precision, `check_report.md`. P3 Ánh: `qc6.csv`, `decision.md`, báo cáo nhóm, 5 slide, điều phối giờ.
- Có dùng AI (Claude) để tính số liệu trên dữ liệu số và mã nguồn, không đưa ảnh vào. Nhóm kiểm lại bằng cách chạy lại lệnh trong `ngay-27/lab-27.md` và đối chiếu trên CVAT.
- Chưa làm phần cộng điểm Xưởng tính năng CVAT.
