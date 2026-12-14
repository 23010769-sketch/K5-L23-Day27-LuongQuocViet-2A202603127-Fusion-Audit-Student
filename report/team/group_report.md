# Báo cáo nhóm · Day 27

Người viết: P3 · Trần Thị Ngọc Ánh (Trưởng QC + Điều phối). Các con số lấy từ hồ sơ trong `ket-qua/`; phần nào còn chờ thành viên khác hoàn tất được ghi rõ.

## 1. Thông tin nhóm

- Tên nhóm: Nhóm Tâm - Ánh - Việt
- Nhánh thực hiện: B/C + Xưởng tính năng CVAT (6 luật chuẩn trong `scripts/fusion_checks_l2.py`, bổ sung bảng xe đỗ/xe chạy 12 `cam × seq`, CUSUM, hồi quy `px ~ v` và công cụ `ket-qua/tinh-nang/fusion_triage.py`)
- Danh sách thành viên, MSSV và phân công vai: xem [TEAM.md](../../TEAM.md)

## 2. Tóm tắt ngưỡng và kết quả kiểm định

- Bảng ngưỡng đã khóa tại tag `lock-d27`: xem `ket-qua/thresholds.yaml` (P1 · Việt chốt, giữ `calib_deg: 0.5`).
- Bảng đúng/sai bộ kiểm tra và tách calibration vs đồng bộ: xem `ket-qua/check_report.md` (P2 · Tâm tổng hợp, precision `8/8`, Recall `7/7` họ lỗi).
- Quỹ lượt mở ảnh đã dùng: `12 / 30` lượt trong `ket-qua/audit_log.csv` (`4` lượt `seq01`, `1` lượt `seq02`, `5` lượt `seq03`, `2` lượt `seq04`; còn lại `18` lượt dự phòng cho `sequence_05`).

Với ngưỡng mặc định của 6 luật, seq01–04 cho 8 cờ (seq01: 2, seq02: 0, seq03: 4, seq04: 2), thuộc bốn họ lỗi:

| Họ lỗi | Nơi | Con số |
| --- | --- | --- |
| Calibration | seq01 cam03 từ frame 8 | 1,10°; xe đỗ lệch trung vị 18,7 px, xe chạy 20,5 px (lệch như nhau) |
| Đồng bộ thời gian | seq03 cam05 frame 0–9 | xe chạy 12,5 px, xe đỗ 1,9 px (chỉ xe chạy lệch) |
| Cuboid / ID | seq01 t3 dài thêm 25 % từ frame 10; seq03 t2 lật yaw 180° frame 6–9; seq03 t4↔t6 đổi ID frame 12–19; seq04 t5 dài 9,5 m | `size_drift`, `yaw_flip`, `implied_speed` 84 m/s, `size_plausible` |
| Box ma | seq04 t90 frame 4–11 | < 10 điểm LiDAR trong box, tốc độ 0,0 m/s, chỉ sống 8/20 frame |

Seq02 không có cờ nào: độ lệch theo frame cao nhất 4,1 px, hiệu xe chạy − xe đỗ cao nhất 4,5 px, mọi track size_cv = 0, yaw jump 0°.

## 3. Kết quả sequence kiểm tra (sequence 05)

Chạy một lần sau tag `lock-d27`, không sửa ngưỡng (P1), đồng thời đã dựng sẵn task CVAT `D27-TAV-seq05` (`ID=50`) để kiểm tra trực quan khi cần (trong `18` lượt quỹ còn lại). `ket-qua/flags_holdout.csv` có 3 cờ:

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

Các quyết định trên khớp kết quả kiểm tra 12 lượt trong `ket-qua/audit_log.csv` (seq01–04) và kết quả chạy hold-out sau tag `lock-d27`.

## 5. Tổng hợp đóng góp và phần nâng cao (nếu có)

- Chi tiết đóng góp cá nhân và Exit ticket nằm trong từng tệp `report/team/<MSSV>_<HoTen>.md`.
- P1 Việt (`2A202603127`): `track_health_01..04.csv`, `thresholds.yaml`, `flags_01.csv`, `flags_04.csv`, tag `lock-d27`, `flags_holdout.csv`, task CVAT `D27-TAV-seq05`. P2 Tâm (`2A202603106`): 4 task CVAT `seq01..04`, `flags_02/03.csv`, `audit_log.csv` (`12/30`), `check_report.md` (Nhánh B/C), phần cộng điểm Xưởng tính năng CVAT. P3 Ánh (`03157`): `qc6.csv`, `decision.md`, `group_report.md`, `present.pdf`.
- Có dùng AI hỗ trợ phân tích trên dữ liệu số và mã nguồn (tuyệt đối không đưa ảnh vào). Nhóm kiểm chứng lại toàn bộ con số bằng cách chạy `scripts/fusion_checks_l2.py`, `ket-qua/tinh-nang/fusion_triage.py`, `python -m labkit` và đối chiếu trên CVAT.
- Phần cộng điểm Xưởng tính năng CVAT: xem [ket-qua/cvat_features.md](../../ket-qua/cvat_features.md) và mã chạy thật tại [ket-qua/tinh-nang/fusion_triage.py](../../ket-qua/tinh-nang/fusion_triage.py) (rút từ `240` góc nhìn thô xuống `11/30` lượt định tuyến, ước lượng `-0.90°` và `+215 ms`, giảm điểm outlier giả `seq02` từ `2` xuống `0`).
