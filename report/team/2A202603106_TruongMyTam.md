# Báo cáo cá nhân — TruongMyTam-2A202603106

## 1. Thông tin thành viên

- Họ tên: Trương Mỹ Tâm
- MSSV: 2A202603106
- Email: -
- Bí danh & vai trò trong nhóm: `P2` — Trưởng nhật ký (`ket-qua/audit_log.csv`, giữ quỹ `<= 30` lượt mở ảnh) + Xác nhận cờ (`sequence_02`, `sequence_03`, tổng hợp `ket-qua/check_report.md`) + Phát triển tính năng cộng điểm Xưởng tính năng CVAT (`ket-qua/cvat_features.md`, `ket-qua/tinh-nang/fusion_triage.py`)

## 2. Phần việc phụ trách và đóng góp cụ thể

- **Ngưỡng đã đề xuất và con số làm căn cứ:**
  - `moving_px: 6.0` — Căn cứ trên 4 sequence thực hành: các camera sạch (`seq01/cam01,05`, `seq02/cam01,03,05`, `seq03/cam01,03`, `seq04/cam01,03,05`) có chênh lệch trung vị `moving - static` chỉ từ `-0.78 px` đến `+1.46 px`, trong khi `seq03/cam05` bị lỗi đồng bộ cho chênh `+7.51 px` toàn đoạn và `9.7 px` tại `frame 0–9`. Ngưỡng `6.0 px` tách rõ đuôi lỗi khỏi nhiễu nền.
  - `yaw_jump_deg: 120` — Toàn bộ track bình thường có `max_yaw_jump_deg = 0.0°`, chỉ duy nhất `seq03/track_id=2` có bước nhảy `180.0°` tại `frame 6` và `-180.0°` tại `frame 10`.
  - `v_max_car_ms: 50` — Xe chạy bình thường ở `seq01–04` đạt tối đa `13.36 m/s`, còn cặp tráo ID `seq03/track_id=4` và `track_id=6` vọt lên `84 m/s` tại `frame 11–12`.
- **Một cờ đã xem và xác nhận trên CVAT:**
  - Trọng tâm phụ trách của P2 là `sequence_03` (`flags_03.csv` gồm 4 cờ đều đã điền `checked=yes, correct=yes`: `moving_only` trên `cam05 f0–9` giá trị `moving-static 9.7 px`; `yaw_flip` trên `track_id=2 f6–9`; hai cờ `implied_speed` trên `track_id=4` và `track_id=6 f11–12` giá trị `84 m/s`) và `sequence_02` (`0` cờ, spot-check sạch tại `f10 cam03 tid=8`).
  - Đã đóng gói `../d27-cvat/seq01..05.zip`, tạo xong 5 task CVAT `D27-TAV-seq01..05` (`ID=46..50`), hoàn tất đối chiếu `17 / 30` lượt trong `ket-qua/audit_log.csv` (gồm `12` lượt cho `seq01–04` và `5` lượt cho hold-out `sequence_05` với `3/3` cờ đúng, còn lại `13` lượt dư).
- **Một lần đổi ý khi thấy số liệu mới:**
  - Khi rà sâu các giá trị ngoại lai của `sequence_02` (vốn báo `0` cờ), thấy `frame 10, cam03, track_id=8` có `residual = 18.7 px` (cao hơn cả ngưỡng cảnh báo thông thường) nên ban đầu nghi ngờ ngưỡng `calib_deg` hoặc `moving_px` đang bỏ lọt lỗi ở `seq02`.
  - Tuy nhiên khi kiểm tra tọa độ box chiếu `[414.9, 540.9, 1361.3, 1416.1]` và đối chiếu detection 2D `[397.4, 544.9, 1354.4, 1440.4]`, nhận ra xe này ở cực gần camera (chiều cao hộp tới `875 px`, đường chéo `1289 px`) nên lệch tâm `18.7 px` chỉ chiếm `1.45%` đường chéo (`IoU > 0.90`). Do đó đổi ý giữ nguyên kết luận `sequence_02` là sequence sạch và bổ sung thước đo `norm_pct = px / diag` + `IoU 2D–3D` vào `fusion_triage.py` (giảm điểm `> 10%` ở `seq02` từ `2` xuống `0`).
