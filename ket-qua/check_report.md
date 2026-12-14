# Bảng đúng/sai của bộ kiểm tra · Day 27

*(Kết quả kiểm định trên `sequence_01`–`sequence_04` với ngưỡng đã khóa trong `ket-qua/thresholds.yaml` (tag `lock-d27`), đã đối chiếu và xác nhận trên 4 task CVAT `D27-TAV-seq01..04` [`ID=46..49`] với `12 / 30` lượt trong `ket-qua/audit_log.csv`; giữ lại `18` lượt dự phòng cho hold-out `sequence_05`.)*

## 1. Bảng tổng hợp cờ theo luật (`sequence_01`–`sequence_04`)

| Luật | Sequence | Cờ báo | Đã xem | Đúng | Sai | Precision (đúng/đã xem) | Ghi chú |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| calib_step | sequence_01 | 1 | 1 | 1 | 0 | 1/1 | `cam03`, frame 8–19, `1.10 deg` (giữ mốc 0,5°; ước lượng góc lệch `-0.90°`, `audit_log` dòng 2–4) |
| moving_only | sequence_03 | 1 | 1 | 1 | 0 | 1/1 | `cam05`, frame 0–9, `moving-static 9.7 px` (ước lượng độ trễ `+215 ms`, `audit_log` dòng 7–8) |
| size_plausible | sequence_04 | 1 | 1 | 1 | 0 | 1/1 | `track_id=5`, frame 0–19, `l=9.50 w=1.77 h=1.50` (vượt `[3.0, 6.0]`, `audit_log` dòng 12) |
| size_drift | sequence_01 | 1 | 1 | 1 | 0 | 1/1 | `track_id=3`, frame 10–19, `25% vs first frames` (`l` nhảy `4.35 -> 5.44 m`, `audit_log` dòng 5) |
| yaw_flip | sequence_03 | 1 | 1 | 1 | 0 | 1/1 | `track_id=2`, frame 6–9, `heading jump > threshold` (yaw `-180° -> 0° -> -180°`, `audit_log` dòng 9) |
| implied_speed | sequence_03 | 2 | 2 | 2 | 0 | 2/2 | `track_id=4` & `track_id=6`, nhảy `84 m/s` ở frame 11→12; hai track tráo ID từ frame 12 đến hết frame 19 (track 4 ở x = 31,5 m suốt f12–19; xác nhận cặp ID swap `4 <-> 6`, `audit_log` dòng 10–11) |
| no_support | sequence_04 | 1 | 1 | 1 | 0 | 1/1 | `track_id=90`, frame 4–11, `< 10 pts` (`0` điểm LiDAR trong box, box ma, `audit_log` dòng 13) |

- **Tổng kết xác nhận cờ:** `8/8` cờ đúng (precision tổng `8/8`, `0` cờ sai); tổng quỹ đã dùng `12/30` lượt (`4` lượt `seq01`, `1` lượt `seq02` spot-check, `5` lượt `seq03`, `2` lượt `seq04`; sau đó dùng thêm `5` lượt cho `sequence_05`, tổng `17/30`, còn `13` lượt).
- **Hold-out `sequence_05` (sau tag `lock-d27`):** `3/3` cờ đúng (`audit_log` dòng 14–18). `calib_step` cam01 f12–19: xe đỗ track 4 khớp 2,9 px ở f11 rồi lệch 14,6 px từ f12, xe chạy track 7 lệch 11,5 px ở f14, lệch như nhau nên là calibration (`SNS`). `implied_speed` track 3 và 8: tráo ID từ f15 đến f19 (`LBL`).

## 2. Đánh giá sequence sạch (`sequence_02`)

- `sequence_02` cho **0 cờ** trên cả 6 luật (`flags_02.csv`).
- Độ lệch trung vị xe đỗ và xe chạy trên cả 3 camera đều thấp và đồng thuận: `cam01` (`1.70` / `2.31 px`), `cam03` (`1.60` / `3.06 px`), `cam05` (`2.07` / `2.50 px`). Không có bước nhảy CUSUM (`CUSUM_max = 0.0` ở cả 3 camera).
- **Lý do giữ nguyên ngưỡng (không bị quá lỏng):** Có một điểm ngoại lai cục bộ tại `frame 10, cam03, track_id=8` với `residual = 18.7 px`, nhưng kiểm tra hình chiếu `[414.9, 540.9, 1361.3, 1416.1]` cho thấy xe ở rất gần xe thu dữ liệu (kích thước box trên ảnh tới `946 × 875 px`, đường chéo `1289 px`), nên sai số tâm `18.7 px` chỉ tương đương `1.45%` đường chéo (`norm <= 10%` ở toàn bộ `sequence_02`: `0` điểm vượt ngưỡng chuẩn hóa, `IoU` thấp nhất toàn sequence là `0.816`, trung vị `0.954`). Nếu hạ `moving_px` xuống quá thấp sẽ gây cờ giả ở các xe sát camera; vì vậy bộ ngưỡng hiện tại phù hợp và giữ lại được độ sạch của `sequence_02`.

## 3. Phân biệt đồng bộ thời gian và calibration (Nhánh B · đủ 12 camera × sequence)

