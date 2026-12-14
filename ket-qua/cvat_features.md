# Xưởng tính năng CVAT · Nhóm Tâm - Ánh - Việt (Phần P2)

Chỉ ghi số tổng hợp. Không dán ảnh, ảnh chụp màn hình hay nhãn gốc.

## Nhật ký chỗ đau khi dùng CVAT

| # | Đang làm gì | Tốn bao nhiêu (click / giây / frame phải lướt) | Mong CVAT làm gì | Bản trả phí có chưa? |
| --- | --- | --- | --- | --- |
| 1 | Tìm frame bắt đầu lệch calibration / đồng bộ trên `sequence_01` và `sequence_03` | Phải lướt qua 20 frame × 3 camera = 60 góc nhìn mỗi sequence (~60–120 click/seq) | Hiện bản đồ nhiệt độ lệch trung vị (xanh/vàng/đỏ) theo frame × camera ngay trên thanh timeline | có (Reports & analytics bản Enterprise) |
| 2 | Đối chiếu `flags_03.csv` với job 3D trong CVAT Community | Mỗi cờ phải tự gõ số frame, bật tắt 3 cửa sổ camera và tự tìm đúng `track_id` (~12–18 click/cờ) | Tự xếp hạng danh sách ứng viên đáng mở nhất theo quỹ 30 lượt và nhảy thẳng tới `(frame, cam, track_id)` | có một phần (Automatic QA bản trả phí) |
| 3 | Phân biệt lỗi calibration vs đồng bộ khi thấy hộp chiếu bị lệch trên ảnh | Phải mở đồng thời cả xe đỗ và xe chạy ở nhiều frame, tự ước lượng bằng mắt (~4–6 lượt mở ảnh/camera) | Tự tách xe đỗ vs xe chạy, ước lượng góc lệch (°) hoặc độ trễ (ms) để người duyệt chỉ kiểm 1 cặp đại diện | không |
| 4 | Đánh giá cờ outlier ở mép/gần camera (`sequence_02`, `cam03`, frame 10, `track_id=8`) | Tốn 1 lượt mở ảnh nghi ngờ vì residual thô vọt lên `18.7 px` dù box cực lớn | Tính thêm độ lệch chuẩn hóa theo đường chéo box và IoU 2D–3D để không báo động giả với xe sát camera | không |

## Thẻ 1 · Bộ định tuyến lượt mở ảnh & Đèn tín hiệu 4 trong 1 (`Fusion Triage & Auto-Diagnosis`)

| Mục | Nội dung |
| --- | --- |
| Nguồn | Chỗ đau số 1, 2, 3, 4 trong nhật ký + lỗi thật trên `sequence_01..04` |
| Lỗi thật hoặc chỗ đau hôm nay | `sequence_01 / cam03 / f8–19` (calib `1.10°`, CUSUM gãy tại `f8`), `sequence_03 / cam05 / f0–9` (đồng bộ `moving-static = 9.7 px`), cùng 240 góc nhìn thô nếu lướt tay cả 4 sequence |
| Họ lỗi | calibration / đồng bộ / thao tác CVAT / tiết kiệm quỹ mắt người |
| Người gán nhãn đang khổ ở đâu | Phải lướt mù hàng chục frame và 3 camera mà không biết từ frame nào lỗi bắt đầu hay camera nào đang lệch theo tốc độ |
| Hành vi mong muốn trong CVAT | Khi nạp sequence 3D kèm `calib` và `detections_2d`, CVAT tô màu đèn tín hiệu `frame × cam`, ước lượng ngay góc lệch/độ trễ và gợi ý danh sách lượt mở tối ưu trong quỹ 30 lượt để người duyệt chỉ mở đúng điểm trọng tâm |
| CVAT hiện có | Từ v2.84.0 đã chiếu cuboid 3D lên ảnh ngữ cảnh `cam01`, `cam03`, `cam05` |
| Còn thiếu | Chưa có lưới đèn tín hiệu, chưa tự tách xe đỗ/xe chạy, chưa có Audit Router giới hạn ngân sách (`cvat#11396`, thiếu analytics ở bản Community) |
| Tier | ⭐⭐⭐ + 🃏 (ghép 4 ý tưởng: Đèn tín hiệu + Bác sĩ/Ước lượng góc & trễ + Thước đo đồng thuận 2D–3D + Bộ định tuyến ngân sách) |

## Thẻ 2 · Thước đo đồng thuận 2D–3D chuẩn hóa kích thước box

