# Team · Day 27

## Thông tin nhóm

- Tên nhóm (mã nhóm): Nhóm Tâm - Ánh - Việt
- Lớp / Level: K5-L23
- Nhánh thực hiện: B/C + Xưởng tính năng CVAT (phần P2)
- Repo nhóm: `K5-L23-Day27-LuongQuocViet-2A202603127-Fusion-Audit-Student`

## Thành viên

Nhóm gồm 3 thành viên (coach đã đồng ý cho nhóm 3 người; `labkit` vẫn báo thiếu số lượng do đề mặc định 4–5 người). Dùng cột `Bí danh` (`P1` … `P3`) khi ghi cột `reviewer` trong `ket-qua/audit_log.csv`.

| STT | Họ tên | MSSV | Email | Bí danh | Vai trò |
| --: | ------ | ---- | ----- | ------- | ------- |
|   1 | Lương Quốc Việt | 2A202603127 | - | P1 | Người chạy lệnh + Trưởng guideline (`labkit`, `fusion_checks_l2.py`, `build_cvat_task.py`, `push_cvat_labels.py`, chốt `ket-qua/thresholds.yaml`, gắn tag `lock-d27`, chạy `flags_01..04.csv` & `flags_holdout.csv`) |
|   2 | Trương Mỹ Tâm | 2A202603106 | - | P2 | Trưởng nhật ký + Xác nhận cờ (người duy nhất ghi `ket-qua/audit_log.csv`, giữ quỹ ≤ 30 lượt, điền `checked`/`correct`, tổng hợp `ket-qua/check_report.md`) |
|   3 | Trần Thị Ngọc Ánh | 2A202603157 | - | P3 | Trưởng QC + Điều phối (lập `ket-qua/qc6.csv`, `ket-qua/decision.md`, giữ mốc giờ 80′/135′, viết `report/team/group_report.md` và 5 slide `ket-qua/present.pdf`) |

## Phân công sequence & quỹ lượt mở ảnh

Chia sequence 01–04 cho các máy: một sequence chỉ nằm trên một máy CVAT; ai mở ảnh của sequence nào thì sang máy đó. **Trưởng nhật ký (P2 - Tâm)** là người duy nhất ghi `ket-qua/audit_log.csv` để quỹ 30 lượt không bị đếm trùng.

| Thành viên | Bí danh | CVAT phụ trách | Quỹ mở ảnh dự kiến | Công việc chính theo chặng |
| --- | --- | --- | --- | --- |
| Lương Quốc Việt | P1 | `sequence_01` (+ `sequence_05` ở T4) | ≤ 6 lượt (`seq01`) + ~5 lượt dự phòng (`seq05`) | T1: đóng gói & nạp CVAT `seq01`; T2: chạy `labkit --health`, chốt `thresholds.yaml` kèm `# lý do:`; T3: chạy `fusion_checks_l2.py`, commit & push tag `lock-d27`; T4: chạy 1 lần `flags_holdout.csv` trên `sequence_05` |
| Trương Mỹ Tâm | P2 | `sequence_02`, `sequence_03` | ≤ 7 lượt (`seq02`) + ≤ 6 lượt (`seq03`) | T1: nạp CVAT `seq02..03`; T3: xác nhận cờ `seq02..03`, quản lý duy nhất `audit_log.csv` (≤ 30 lượt, ≤ 3/track, ≤ 10/seq), điền `checked`/`correct`, viết `check_report.md` (precision dạng `đúng/đã xem`, tách calibration vs đồng bộ, nhận xét sequence sạch) |
| Trần Thị Ngọc Ánh | P3 | `sequence_04` | ≤ 6 lượt (`seq04`) | T1: nạp CVAT `seq04`; T3: duyệt cờ `seq04` (báo P2 ghi log); T5: lập `qc6.csv` & `decision.md` (mã `LBL`/`MDL`/`SNS`/`PRC`, quyết định đơn vị nhỏ nhất + `condition`), viết `report/team/group_report.md` và 5 slide `ket-qua/present.pdf`; T6: điều phối trình bày |

## Ghi nhận T1 · Ba nhân chứng (frame 0, sequence 01)

- Xe đỗ track: track 2, 4, 5, 6 (trên cam03 frame 0 khớp tốt, độ lệch 1.1–2.6 px)
- Xe chạy track: track 7, 8, 9, 10 (trên cam03 frame 0 khớp tốt, độ lệch 1.0–3.0 px)
- Nhân chứng đang bất đồng (nếu có): Không có ở frame 0 (điểm LiDAR, ảnh camera và cuboid 3D đồng thuận; lệch calibration trên cam03 chỉ bắt đầu từ frame 8)

## Cá nhân

Mỗi thành viên tạo một báo cáo riêng trong `report/team/` theo dạng `report/team/<MSSV>_<HoTen>.md` (kèm 3 câu Exit ticket) và tự nộp URL fork công khai lên LMS:

- `report/team/2A202603127_LuongQuocViet.md`
- `report/team/2A202603106_TruongMyTam.md`
- `report/team/2A202603157_TranThiNgocAnh.md`
