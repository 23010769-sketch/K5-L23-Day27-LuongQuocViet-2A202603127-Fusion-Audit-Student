# Báo cáo cá nhân — LuongQuocViet-2A202603127

## 1. Thông tin thành viên

- Họ tên: Lương Quốc Việt
- MSSV: 2A202603127
- Email: -
- Bí danh & vai trò trong nhóm: `P1` — Người chạy lệnh (`labkit --health`, `fusion_checks_l2.py`, `build_cvat_task.py`, `push_cvat_labels.py`, xuất `flags_01.csv`, `flags_04.csv`, `flags_holdout.csv`, gắn tag `lock-d27`) + Trưởng guideline (chốt `ket-qua/thresholds.yaml` kèm `# lý do:`)

## 2. Phần việc phụ trách và đóng góp cụ thể

- **Ngưỡng đã đề xuất và con số làm căn cứ (từ `track_health_01..04.csv`):**
  - `calib_deg: 0.5` — giữ nguyên tiêu chí lô bắt buộc (`~8,7 px` tại tâm ảnh với `fx = 1000 px`).
  - `size_cv: 0.05` — trong 41 track của `seq01–04`, 38 track có `size_cv = 0.0000`, 2 track tráo ID ở `seq03` có `0.0208`–`0.0210`, duy nhất `seq01/track_id=3` đạt `0.1111` (ngưỡng `2 × 0.05 = 10%` tách sạch mức trôi `+25%`).
  - `moving_speed_ms: 1.0` — phân bố tốc độ tách rõ 2 cụm: 25 xe đỗ `0.00–0.75 m/s` và 16 xe chạy `6.77–13.36 m/s`.
  - `calib_min_frames: 3` — nhiễu ngẫu nhiên chỉ lẻ 1 frame, còn `seq01/cam03` lệch liên tiếp 12 frame (`f8–19`) và `seq03/cam05` lệch 10 frame (`f0–9`).
  - `v_max_car_ms: 50` và `no_support_frames: 3` — xe chạy bình thường tối đa `13.36 m/s` (cặp ID swap vọt `84 m/s`), và mọi xe thật có `>= 344` điểm LiDAR/frame so với `0` điểm suốt 8 frame ở `seq04/track_id=90`.
- **Cờ phụ trách kiểm định & kết quả chạy hold-out sau `lock-d27`:**
  - Trên `sequence_01` (`flags_01.csv`): `calib_step` trên `cam03` từ `f8–19` (`1.10 deg`) và `size_drift` trên `track_id=3` từ `f10–19` (`+25%` từ `4.35 m` lên `5.44 m`); cả 2 cờ đều đã xác nhận `checked=yes, correct=yes` trên CVAT.
  - Trên `sequence_04` (`flags_04.csv`): `size_plausible` trên `track_id=5` (`l = 9.50 m`) và `no_support` trên `track_id=90` (`f4–11`, `< 10 pts`), cả 2 đều `checked=yes, correct=yes`.
  - Sau khi commit và đẩy tag `lock-d27`, chạy một lần duy nhất trên `sequence_05` (`flags_holdout.csv`) với bộ ngưỡng đã khóa, thu được 3 cờ: `calib_step` ở `cam01 f12–19` (`0.75 deg`) và cặp `implied_speed` ở `track_id=3` (`95 m/s`) & `track_id=8` (`91 m/s`) tại `f14–15`.
- **Một lần đổi ý khi thấy số liệu mới:**
  - Khi đọc `track_health_03.csv`, thấy `track_id=4` (`size_cv = 0.0208`) và `track_id=6` (`size_cv = 0.0210`) nhỉnh hơn mức `0.0000` của 38 track sạch, ban đầu cân nhắc hạ `size_cv` xuống `0.01` để bắt thêm.
  - Khi kiểm tra chuỗi frame thì phát hiện `track_id=4` và `track_id=6` thực chất là cặp **ID swap** tại `f11–12` (`implied_speed = 84 m/s`) giữa hai xe có chiều dài gần nhau (`4.42 m` và `4.48 m`). Nếu hạ `size_cv` sẽ biến lỗi tráo ID thành cờ giả `size_drift`, nên đổi ý giữ nguyên `size_cv: 0.05`.
- **Dấu hiệu tin nhất để phân biệt calibration và đồng bộ:**
  - Kiểm tra cả nhóm xe đỗ và xe chạy trên cùng camera: lỗi **calibration** (`seq01/cam03` từ `f8`) làm cả xe đỗ (`~18–28 px`) và xe chạy (`~20–24 px`) lệch giống nhau theo bước nhảy từ frame gãy; ngược lại lỗi **đồng bộ** (`seq03/cam05 f0–9`) giữ xe đỗ khớp (`~0.8–2.1 px`) và chỉ làm xe chạy trượt theo vận tốc (`dốc +1.98 px/(m/s)`).

## 3. Bằng chứng

- [ket-qua/track_health_01.csv](../../ket-qua/track_health_01.csv) .. [ket-qua/track_health_04.csv](../../ket-qua/track_health_04.csv): bảng sức khỏe 41 track trên 4 sequence thực hành.
- [ket-qua/thresholds.yaml](../../ket-qua/thresholds.yaml): chốt đủ 6 ngưỡng bắt buộc kèm `# lý do:` từ phân bố số liệu, giữ nguyên `calib_deg: 0.5`.
- [ket-qua/flags_01.csv](../../ket-qua/flags_01.csv) & [ket-qua/flags_04.csv](../../ket-qua/flags_04.csv): xuất cờ và điền `checked=yes, correct=yes` khớp với [ket-qua/audit_log.csv](../../ket-qua/audit_log.csv).
- Tag Git `lock-d27` tại mốc khóa ngưỡng trước khi giải nén và chạy `sequence_05` ra [ket-qua/flags_holdout.csv](../../ket-qua/flags_holdout.csv).

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Nhiều khả năng là **lệch đồng bộ thời gian** (camera và LiDAR/nhãn không khớp mốc thời gian), vì xe đứng yên không đổi vị trí trong khoảng lệch `Δt` nên vẫn ôm khít, còn xe đang chạy dịch chuyển thêm quãng đường `v · Δt` tạo sai số chiếu tỷ lệ với tốc độ. Mã nguyên nhân: **`SNS`** hoặc **`PRC`**.
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Để bảo đảm `sequence_05` giữ đúng vai trò tập kiểm tra độc lập (hold-out). Nếu điều chỉnh ngưỡng sau khi thấy kết quả `sequence_05`, bộ ngưỡng bị tinh chỉnh theo tập kiểm tra (data leakage), khiến kết quả đánh giá không phản ánh khả năng bắt lỗi trên dữ liệu mới.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: Hai nguyên nhân thường gặp là: (1) **Tráo `track_id` (ID swap)** giữa hai xe ở hai frame liên tiếp, hoặc (2) **Lỗi vị trí cuboid / sai khoảng thời gian `Δt`** làm tâm hộp nhảy vọt giả tạo. **Một lượt mở ảnh để phân biệt:** mở frame ngay sau bước nhảy trên camera quan sát được cả vùng xe xuất hiện, kiểm tra trực tiếp nhãn `track_id` gắn trên từng xe: nếu hai xe thật vẫn có hộp ôm đúng thân xe nhưng đổi mã `track_id` cho nhau thì là **ID swap**; nếu thấy một hộp nhảy ra khoảng trống không có xe thì là **lỗi đặt hộp**.

