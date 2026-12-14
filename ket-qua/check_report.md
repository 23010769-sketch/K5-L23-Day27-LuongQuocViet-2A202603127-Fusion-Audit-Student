# Bảng đúng/sai của bộ kiểm tra · Day 27

Ngưỡng: `ket-qua/thresholds.yaml` (nhánh B, 8 luật). Cờ: `ket-qua/flags_01..04.csv`.
Cột "Đã xem / Đúng / Sai" được điền sau khi mở ảnh trên CVAT theo kế hoạch ở cuối tệp; trước khi xem, precision ghi `0/0`.

| Luật | Sequence | Cờ báo | Đã xem | Đúng | Sai | Precision (đúng/đã xem) | Ghi chú |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| calib_step | 01 | 1 | 0 | 0 | 0 | 0/0 | cam03 frame 8–19, 1,10° (≈ 19 px); ngoại tham số cam03 trong `calib_log.json` đổi đúng ở frame 8 |
| moving_only | 03 | 1 | 0 | 0 | 0 | 0/0 | cam05 frame 0–9, xe chạy − xe đỗ = 9,7 px (trung vị) |
| size_plausible | 04 | 1 | 0 | 0 | 0 | 0/0 | track 5, l = 9,50 m suốt frame 0–19 (dải xe con 3,0–6,0 m) |
| size_drift | 01, 03 | 2 | 0 | 0 | 0 | 0/0 | seq01 track 3: l 4,35 → 5,44 m (+25 %) từ frame 10; seq03 track 2: `yaw_flip` frame 6–9 (yaw −3,14 → 0,00 → −3,14 rad) |
| implied_speed | 03 | 2 | 0 | 0 | 0 | 0/0 | track 4 và 6 nhảy 84 m/s ở frame 11→12: hai xe đỗ đổi ID (x = 23,0 ↔ 31,5 m) từ frame 12 đến 19 |
| no_support | 04 | 1 | 0 | 0 | 0 | 0/0 | track 90, frame 4–11: < 10 điểm LiDAR trong box, tốc độ 0,0 m/s, chỉ sống 8/20 frame |
| floating (B) | 01–04 | 0 | 0 | 0 | 0 | 0/0 | đáy cuboid ở −1,90 … −1,71 m cho mọi track, không track nào lệch > 0,3 m so với mặt đất −1,8 m |
| no_det_match (B) | 04 | 2 | 0 | 0 | 0 | 0/0 | track 90 frame 4–11 chiếu vào cam01 và cam05 nhưng không có detection 2D nào trong 120 px: camera cũng không thấy box ma |

Tổng: 10 cờ trên 4 sequence (seq01: 2, seq02: 0, seq03: 4, seq04: 4).

Sequence sạch (nếu có) và ngưỡng đã chỉnh vì nó:

Sequence 02 không có cờ nào. Nhóm kiểm xem ngưỡng có quá lỏng không: trên seq02 độ lệch trung vị theo frame cao nhất là 4,1 px (cam03 frame 18, 0,23°), hiệu xe chạy − xe đỗ cao nhất 4,5 px (cam03 frame 1) và không kéo dài ≥ 3 frame; mọi track có size_cv = 0, yaw jump = 0°, vận tốc tức thời ≤ 13,6 m/s. Vì vậy seq02 sạch thật chứ không phải do ngưỡng lỏng. Seq02 là lý do nhóm hạ `moving_px` từ 6,0 xuống 5,0 chứ không xuống thấp hơn: 4,5 px là nhiễu cao nhất của sequence sạch, đặt 5,0 vẫn không bắn cờ trên seq02 mà bắt chắc hơn đoạn cuối của lỗi đồng bộ seq03 (frame 11 có hiệu 5,8 px).

Phân biệt đồng bộ và calibration: xe đỗ track 1 lệch 1,0 px (frame 0) và xe chạy track 7 lệch 3,0 px (frame 0) trên cam03 seq01 trước bước nhảy; từ frame 8–19 xe đỗ lệch trung vị 18,7 px và xe chạy 20,5 px trên cam03, tức lệch như nhau không phụ thuộc tốc độ, nên đây là **calibration** (`SNS`). Ngược lại trên cam05 seq03 frame 0–9, xe đỗ lệch trung vị 1,9 px còn xe chạy lệch 12,5 px (frame 0–4: 15,2 px), nên đây là **đồng bộ thời gian** (`SNS`/`PRC`); từ frame 10–19 xe chạy còn 5,0 px so với xe đỗ 2,1 px.

## Bảng nhánh B · Độ lệch trung vị xe đỗ / xe chạy theo camera (px)

