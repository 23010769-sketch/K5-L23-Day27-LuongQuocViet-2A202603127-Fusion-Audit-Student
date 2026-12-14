# Team · Day 27

## Thông tin nhóm

- Tên nhóm (mã nhóm): (cần bổ sung mã nhóm coach cấp)
- Lớp / Level: K5 · L23
- Nhánh thực hiện: B (thêm 2 luật `floating`, `no_det_match` và bảng độ lệch xe đỗ / xe chạy theo camera)
- Repo nhóm: `K5-L23-Day27-LuongQuocViet-2A202603127-Fusion-Audit-Student`

## Thành viên

Nhóm có 3 thành viên (ít hơn mức 4–5 người của đề, đã báo coach). Vai trò được gộp lại cho đủ bốn vai.

| STT | Họ tên | MSSV | Email | Bí danh | Vai trò |
| --: | ------ | ---- | ----- | ------- | ------- |
|   1 | Ánh | 2A202603157 | (cá nhân bổ sung) | P1 | Trưởng guideline (chốt ngưỡng `thresholds.yaml`, ghi lý do từ phân bố) kiêm Trưởng QC (`qc6.csv`) |
|   2 | Tâm | 2A202603106 | (cá nhân bổ sung) | P2 | Người chạy lệnh (`labkit`, `fusion_checks_l2.py`, giữ tên tệp) |
|   3 | Lương Quốc Việt | 2A202603127 | (cá nhân bổ sung) | P3 | Trưởng nhật ký (`audit_log.csv`, giữ quỹ 30 lượt) kiêm Điều phối (giữ giờ, 5 slide) |

Chia sequence cho máy CVAT: seq01 và seq02 trên máy P1, seq03 trên máy P2, seq04 và seq05 trên máy P3. Chỉ P3 ghi `audit_log.csv`.

## Ghi nhận T1 · Ba nhân chứng (frame 0, sequence 01)

Số đo từ script (độ lệch giữa tâm cuboid chiếu lên ảnh và detection 2D gần nhất, `fx = 1000 px`):

- Xe đỗ track: 1 (tốc độ 0,58 m/s) lệch 1,0 px trên cam01 và 1,4 px trên cam05.
- Xe chạy track: 7 (tốc độ 13,05 m/s) lệch 0,8 px trên cam01, 3,0 px trên cam03, 2,3 px trên cam05.
- Nhân chứng đang bất đồng (nếu có): không có ở frame 0. Cả 27 cặp track × camera lệch ≤ 3,4 px, dưới ngưỡng 0,5° ≈ 8,7 px. Bất đồng chỉ xuất hiện từ frame 8 trên cam03 (lệch 17,9–20,3 px, xem `ket-qua/check_report.md`).

## Cá nhân

Mỗi thành viên có một báo cáo riêng trong `report/team/`:

- `report/team/2A202603157_Anh.md`
- `report/team/2A202603106_Tam.md`
- `report/team/2A202603127_LuongQuocViet.md`
