# Quyết định bàn giao · Day 27

Quyết định ở đơn vị nhỏ nhất. Số liệu lấy từ `ket-qua/flags_0N.csv`, `ket-qua/flags_holdout.csv`, `ket-qua/check_report.md` và `ket-qua/qc6.csv`. Người lập: P3 (Trần Thị Ngọc Ánh, Trưởng QC). Các cờ còn chờ xác nhận bằng mắt trên CVAT (P2 ghi `audit_log.csv`); dòng nào bị CVAT bác bỏ sẽ được chuyển về Release và cập nhật lại tệp này.

| Sequence | Đơn vị (camera/track/đoạn) | Quyết định | Con số làm bằng chứng | Điều kiện |
| --- | --- | --- | --- | --- |
| 01 | cam03 từ frame 8 đến 19 | Rework (`SNS`) | Lệch 1,10° ≈ 19 px; xe đỗ 18,7 px, xe chạy 20,5 px; ngoại tham số cam03 trong `calib_log.json` đổi đúng frame 8 | Hiệu chỉnh lại cam03, chạy lại `calib_step`: trung vị < 8,7 px (0,5°) trên frame 8–19 |
| 01 | cam03 frame 0–7 | Release | Trung vị 1,4 px (đỗ) / 2,9 px (chạy) | — |
| 01 | track 3, frame 10–19 | Rework (`LBL`) | l = 4,35 m → 5,44 m (+25 %), size_cv 0,111 | Sửa l về kích thước 3 frame đầu; `size_drift` không còn cờ |
| 01 | phần còn lại (cam01, cam05, 9 track khác) | Release | Trung vị ≤ 2,4 px, size_cv = 0 | — |
| 02 | cả sequence (3 camera, 10 track) | Release | 0 cờ trên 6 luật; lệch theo frame ≤ 4,1 px; hiệu đỗ/chạy ≤ 4,5 px | — |
| 03 | cam05 frame 0–9 | Rework (`SNS`) | Xe chạy 12,5 px, xe đỗ 1,9 px; hồi quy dốc 1,98 px/(m/s), chặn 1,3 px | Đồng bộ lại timestamp ảnh cam05 với LiDAR; hiệu xe chạy − xe đỗ < 5 px trên 20 frame |
| 03 | cam05 frame 10–19 | Hold | Xe chạy 5,0 px so với xe đỗ 2,1 px: dư lệch 2,9 px, dưới ngưỡng nhưng cao hơn cam khác (≤ 1,5 px) | Kiểm lại sau khi đồng bộ frame 0–9; mở 1 lượt CVAT seq03 frame 15 cam05 track 9 (P2) |
| 03 | track 2, frame 6–9 | Rework (`LBL`) | Yaw −3,14 → 0,00 → −3,14 rad (lật 180°) | Đặt lại yaw = −3,14 rad cho frame 6–9 |
| 03 | track 4 và 6, frame 12–19 | Rework (`LBL`) | Nhảy 84 m/s frame 11→12; x đổi 23,0 ↔ 31,5 m | Hoán đổi lại ID từ frame 12; `implied_speed` không còn cờ |
| 03 | phần còn lại (cam01, cam03, 7 track khác) | Release | Trung vị ≤ 2,2 px | — |
| 04 | track 5, frame 0–19 | Rework (`LBL`) | l = 9,50 m (dải xe con 3,0–6,0 m) | Đo lại chiều dài theo điểm LiDAR |
| 04 | track 90, frame 4–11 | Rework (`MDL`) | < 10 điểm LiDAR trong box cả 8 frame (`no_support`); track chỉ sống 8/20 frame, tốc độ 0,0 m/s | Xóa box ma; kiểm tra mô hình tiền gán nhãn đã sinh box này |
| 04 | phần còn lại (3 camera, 9 track khác) | Release | Trung vị ≤ 3,1 px | — |
| 05 (hold-out) | cam01 từ frame 12 đến 19 | Rework (`SNS`) | Lệch 0,75° ≈ 13 px; xe đỗ 13,4 px, xe chạy 12,4 px (không phụ thuộc vận tốc); ngoại tham số cam01 đổi ở frame 12 | Hiệu chỉnh lại cam01; trung vị < 8,7 px trên frame 12–19 |
| 05 (hold-out) | track 3 và 8, frame 15–19 | Rework (`LBL`) | Nhảy 95 và 91 m/s frame 14→15: xe đỗ (x = 18,9 m) và xe chạy (x ≈ 13,6 m) đổi ID | Hoán đổi lại ID từ frame 15 |
| 05 (hold-out) | phần còn lại | Release | cam03, cam05 trung vị ≤ 2,6 px | — |

Mã nguyên nhân: `LBL` (người gán nhãn; box ma chấp nhận cả `MDL`), `MDL` (mô hình tiền gán nhãn / box ma), `SNS` (cảm biến/calib; đồng bộ chấp nhận cả `PRC`), `PRC` (quy trình/xử lý dữ liệu; đồng bộ chấp nhận cả `SNS`).
Hold: ghi rõ cần kiểm gì thêm.