Xe chạy = track có tốc độ trung vị > `moving_speed_ms` = 1,0 m/s. Hệ số dốc là hồi quy độ lệch theo tốc độ track (px cho mỗi m/s): dốc ≈ 0 và chặn lớn là calibration, dốc dương rõ là đồng bộ.

| Seq | Camera | Xe đỗ | Xe chạy | Chặn (px) | Dốc (px/(m/s)) | Đọc |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| 01 | cam01 | 2,4 | 2,0 | 2,8 | −0,00 | khớp |
| 01 | cam03 (frame 0–7) | 1,4 | 2,9 | | | khớp |
| 01 | cam03 (frame 8–19) | 18,7 | 20,5 | 13,2* | −0,13 | **calibration** |
| 01 | cam05 | 2,4 | 2,2 | 2,7 | 0,00 | khớp |
| 02 | cam01 | 1,7 | 2,3 | 2,1 | 0,06 | khớp |
| 02 | cam03 | 1,6 | 3,1 | 2,1 | 0,11 | khớp |
| 02 | cam05 | 2,1 | 2,5 | 2,5 | 0,03 | khớp |
| 03 | cam01 | 2,2 | 1,7 | 2,8 | −0,04 | khớp |
| 03 | cam03 | 2,1 | 2,2 | 2,2 | 0,04 | khớp |
| 03 | cam05 (frame 0–9) | 1,9 | 12,5 | 1,3* | 1,98 | **đồng bộ** |
| 03 | cam05 (frame 10–19) | 2,1 | 5,0 | | | còn dư lệch, dưới ngưỡng |
| 04 | cam01 | 2,6 | 2,1 | 4,1 | −0,08 | khớp |
| 04 | cam03 | 1,8 | 2,9 | 2,3 | 0,09 | khớp |
| 04 | cam05 | 3,1 | 2,3 | 4,0 | −0,12 | khớp |

\* Chặn và dốc tính trên cả 20 frame của camera đó.

## Kế hoạch mở ảnh (quỹ 30 lượt, chưa dùng lượt nào)

Mỗi dòng là một lượt mở ảnh trên CVAT. Trưởng nhật ký (P3) chép từng dòng vào `ket-qua/audit_log.csv` khi đã xem và ghi `finding` thật thấy trên ảnh, rồi Người chạy lệnh điền `checked`, `correct` vào dòng cờ tương ứng. 18 lượt cho seq01–04, giữ 12 lượt cho seq05.

| # | Seq | Frame | Cam | Track | Luật | Mục đích |
| --: | --- | --: | --- | --: | --- | --- |
| 1 | 01 | 7 | cam03 | 7 | calib_step | mốc trước bước nhảy: hộp xe chạy còn ôm thân xe? |
| 2 | 01 | 8 | cam03 | 7 | calib_step | xe chạy sau bước nhảy: hộp dời ~20 px? |
| 3 | 01 | 12 | cam03 | 2 | calib_step | xe đỗ cũng dời cùng hướng, cùng khoảng ~19 px? |
| 4 | 01 | 9 | cam01 | 3 | size_drift | độ dài trước khi trôi (l = 4,35 m) |
| 5 | 01 | 12 | cam01 | 3 | size_drift | độ dài sau khi trôi (l = 5,44 m): hộp thừa đuôi? |
| 6 | 02 | 10 | cam03 | 7 | (kiểm sạch) | xe chạy trên sequence sạch có khớp? |
| 7 | 03 | 2 | cam05 | 1 | moving_only | xe đỗ khớp trên cam05 |
| 8 | 03 | 2 | cam05 | 9 | moving_only | xe chạy: hộp trễ sau thân xe? |
| 9 | 03 | 15 | cam05 | 9 | moving_only | lỗi đồng bộ có còn ở cuối sequence? |
| 10 | 03 | 5 | cam01 | 2 | yaw_flip | hướng trước khi lật |
| 11 | 03 | 7 | cam01 | 2 | yaw_flip | hướng sau khi lật (đầu ↔ đuôi) |
| 12 | 03 | 11 | cam01 | 4 | implied_speed | vị trí track 4 trước nhảy (x = 23,0 m) |
| 13 | 03 | 12 | cam01 | 4 | implied_speed | track 4 sang xe ở x = 31,5 m: đổi ID? |
| 14 | 03 | 12 | cam03 | 6 | implied_speed | xác nhận chiều ngược lại của đổi ID |
| 15 | 04 | 5 | cam01 | 5 | size_plausible | hộp dài 9,5 m so với xe thật |
| 16 | 04 | 6 | cam01 | 90 | no_support, no_det_match | box ma: có xe nào trên ảnh không? |
| 17 | 04 | 9 | cam05 | 90 | no_det_match | box ma trên camera thứ hai |
| 18 | 04 | 3 | cam01 | 1 | (kiểm sạch) | xe đỗ cạnh box ma khớp |
