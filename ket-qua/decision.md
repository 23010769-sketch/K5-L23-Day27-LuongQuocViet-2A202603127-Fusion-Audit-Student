# Quyết định bàn giao · Day 27

Người lập: P3 (Trần Thị Ngọc Ánh, Trưởng QC). Bằng chứng: `ket-qua/flags_0N.csv`, `ket-qua/flags_holdout.csv` (`3/3` cờ xác nhận đúng), `ket-qua/check_report.md`, `ket-qua/audit_log.csv` (`17/30` lượt: `12` lượt seq01–04 + `5` lượt seq05) và `ket-qua/qc6.csv`. "Dòng N" là số dòng trong `audit_log.csv` (tính cả dòng tiêu đề).

| Sequence | Đơn vị (camera/track/đoạn) | Quyết định | Con số làm bằng chứng | Điều kiện |
| --- | --- | --- | --- | --- |
| 01 | cam03 từ frame 8 đến 19 | Rework (`SNS`) | `calib_step` 1,10°; xe đỗ track 4 lệch 19,0 px từ frame 8 (1,2 px ở frame 7), xe chạy track 7 lệch 21,3 px (dòng 2–4); CUSUM gãy đúng frame 8; ước lượng xoay −0,90° | Hiệu chỉnh lại ngoại tham số cam03, chạy lại `calib_step`: trung vị < 8,7 px (0,5°) trên frame 8–19 |
| 01 | cam03 frame 0–7 | Release | Xe đỗ track 4 khớp 1,2 px ở frame 7 (dòng 2) | — |
| 01 | track 3, frame 10–19 | Rework (`LBL`) | l = 4,35 m → 5,44 m (+25 %), xác nhận trên cam01 frame 14 (dòng 5) | Sửa l về 4,35 m; `size_drift` không còn cờ |
| 01 | phần còn lại (cam01, cam05, 9 track khác) | Release | cam01/cam05 trung vị ≤ 2,44 px; size_cv = 0 | — |
| 02 | cả sequence (3 camera, 10 track) | Release | 0 cờ trên 6 luật; điểm ngoại lai 18,7 px (frame 10, cam03, track 8) đã mở xem: xe sát camera, chỉ 1,45 % đường chéo box (dòng 6) | — |
| 03 | cam05 frame 0–9 | Rework (`SNS`) | Xe chạy track 7 lệch 18,4 px, xe đỗ track 5 lệch 0,8 px ở frame 0 (dòng 7–8); dốc hồi quy +1,98 px/(m/s), chặn 1,28 px; ước lượng trễ +215 ms | Đồng bộ lại timestamp ảnh cam05 với LiDAR; hiệu xe chạy − xe đỗ < 6 px trên 20 frame |
| 03 | cam05 frame 10–19 | Hold | Xe chạy 5,0 px so với xe đỗ 2,1 px, dưới ngưỡng nhưng cao hơn camera khác (chênh ≤ 1,5 px); chưa mở ảnh đoạn này | Kiểm lại sau khi đồng bộ frame 0–9; dùng 1 lượt CVAT frame 15 cam05 xe chạy |
| 03 | track 2, frame 6–9 | Rework (`LBL`) | Yaw −180° → 0° → −180°, xác nhận trên cam01 frame 7 (dòng 9) | Đặt lại yaw = −180° cho frame 6–9 |
| 03 | track 4 và 6, frame 12–19 | Rework (`LBL`) | Nhảy 84 m/s frame 11→12; x đổi 23,0 ↔ 31,5 m, xác nhận trên cam03 và cam01 frame 12 (dòng 10–11) | Hoán đổi lại ID từ frame 12; `implied_speed` không còn cờ |
| 03 | phần còn lại (cam01, cam03, 7 track khác) | Release | cam01/cam03 trung vị ≤ 2,23 px | — |
| 04 | track 5, frame 0–19 | Rework (`LBL`) | l = 9,50 m (dải xe con 3,0–6,0 m), xác nhận trên cam01 frame 9 (dòng 12) | Đo lại chiều dài theo điểm LiDAR |
| 04 | track 90, frame 4–11 | Rework (`MDL`) | 0 điểm LiDAR trong box, không có detection 2D khớp (dòng 13); track chỉ sống 8/20 frame, tốc độ 0,0 m/s | Xóa box ma; soát mô hình tiền gán nhãn đã sinh box này |
| 04 | phần còn lại (3 camera, 9 track khác) | Release | Trung vị ≤ 3,08 px | — |
| 05 (hold-out) | cam01 từ frame 12 đến 19 | Rework (`SNS`) | `calib_step` 0,75° ≈ 13 px; xe đỗ track 4 khớp `2,9 px` ở frame 11 rồi lệch `14,6 px` từ frame 12; xe chạy track 7 lệch `11,5 px` ở frame 14 (dòng 14–16) | Hiệu chỉnh lại ngoại tham số cam01, chạy lại `calib_step`: trung vị < 8,7 px (0,5°) trên frame 12–19 |
| 05 (hold-out) | track 3 và 8, frame 15–19 | Rework (`LBL`) | `implied_speed` 95 và 91 m/s ở frame 14→15: track 3 nhảy từ xe đỗ sang xe chạy (cam03 frame 15, dòng 17) và track 8 nhảy ngược lại (cam05 frame 15, dòng 18) | Hoán đổi lại ID giữa track 3 và track 8 từ frame 15 đến 19; `implied_speed` không còn cờ |
| 05 (hold-out) | cam01 frame 0–11, cam03, cam05, 8 track khác | Release | Trung vị ≤ 2,62 px; xe đỗ track 4 khớp `2,9 px` ở frame 11 (dòng 14) | — |

Mã nguyên nhân: `LBL` (người gán nhãn; box ma chấp nhận cả `MDL`), `MDL` (mô hình tiền gán nhãn / box ma), `SNS` (cảm biến/calib; đồng bộ chấp nhận cả `PRC`), `PRC` (quy trình/xử lý dữ liệu; đồng bộ chấp nhận cả `SNS`).
Hold: ghi rõ cần kiểm gì thêm (`seq03 cam05 frame 10–19` giữ Hold chờ kiểm lại sau khi đồng bộ frame 0–9). Seq05 đã xác nhận 5 lượt trong `audit_log.csv` (dòng 14–18).