| Mục | Nội dung |
| --- | --- |
| Nguồn | Chỗ đau số 4 + `sequence_02 / track_id=8 / cam03 / frame 10` |
| Lỗi thật hoặc chỗ đau hôm nay | `sequence_02 / cam03 / f10 / track_id=8` có residual thô `18.7 px` (cao hơn cả ngưỡng cảnh báo) dù box có kích thước `[414.9, 540.9, 1361.3, 1416.1]` (`946 × 875 px`, IoU 2D–3D `> 0.90`, sai số tâm chỉ `1.45%` đường chéo) |
| Họ lỗi | calibration / đồng bộ / ghost / nhiễu hình chiếu gần camera |
| Người gán nhãn đang khổ ở đâu | Nhìn residual pixel tuyệt đối dễ tưởng nhầm xe sát camera bị lệch calib và tốn lượt mở ảnh kiểm tra sequence sạch |
| Hành vi mong muốn trong CVAT | Khi so sánh cuboid chiếu với detection 2D, công cụ báo thêm `IoU 2D–3D` và `px / đường chéo box`, để người duyệt bỏ qua ngay các xe quá gần có IoU cao |
| CVAT hiện có | Chiếu cuboid lên ảnh để nhìn trực quan, chưa tự tính IoU với detection 2D |
| Còn thiếu | Liên kết song song 2D–3D (`cvat#6417`) và cảnh báo theo tỷ lệ box |
| Tier | ⭐⭐ |

## Thẻ 3 · Kiểm tra nhất quán Track (Chống lật hướng & ID Swap tức thời)

| Mục | Nội dung |
| --- | --- |
| Nguồn | Lỗi nhãn thật trên `sequence_03` (`track_id=2, 4, 6`) và `sequence_01` (`track_id=3`) |
| Lỗi thật hoặc chỗ đau hôm nay | `sequence_03 / track_id=2 / f6–9` (`yaw` lật `180°`), `sequence_03 / track_id=4, 6 / f12–19` (bước nhảy f11→12, `implied_speed = 84 m/s`, nhảy vị trí `x: 23.0 m <-> 31.5 m`), `sequence_01 / track_id=3 / f10–19` (`size_drift 25%`, `l: 4.35 -> 5.44 m`) |
| Họ lỗi | yaw lật / ID swap / size drift |
| Người gán nhãn đang khổ ở đâu | Trong chế độ Standard 3D của CVAT, hộp lật `180°` hoặc tráo ID giữa 2 xe giống nhau rất khó nhận ra khi chỉ xem từng frame rời |
| Hành vi mong muốn trong CVAT | Khi lưu hoặc chuyển frame, CVAT cảnh báo ngay nếu `yaw` nhảy `> 120°`, kích thước lệch `> 10%` hoặc tốc độ ngụ ý `> 50 m/s`, kèm nút gợi ý đảo `yaw ± 180°` / đổi lại `track_id` |
| CVAT hiện có | Cho phép sửa thuộc tính track và cuboid từng frame |
| Còn thiếu | Kiểm tra vật lý/liên frame tự động và nhiều khung nhìn tham chiếu (`cvat#5227`) |
| Tier | ⭐ / ⭐⭐ |

## Thẻ 4 · Bộ phát hiện Box ma & Kích thước phi lý (`No-Support & Size Guard`)

| Mục | Nội dung |
| --- | --- |
| Nguồn | Lỗi nhãn thật trên `sequence_04` (`track_id=5` và `track_id=90`) |
| Lỗi thật hoặc chỗ đau hôm nay | `sequence_04 / track_id=90 / f4–11` (`0` điểm LiDAR bên trong cuboid suốt 8 frame liên tiếp); `sequence_04 / track_id=5 / f0–19` (`l=9.50 m` cho nhãn `Car`) |
| Họ lỗi | ghost / kích thước sai lớp |
| Người gán nhãn đang khổ ở đâu | Box tiền gán nhãn không có điểm LiDAR dễ bị bỏ sót khi bị che khuất hoặc nằm ngoài vùng quan sát chính |
| Hành vi mong muốn trong CVAT | Khi cuboid `Car` chứa `< 10` điểm LiDAR (đã trừ mặt đường) trong `>= 3` frame hoặc kích thước ngoài `[3.0, 6.0] m`, CVAT gắn cờ cảnh báo trực tiếp trên danh sách object |
| CVAT hiện có | Hiển thị số điểm trong hộp khi chọn thủ công hoặc tô màu point cloud |
| Còn thiếu | Bộ đếm điểm tự động theo ngưỡng và cảnh báo ngay trên bản Community |
| Tier | ⭐⭐ |