Phân biệt dựa trên hai nhóm xe (đứng yên `speed <= 1.0 m/s` và đang chạy `speed > 1.0 m/s`):
- **Calibration (`sequence_01`, `cam03`, frame 8–19):** Từ frame 8 trở đi, cả xe đỗ (`15.8–30.3 px` tại các frame lỗi) và xe chạy (`11.8–24.7 px`) đều lệch cùng một hướng; riêng `frame 8–19` cho ước lượng xoay `-0.90°` đưa trung vị xe đỗ về `2.24 px`. Kết luận: lệch calibration (`SNS`), **không** phụ thuộc vận tốc.
- **Đồng bộ thời gian (`sequence_03`, `cam05`, frame 0–9):** Toàn bộ sequence trên `cam05`, xe đỗ khớp (`trung vị 2.08 px`), trong khi xe chạy lệch mạnh (`trung vị toàn đoạn 9.59 px`, riêng `frame 0–9` đạt `8.8–15.5 px`, chênh `moving - static = 9.7 px`). Quét dịch thời gian `Δt` trên xe chạy cho kết quả `+215 ms` giúp giảm trung vị lệch xe chạy xuống `2.49 px`. Kết luận: lệch đồng bộ (`SNS`/`PRC`).

| Sequence | Camera | Xe đỗ trung vị (px) | Xe chạy trung vị (px) | Chênh `moving - static` (px) | Chẩn đoán |
| --- | --- | ---: | ---: | ---: | --- |
| sequence_01 | cam01 | 2.41 | 2.01 | -0.40 | Sạch (đồng thuận) |
| sequence_01 | cam03 | 15.84 | 13.28 | -2.57 | Lệch calibration (`f8–19`, ước lượng `-0.90°`) |
| sequence_01 | cam05 | 2.44 | 2.15 | -0.29 | Sạch (đồng thuận) |
| sequence_02 | cam01 | 1.70 | 2.31 | +0.61 | Sạch (đồng thuận) |
| sequence_02 | cam03 | 1.60 | 3.06 | +1.46 | Sạch (đồng thuận) |
| sequence_02 | cam05 | 2.07 | 2.50 | +0.43 | Sạch (đồng thuận) |
| sequence_03 | cam01 | 2.19 | 1.71 | -0.48 | Sạch (đồng thuận) |
| sequence_03 | cam03 | 2.05 | 2.23 | +0.17 | Sạch (đồng thuận) |
| sequence_03 | cam05 | 2.08 | 9.59 | +7.51 | Lệch đồng bộ (`f0–9`, ước lượng `+215 ms`) |
| sequence_04 | cam01 | 2.58 | 2.09 | -0.50 | Sạch (đồng thuận) |
| sequence_04 | cam03 | 1.79 | 2.92 | +1.12 | Sạch (đồng thuận) |
| sequence_04 | cam05 | 3.08 | 2.31 | -0.78 | Sạch (đồng thuận) |

## 4. Nhánh C · CUSUM, Hồi quy độ lệch theo tốc độ và Recall có mẫu số

### 4.1. Phát hiện điểm gãy CUSUM (baseline 5 frame đầu, `slack = 2.0 px`)

- `sequence_01 / cam03`: `CUSUM_max = 175.0 px`, điểm gãy chính xác tại **frame 8** (chuỗi CUSUM từ `f0`–`f7` giữ `0.0`, sang `f8` tăng lên `15.7` và tăng đơn điệu tới `175.0` ở `f19`).
- Toàn bộ 11 tổ hợp `camera × sequence` còn lại có `CUSUM_max <= 0.3 px` (không có bước nhảy calibration).

### 4.2. Hồi quy tuyến tính `px = a + b · v`

| Sequence | Camera | Hệ số chặn `a` (px) | Hệ số dốc `b` (px / (m/s)) | `R²` | Ý nghĩa tách lỗi |
| --- | --- | ---: | ---: | ---: | --- |
| sequence_01 | cam03 | 13.21 | -0.13 | 0.005 | `a` lớn (`13.21 px`), `b ≈ 0`: lệch không phụ thuộc tốc độ → **Calibration** |
| sequence_03 | cam05 | 1.28 | +1.98 | 0.244 | `a` nhỏ (`1.28 px`), `b` dương mạnh (`+1.98`): tăng theo tốc độ → **Đồng bộ** |
| 10 cam×seq còn lại | cam01/03/05 | 2.06–4.10 | -0.12..+0.11 | 0.000–0.071 | `a` thấp, `b ≈ 0`: khớp ổn định |

### 4.3. Recall có mẫu số (`seq01`–`seq04`)

- Đã xác nhận đủ **7/7 họ lỗi** (tổng `8/8` cờ đúng qua `12` lượt trong `ket-qua/audit_log.csv`):
  1. `sequence_01 / cam03` (`f8–19`): `calib_step`
  2. `sequence_01 / track_id=3` (`f10–19`): `size_drift`
  3. `sequence_03 / cam05` (`f0–9`): `moving_only`
  4. `sequence_03 / track_id=2` (`f6–9`): `yaw_flip`
  5. `sequence_03 / track_id=4 & 6` (bước nhảy `f11→12`, tráo ID `f12–19`): `implied_speed` (cặp ID swap)
  6. `sequence_04 / track_id=5` (`f0–19`): `size_plausible`
  7. `sequence_04 / track_id=90` (`f4–11`): `no_support`
- Recall ước lượng **`7/7`** lỗi, mỗi lỗi một họ (calibration, đồng bộ, size drift, yaw lật, đổi ID, kích thước phi lý, box ma); mẫu số là số lỗi nhóm tự xác nhận bằng mắt nên đây chỉ là ước lượng. Precision tổng **`8/8`**.

## 5. Minh bạch sử dụng công cụ hỗ trợ (`RULES.md`)

- Chỉ chạy phân tích trên dữ liệu số học (`labels.json`, `calib_log.json`, `detections_2d.json`, `lidar/*.pcd`) và mã nguồn; **không** đưa bất kỳ ảnh camera nào vào AI.
- Mọi con số trong báo cáo này đều được kiểm chứng lại bằng cách chạy trực tiếp `scripts/fusion_checks_l2.py` và `ket-qua/tinh-nang/fusion_triage.py` trên dữ liệu cục bộ.
