# Báo cáo nhóm · Day 27

## 1. Thông tin nhóm

- Tên nhóm: nhóm Ánh – Tâm – Việt (mã nhóm bổ sung theo coach)
- Nhánh thực hiện: B (thêm luật `floating`, `no_det_match` và bảng độ lệch xe đỗ / xe chạy theo camera; có thêm hồi quy độ lệch theo tốc độ của nhánh C)
- Danh sách thành viên, MSSV và phân công vai: xem [TEAM.md](../../TEAM.md)

## 2. Tóm tắt ngưỡng và kết quả kiểm định

- Bảng ngưỡng đã khóa tại tag `lock-d27`: xem `ket-qua/thresholds.yaml`. Đổi so với mặc định: `moving_px` 6,0 → 5,0 (nhiễu cao nhất của sequence sạch 02 là 4,5 px) và `v_max_car_ms` 50 → 40 (xe thật nhanh nhất 14,1 m/s, nhảy ID 84 m/s). Các ngưỡng còn lại giữ nguyên vì phân bố của 41 track đã tách rõ.
- Bảng đúng/sai bộ kiểm tra và tách calibration vs đồng bộ: xem `ket-qua/check_report.md`. 10 cờ trên seq01–04 (01: 2, 02: 0, 03: 4, 04: 4).
- Quỹ lượt mở ảnh đã dùng: `0 / 30` lượt tại thời điểm viết báo cáo (kế hoạch 18 lượt cho seq01–04 và 12 lượt cho seq05 nằm trong `ket-qua/check_report.md`; nhật ký `ket-qua/audit_log.csv` cập nhật khi xem trên CVAT).

Bốn họ lỗi tìm được bằng số liệu:

| Họ lỗi | Nơi | Con số |
| --- | --- | --- |
| Calibration | seq01 cam03 từ frame 8 | 1,10°; xe đỗ 18,7 px ≈ xe chạy 20,5 px |
| Đồng bộ thời gian | seq03 cam05 frame 0–9 | xe chạy 12,5 px, xe đỗ 1,9 px; dốc 1,98 px/(m/s) |
| Cuboid / ID | seq01 t3 size drift (+25 %), seq03 t2 yaw lật 180°, seq03 t4↔t6 đổi ID, seq04 t5 dài 9,5 m | xem `check_report.md` |
| Box ma | seq04 t90 frame 4–11 | < 10 điểm LiDAR, không có detection 2D trên 2 camera |

## 3. Kết quả sequence kiểm tra (sequence 05)

Chạy một lần sau khi khóa ngưỡng ở tag `lock-d27`, không sửa ngưỡng. `ket-qua/flags_holdout.csv` có 3 cờ:

- `calib_step` cam01 frame 12–19, 0,75° (≈ 13 px). Xe đỗ lệch 13,4 px, xe chạy 12,4 px nên là calibration, không phải đồng bộ.
- `implied_speed` track 3 (95 m/s) và track 8 (91 m/s) ở frame 14→15: một xe đỗ và một xe chạy đổi ID từ frame 15 đến 19.
- Không có cờ đồng bộ, kích thước hay box ma trên seq05.

## 4. Quyết định bàn giao và điều kiện

Tổng hợp quyết định theo đơn vị nhỏ nhất (chi tiết trong `ket-qua/qc6.csv` và `ket-qua/decision.md`):

- Release: toàn bộ seq02; seq01 cam03 frame 0–7; seq05 cam01 frame 0–11; mọi track không có cờ.
- Rework `SNS`: seq01 cam03 từ frame 8, seq03 cam05 frame 0–9 (đồng bộ), seq05 cam01 từ frame 12.
- Rework `LBL`: seq01 t3 frame 10–19, seq03 t2 frame 6–9, seq03 t4/t6 frame 12–19, seq04 t5, seq05 t3/t8 frame 15–19.
- Rework `MDL`: box ma seq04 t90 frame 4–11.
- Hold: seq03 cam05 frame 10–19, dư lệch xe chạy 5,0 px so với xe đỗ 2,1 px, chờ kiểm lại sau khi đồng bộ.

## 5. Tổng hợp đóng góp và phần nâng cao (nếu có)

- Chi tiết đóng góp cá nhân và Exit ticket nằm trong từng tệp `report/team/<MSSV>_<HoTen>.md`.
- Nhánh B: hai luật mới trong `scripts/fusion_checks_l2.py`. `floating` không bắn cờ nào trên seq01–05 (đáy cuboid trong −1,90 … −1,71 m). `no_det_match` xác nhận box ma seq04 t90 từ phía camera (2 cờ, cam01 và cam05) mà không cờ sai trên 4 sequence còn lại.
- Có dùng AI (Claude) để chạy script và tính số liệu trên dữ liệu số và mã nguồn, không đưa ảnh vào. Nhóm kiểm lại bằng cách chạy lại lệnh trong `ngay-27/lab-27.md` và đối chiếu bằng mắt trên CVAT theo kế hoạch mở ảnh.
- Chưa làm phần cộng điểm Xưởng tính năng CVAT.