---

## Tính năng đã làm thật: thẻ số 1 (`Fusion Triage & Auto-Diagnosis`)

**Chạy lại (≤ 5 dòng, từ gốc repo):**

```bash
python ket-qua/tinh-nang/fusion_triage.py --data data --thresholds ket-qua/thresholds.yaml --out ket-qua/tinh-nang/triage_report.html --csv ket-qua/tinh-nang/triage_candidates.csv
```

**Đầu ra:**
- `ket-qua/tinh-nang/triage_report.html`: mở bằng trình duyệt web bất kỳ; hiển thị KPI tổng, bảng bác sĩ xe đỗ/xe chạy, hồi quy `px ~ v`, điểm gãy CUSUM, ước lượng góc calib (`°`) / độ trễ (`ms`), lưới đèn tín hiệu `frame × camera` và bảng lượt mở ưu tiên.
- `ket-qua/tinh-nang/triage_candidates.csv`: danh sách `11` lượt mở ảnh ưu tiên nhất tuân thủ chặt ngân sách `<= 30` tổng, `<= 3` lượt/track, `<= 10` lượt/sequence.

**Số đo trước / sau:**

| Sequence | Trước (cách cũ của nhóm) | Sau (có tính năng) | Ghi chú |
| --- | --- | --- | --- |
| 01 | 60 góc nhìn (`20 frame × 3 cam`), `86` điểm `px > 10` | `3` lượt định tuyến (giảm 95%), tự xác định `cam03` gãy tại `f8`, lệch `-0.90°` | Phủ đủ `calib_step` + `size_drift`; `norm > 10%` còn `60` |
| 02 | 60 góc nhìn, `2` điểm `px > 10` (đỉnh `18.7 px` ở `f10 cam03 tid=8`) | `1` lượt spot-check, `norm > 10%` = `0` (`min IoU = 0.816`, `med IoU = 0.954`) | Loại bỏ hoàn toàn cảnh báo giả ở xe sát camera |
| 03 | 60 góc nhìn, `30` điểm `px > 10` | `5` lượt định tuyến (giảm 91,7%), ước lượng `cam05` trễ `+215 ms` (còn `2.49 px`) | Phủ đủ `moving_only`, `yaw_flip`, 2× `implied_speed` |
| 04 | 60 góc nhìn, `16` điểm `px > 10` | `2` lượt định tuyến (giảm 96,7%), `norm > 10%` = `0` (`med IoU = 0.946`) | Phủ đủ `size_plausible` (`tid=5`) và `no_support` (`tid=90`) |

Tổng hợp 4 sequence: giảm từ **240 góc nhìn thô xuống còn 11/30 lượt định tuyến** trong khi phủ **8/8 cờ (100% họ lỗi phát hiện được)**, giữ lại **19 lượt dự phòng**; thực tế nhóm dùng 12 lượt (thêm 1 lượt mốc frame 7 trước điểm gãy seq01) cho seq01–04, cộng 5 lượt cho `sequence_05`, tổng 17/30.

**Giới hạn đã biết:**
- Ước lượng góc xoay (`estimate_calib_deg`) giả định sai lệch chủ yếu quanh trục thẳng đứng (yaw) của camera và cần có ít nhất vài xe đỗ trong khung hình; nếu lệch pitch/roll lớn hoặc không có xe đỗ thì độ chính xác giảm.
- Ước lượng độ trễ (`estimate_sync_ms`) dùng vận tốc tuyến tính giữa 2 frame liên tiếp, nên kém chính xác khi xe đang phanh/tăng tốc gấp hoặc đổi hướng mạnh.
- Script đọc dữ liệu số học (`labels.json`, `calib_log.json`, `detections_2d.json`), chưa tự động đẩy issue qua API lên CVAT job 2D và không thay thế bước xác nhận bằng mắt trên CVAT.

**Dùng AI?** Có: dùng trợ lý AI trên mã nguồn và số liệu JSON/PCD (tuyệt đối không đưa ảnh camera vào); nhóm kiểm gợi ý bằng cách chạy trực tiếp `scripts/fusion_checks_l2.py` và `ket-qua/tinh-nang/fusion_triage.py`, đối chiếu từng con số với `track_health_0N.csv` và kiểm tra trực quan trên 4 task CVAT local.

**Tốn lượt mở ảnh?** Không: `0` lượt (chỉ tính toán trên số liệu; khi dùng `triage_candidates.csv` để mở ảnh trên CVAT mới ghi vào `ket-qua/audit_log.csv`).
