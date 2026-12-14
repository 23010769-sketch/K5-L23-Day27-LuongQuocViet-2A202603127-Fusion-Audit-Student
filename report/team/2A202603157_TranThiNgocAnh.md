# Báo cáo cá nhân — TranThiNgocAnh-2A202603157

## 1. Thông tin thành viên

- Họ tên: Trần Thị Ngọc Ánh
- MSSV: 2A202603157
- Email: -
- Bí danh & vai trò trong nhóm: P3 · Trưởng QC + Điều phối (CVAT `sequence_04`)

## 2. Phần việc phụ trách và đóng góp cụ thể

- Lập `ket-qua/qc6.csv` (15 dòng camera × sequence, gồm seq05; cột `flags_confirmed`/`flags_false` lấy từ 17 lượt trong `audit_log.csv`: 11 đúng, 0 sai) và `ket-qua/decision.md` (16 đơn vị quyết định, mọi Hold/Rework có điều kiện, mỗi Rework trỏ về một dòng `audit_log.csv`).
- Viết `report/team/group_report.md` và 5 slide `ket-qua/present.pdf`; giữ mốc 80′ / 135′.
- Ngưỡng đã đề xuất và con số làm căn cứ: điều kiện mở lại calibration là trung vị lệch < 8,7 px, đúng bằng tiêu chí lô 0,5° (1000·tan 0,5°); seq01 cam03 đang ở 18,7–20,5 px, seq05 cam01 ở 12,4–13,4 px.
- Một cờ đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao): seq04 / frame 7 / track 90 / cam01, cờ `no_support` đúng (box ma). Lượt mở do P2 (Tâm) thực hiện và ghi ở `audit_log.csv` dòng 13: trong hộp không có điểm LiDAR nào và không có detection 2D khớp. Tôi dùng kết quả này khi lập `qc6.csv`/`decision.md`, đối chiếu với số liệu script: track 90 có < 10 điểm suốt frame 4–11, tốc độ 0,0 m/s, chỉ sống 8/20 frame, nên kết luận Rework `MDL` (xóa box ma).
- Một lần đổi ý khi thấy số liệu mới: bản nháp đầu tôi để seq05 cam01 từ frame 12 là Rework vì số đo rất rõ (0,75°, xe đỗ 13,4 px ≈ xe chạy 12,4 px). Khi đối chiếu `audit_log.csv` thấy chưa lượt nào mở seq05, tôi đổi 3 cờ seq05 sang Hold (`sync_signature=chua_kiem`) theo cây quyết định của đề. Sau khi P2 mở 5 lượt seq05 (dòng 14–18: xe đỗ track 4 từ 2,9 px ở f11 lên 14,6 px ở f12, xe chạy track 7 lệch 11,5 px; track 3/8 tráo ID ở f15) và xác nhận 3/3 cờ đúng, tôi mới chốt lại Rework.
- Dấu hiệu tin nhất để phân biệt calibration và đồng bộ: so độ lệch xe đỗ với xe chạy trên cùng camera. Seq01 cam03 từ frame 8: xe đỗ 18,7 px, xe chạy 20,5 px, lệch như nhau nên là calibration. Seq03 cam05 frame 0–9: xe đỗ 1,9 px, xe chạy 12,5 px nên là đồng bộ.

## 3. Bằng chứng

- Các dòng đã ghi / phụ trách trong `ket-qua/`: `qc6.csv` (toàn bộ 15 dòng), `decision.md` (toàn bộ 16 dòng), `present.pdf` (5 slide); `report/team/group_report.md`.

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Lệch đồng bộ thời gian giữa ảnh camera và LiDAR/nhãn. Xe đỗ không di chuyển nên vẫn khớp, còn xe chạy đã đi thêm một đoạn trong khoảng lệch thời gian nên hộp tụt lại; nếu là calibration thì xe đỗ cũng phải lệch như vậy. Mã `SNS` (hoặc `PRC` nếu do khâu xử lý timestamp), giống seq03 cam05 của nhóm.
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Để sequence 05 là phép thử độc lập. Nếu xem kết quả seq05 rồi mới chỉnh ngưỡng thì ngưỡng bị khớp theo chính dữ liệu kiểm tra, số cờ đúng/sai đo được sẽ đẹp giả và không cho biết bộ kiểm tra hoạt động thế nào trên lô mới.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: (1) Đổi ID: hai xe tráo track_id nên tâm track nhảy sang vị trí xe khác; (2) box bị đặt sai vị trí ở một frame. Mở frame ngay sau bước nhảy trên camera thấy cả hai xe: nếu track_id đang nằm trên xe kia và xe kia mang ID cũ thì là đổi ID (như seq03 t4↔t6 từ frame 12), nếu chỉ có một box nằm ở chỗ trống thì là box sai.