- **Dấu hiệu tin nhất để phân biệt calibration và đồng bộ:**
  - So sánh **xe đỗ vs xe chạy** trên cùng camera kèm hồi quy tuyến tính `px = a + b · v` và điểm gãy CUSUM:
    - Ở `sequence_01/cam03`, xe đỗ lệch tới `15.84 px` (ngang xe chạy `13.28 px`), hồi quy có hệ số chặn lớn `a = 13.21 px` nhưng dốc `b = -0.13 ≈ 0`, CUSUM gãy đột ngột tại `frame 8` (`CUSUM_max = 175.0`) → lỗi **calibration** (quét góc cho `-0.90°`).
    - Ở `sequence_03/cam05`, xe đỗ khớp (`2.08 px`), chỉ xe chạy lệch (`9.59 px`, chênh `+7.51 px`), hồi quy có hệ số chặn nhỏ `a = 1.28 px` và hệ số dốc dương rõ `b = +1.98` → lỗi **đồng bộ thời gian** (quét độ trễ cho `+215 ms`).

## 3. Bằng chứng

- [ket-qua/flags_02.csv](../../ket-qua/flags_02.csv): kết quả chạy `fusion_checks_l2.py` trên `sequence_02` (`0` cờ).
- [ket-qua/flags_03.csv](../../ket-qua/flags_03.csv): kết quả chạy `fusion_checks_l2.py` trên `sequence_03` (`4/4` cờ đã xác nhận `checked=yes, correct=yes`: `moving_only`, `yaw_flip`, 2× `implied_speed`).
- [ket-qua/audit_log.csv](../../ket-qua/audit_log.csv): nhật ký quỹ mở ảnh (`17 / 30` lượt đã ghi đủ `track_id`, `reason`, `finding` cho đủ 5 task CVAT `46–50`).
- [ket-qua/check_report.md](../../ket-qua/check_report.md): tổng hợp cờ (precision `8/8`), phân tích sequence sạch `sequence_02`, bảng Nhánh B (xe đỗ/xe chạy đủ 12 `cam × seq`), và phân tích Nhánh C (CUSUM, hồi quy `px ~ v`, Recall `7/7` họ lỗi).
- [ket-qua/cvat_features.md](../../ket-qua/cvat_features.md), [ket-qua/tinh-nang/fusion_triage.py](../../ket-qua/tinh-nang/fusion_triage.py), [ket-qua/tinh-nang/triage_report.html](../../ket-qua/tinh-nang/triage_report.html), [ket-qua/tinh-nang/triage_candidates.csv](../../ket-qua/tinh-nang/triage_candidates.csv): phần cộng điểm Xưởng tính năng CVAT đã chạy thực tế trên `sequence_01..04`.

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Lỗi nhiều khả năng là **lệch đồng bộ thời gian** (time-sync offset giữa camera và LiDAR/nhãn), vì xe đứng yên không đổi vị trí trong khoảng trễ `Δt` nên vẫn khớp, còn xe đang chạy di chuyển thêm `v · Δt` khiến cuboid chiếu bị trượt khỏi thân xe trên ảnh. Mã nguyên nhân gốc chấp nhận: **`SNS`** (cảm biến/trigger) hoặc **`PRC`** (quy trình xử lý/đồng bộ dữ liệu).
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Vì `sequence_05` là tập kiểm tra độc lập (hold-out) dùng để đo khả năng tổng quát hóa của bộ ngưỡng và luật kiểm tra trên dữ liệu chưa từng thấy. Nếu chỉnh ngưỡng sau khi đã xem kết quả `sequence_05` sẽ gây rò rỉ thông tin (data leakage / overfitting lên tập kiểm tra), làm ước lượng hiệu năng không còn trung thực.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: Hai nguyên nhân có thể là: (1) **Nhầm/tráo `track_id` (ID swap)** giữa hai xe khác nhau ở hai frame liên tiếp (như `track_id=4` và `track_id=6` trong `sequence_03` nhảy qua lại `8,5 m` trong `0,1 s` thành `84 m/s`), hoặc (2) **Lỗi vị trí cuboid / sai bước timestamp** (nhảy tọa độ giả hoặc lỗi `Δt` quá nhỏ ở một frame). **Một lượt mở ảnh để phân biệt:** Mở đúng frame có bước nhảy (ví dụ frame sau của cặp frame bị cờ) trên camera nhìn rõ cả khu vực hai xe, quan sát **màu/ID cuboid gắn trên từng thân xe thật và điểm LiDAR**: nếu thấy ID của hai xe đang tráo chỗ cho nhau (mỗi box vẫn khớp một thân xe thật nhưng sai ID) → **ID swap**; nếu thấy một cuboid bị văng ra khoảng trống không có xe thật → **lỗi vị trí box**.
