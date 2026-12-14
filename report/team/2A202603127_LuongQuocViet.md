# Báo cáo cá nhân — Lương Quốc Việt-2A202603127

## 1. Thông tin thành viên

- Họ tên: Lương Quốc Việt
- MSSV: 2A202603127
- Email: (bổ sung)
- Bí danh & vai trò trong nhóm: P3 · Trưởng nhật ký kiêm Điều phối

## 2. Phần việc phụ trách và đóng góp cụ thể

- Ngưỡng đã đề xuất và con số làm căn cứ: `no_support_frames: 3`, vì 40/41 track sống đủ 20 frame còn box ma seq04 t90 thiếu điểm LiDAR 8 frame liền.
- Một cờ đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao): (điền sau lượt mở ảnh) dự kiến seq01 frame 8 track 7 cam03, kiểm hộp dời ~20 px.
- Một lần đổi ý khi thấy số liệu mới: Thấy seq03 cam05 frame 10–19 vẫn dư 2,9 px dưới ngưỡng; thay vì Release cả camera, nhóm tách thành Rework frame 0–9 và Hold frame 10–19.
- Dấu hiệu tin nhất để phân biệt calibration và đồng bộ: so độ lệch xe đỗ với xe chạy trên cùng camera. Seq01 cam03 từ frame 8: xe đỗ 18,7 px, xe chạy 20,5 px, lệch như nhau nên là calibration. Seq03 cam05 frame 0–9: xe đỗ 1,9 px, xe chạy 12,5 px nên là đồng bộ.

## 3. Bằng chứng

- Các dòng đã ghi / phụ trách trong `ket-qua/`: `audit_log.csv` (kế hoạch 30 lượt), `decision.md`, `present.pdf`.

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Lệch đồng bộ thời gian giữa ảnh camera và LiDAR/nhãn. Xe đỗ không di chuyển nên dù lệch thời gian vẫn khớp, còn xe chạy đã đi thêm một đoạn nên hộp tụt lại; calibration sai thì xe đỗ cũng phải lệch. Mã `SNS` (hoặc `PRC` nếu do khâu xử lý timestamp), như seq03 cam05 của nhóm.
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Để sequence 05 là phép thử độc lập. Nếu xem kết quả seq05 rồi chỉnh ngưỡng thì ngưỡng bị khớp theo đáp án, precision/recall đo được sẽ lạc quan giả và không nói được bộ kiểm tra hoạt động thế nào trên lô mới.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: (1) Đổi ID: hai xe tráo track_id nên tâm track nhảy sang vị trí xe khác; (2) box đặt sai vị trí ở một frame (nhảy rồi quay lại). Mở frame ngay sau bước nhảy trên camera thấy cả hai xe: nếu track_id đang nằm trên một xe khác và xe kia mang ID cũ thì là đổi ID (seq03 t4↔t6 frame 12), nếu chỉ một box lơ lửng chỗ trống thì là box sai.
