# Báo cáo nhóm · Day 27

Người viết: P3 · Trần Thị Ngọc Ánh (Trưởng QC + Điều phối). Các con số lấy từ hồ sơ trong `ket-qua/`; phần nào còn chờ thành viên khác hoàn tất được ghi rõ.

## 1. Thông tin nhóm

- Tên nhóm: Nhóm Tâm - Ánh - Việt
- Nhánh thực hiện: B/C (theo `TEAM.md`): bảng xe đỗ / xe chạy theo camera, CUSUM, hồi quy độ lệch theo tốc độ, recall có mẫu số; có làm Xưởng tính năng CVAT
- Danh sách thành viên, MSSV và phân công vai: xem [TEAM.md](../../TEAM.md)

## 2. Tóm tắt ngưỡng và kết quả kiểm định

- Bảng ngưỡng đã khóa tại tag `lock-d27`: xem `ket-qua/thresholds.yaml` (P1 · Việt chốt, giữ `calib_deg: 0.5`; các giá trị trùng mặc định như `moving_px` 6,0, `v_max_car_ms` 50, mỗi dòng có lý do từ `track_health_01..04.csv`).
- Bảng đúng/sai bộ kiểm tra và tách calibration vs đồng bộ: xem `ket-qua/check_report.md` (P2 · Tâm tổng hợp). Precision tổng **8/8**, không có cờ sai; recall ước lượng **7/7** họ lỗi nhóm xác nhận được.
- Quỹ lượt mở ảnh đã dùng: `17 / 30` lượt (seq01: 4, seq02: 1, seq03: 5, seq04: 2, seq05: 5; tối đa 2 lượt/track), chi tiết trong `ket-qua/audit_log.csv`. Còn 13 lượt dự phòng.

Với ngưỡng đã khóa của 6 luật, seq01–04 cho 8 cờ (seq01: 2, seq02: 0, seq03: 4, seq04: 2), gom thành bốn nhóm (7 họ lỗi):

| Họ lỗi | Nơi | Con số |
| --- | --- | --- |
| Calibration | seq01 cam03 từ frame 8 | 1,10°; xe đỗ track 4 lệch 19,0 px, xe chạy track 7 lệch 21,3 px; CUSUM gãy frame 8; ước lượng xoay −0,90° |
| Đồng bộ thời gian | seq03 cam05 frame 0–9 | xe chạy track 7 lệch 18,4 px, xe đỗ track 5 lệch 0,8 px; dốc +1,98 px/(m/s); ước lượng trễ +215 ms |
| Cuboid / ID | seq01 t3 dài thêm 25 % từ frame 10; seq03 t2 lật yaw 180° frame 6–9; seq03 t4↔t6 đổi ID frame 12–19; seq04 t5 dài 9,5 m | `size_drift`, `yaw_flip`, `implied_speed` 84 m/s, `size_plausible` |
| Box ma | seq04 t90 frame 4–11 | < 10 điểm LiDAR trong box, tốc độ 0,0 m/s, chỉ sống 8/20 frame |

Cả 8 cờ đều được mở xem trên CVAT và đều đúng. Seq02 không có cờ nào; điểm ngoại lai 18,7 px (frame 10, cam03, track 8) đã mở xem và là xe sát camera (1,45 % đường chéo box), nên seq02 sạch thật.

## 3. Kết quả sequence kiểm tra (sequence 05)

Chạy một lần sau tag `lock-d27` (commit `4b33142`), không sửa ngưỡng (P1). Đã dựng task CVAT `D27-TAV-seq05` (`ID=50`) và xác nhận đủ **3/3** cờ trong `ket-qua/flags_holdout.csv` (`checked=yes, correct=yes`) qua `5` lượt trong `ket-qua/audit_log.csv` (dòng 14–18):

- `calib_step` cam01 frame 12–19, 0,75° (≈ 13 px). Xe đỗ lệch 13,4 px, xe chạy 12,4 px nên là calibration, không phải đồng bộ.
- `implied_speed` track 3 (95 m/s) và track 8 (91 m/s) ở frame 14→15: một xe đỗ và một xe chạy đổi ID từ frame 15 đến 19.
- Không có cờ đồng bộ, kích thước hay box ma.

## 4. Quyết định bàn giao và điều kiện

Tổng hợp quyết định theo đơn vị nhỏ nhất (chi tiết trong `ket-qua/qc6.csv` và `ket-qua/decision.md`):

- Release: toàn bộ seq02; seq01 cam03 frame 0–7; seq05 cam01 frame 0–11; mọi track không có cờ.
- Hold: seq03 cam05 frame 10–19 (dư lệch xe chạy 5,0 px so với xe đỗ 2,1 px), kiểm lại sau khi đồng bộ.
- Rework `SNS`: seq01 cam03 từ frame 8 (hiệu chỉnh lại, trung vị < 8,7 px); seq03 cam05 frame 0–9 (đồng bộ lại, hiệu xe chạy − xe đỗ < 6 px); seq05 cam01 từ frame 12 (hiệu chỉnh lại, trung vị < 8,7 px).
- Rework `LBL`: seq01 t3 frame 10–19, seq03 t2 frame 6–9, seq03 t4/t6 frame 12–19, seq04 t5, seq05 t3/t8 frame 15–19.
- Rework `MDL`: box ma seq04 t90 frame 4–11.

Mọi Rework trên cả 5 sequence (`seq01–05`) đều đã có lượt xác nhận trong `ket-qua/audit_log.csv` (`17/30` lượt).

## 5. Tổng hợp đóng góp và phần nâng cao (nếu có)

- Chi tiết đóng góp cá nhân và Exit ticket nằm trong từng tệp `report/team/<MSSV>_<HoTen>.md`.
- P1 Việt (`2A202603127`): `track_health_01..04.csv`, `thresholds.yaml`, `flags_01.csv`, `flags_04.csv`, tag `lock-d27`, `flags_holdout.csv`, task CVAT `D27-TAV-seq05`. P2 Tâm (`2A202603106`): 4 task CVAT `seq01..04`, `flags_02/03.csv`, `audit_log.csv` (`17/30`), `check_report.md` (nhánh B/C), Xưởng tính năng CVAT. P3 Ánh (`2A202603157`): `qc6.csv`, `decision.md`, `group_report.md`, `present.pdf`, điều phối giờ.
- Có dùng AI (Claude) để tính số liệu trên dữ liệu số và mã nguồn, không đưa ảnh vào. Nhóm kiểm lại bằng cách chạy lại lệnh trong `ngay-27/lab-27.md` và đối chiếu trên CVAT.
- Phần cộng điểm Xưởng tính năng CVAT: xem `ket-qua/cvat_features.md` và `ket-qua/tinh-nang/fusion_triage.py` (P2).
