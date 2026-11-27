# Đối chiếu số liệu độc lập – bộ mẫu (27/11/2026 23:32)

Dữ liệu: reviews_sample_100k.csv – 87.622 đánh giá sạch, phiên bản `06ec32ab`; API: http://localhost:8100.
Cột “Tính lại” được tính trực tiếp từ tệp trong data/processed bằng pandas (không gọi mã backend); cột “Hệ thống” là kết quả API hoặc tệp kết quả của pipeline. “Ghi nhận”: không phải lỗi, nêu số đo để biết mức ảnh hưởng.

**Kết quả: 39/39 kiểm tra đạt** (1 mục ghi nhận).

| Nhóm | Kiểm tra | Tính lại | Hệ thống | Kết quả |
|---|---|---|---|---|
| A | Số dòng sạch = số dòng gốc − số dòng bị loại (R1–R7) | 87622 | 87622 | Đạt |
| A | R1: Score là số nguyên 1–5 | Đúng | Đúng | Đạt |
| A | R2: ngày đánh giá trong khoảng 1995 – nay | Đúng | Đúng | Đạt |
| A | R3: không có Text rỗng | 0 | 0 | Đạt |
| A | R4: số phiếu hữu ích ≤ tổng phiếu | 0 | 0 | Đạt |
| A | R5: bỏ trùng theo nội dung gốc; số bản còn trùng sau khi chuẩn hóa văn bản (R6) | ≤ 0,1 % số dòng | 15 (0,02%) | Ghi nhận |
| A | R7: mọi đánh giá ≥ 3 từ | Đúng | Đúng | Đạt |
| A | R8: UserId đã băm (12 ký tự hex) | Đúng | Đúng | Đạt |
| A | R9: đã bỏ cột ProfileName (thông tin cá nhân) | không còn | không còn | Đạt |
| A | Nhãn cảm xúc khớp số sao (1–2 Tiêu cực, 3 Trung tính, 4–5 Tích cực) | Đúng | Đúng | Đạt |
| A | review_id không trùng | 0 | 0 | Đạt |
| B | Số đánh giá | 87622 | 87622 | Đạt |
| B | Số sản phẩm | 31111 | 31111 | Đạt |
| B | Số người đánh giá | 71536 | 71536 | Đạt |
| B | Điểm sao trung bình | 4.1867 | 4.1867 | Đạt |
| B | Tỷ lệ tiêu cực | 0.1437 | 0.1437 | Đạt |
| B | Chỉ số hài lòng = (điểm TB − 1)/4 × 100 | 79.67 | 79.67 | Đạt |
| C | Số đánh giá từng mức 1–5 sao | [7992, 4598, 6553, 12394, 56085] | [7992, 4598, 6553, 12394, 56085] | Đạt |
| D | Danh sách tháng (từng tháng trùng khớp) | 125 tháng, 1999-12 → 2012-10 | 125 tháng, 1999-12 → 2012-10 | Đạt |
| D | Số đánh giá mỗi tháng | Đúng | Đúng | Đạt |
| D | Điểm TB mỗi tháng (sai lệch lớn nhất) | 0 | 0.0 | Đạt |
| D | Chỉ tháng sau tháng trọn vẹn cuối (2012-09) bị đánh dấu chưa trọn | ['2012-10'] | ['2012-10'] | Đạt |
| E | Chỉ số hài lòng theo tháng (sai lệch lớn nhất) | 0 | 0.005 | Đạt |
| E | Chuỗi hài lòng có đủ mọi tháng như biểu đồ tháng (giao diện bỏ tháng chưa trọn khi vẽ cùng dự báo) | 125 tháng, 1999-12 → 2012-10 | 125 tháng, 1999-12 → 2012-10 | Đạt |
| F | Chuỗi dự báo: các tháng có ≥ 156 đánh giá, liền mạch đến 2012-09 | 2007-01 → 2012-09 (69 tháng) | 2007-01 → 2012-09 (69 tháng) | Đạt |
| F | MAE mô hình ngây thơ trên 12 tháng giữ lại (điểm chỉ số) | 1.5 | 1.5 | Đạt |
| F | Mô hình dự báo thắng ngây thơ (NFR-04) | Đúng | Đúng | Đạt |
| G | Tập sản phẩm đủ dữ liệu để xếp mức (≥ 10 đánh giá mỗi cửa sổ 3 tháng) | 17 | 17 | Đạt |
| G | Mức rủi ro trùng khớp cho từng sản phẩm | 17 | 17 | Đạt |
| G | Số sản phẩm rủi ro Cao (tính lại / API #10 / KPI) | 1 | 1 / 1 | Đạt |
| H | Tổng các chủ đề + chưa xếp = số đánh giá tiêu cực | 12590 | 12590 | Đạt |
| H | Mọi đánh giá được gán chủ đề đều là đánh giá 1–2 sao | Đúng | Đúng | Đạt |
| H | Số đánh giá từng chủ đề (tệp review_topics / API #9) | Đúng | Đúng | Đạt |
| I | Số đánh giá tập kiểm tra (API #11 / predictions.csv) | 17525 | 17525 | Đạt |
| I | F1-macro 3 lớp tính lại từ predictions.csv | 0.6918 | 0.6918 | Đạt |
| I | MAE số sao tính lại | 0.3889 | 0.3889 | Đạt |
| I | predictions.csv = đúng tập kiểm tra, mọi review_id có trong dữ liệu sạch | 17525 dòng, 0 mã lạ | 17525 dòng, 0 mã lạ | Đạt |
| K | Sản phẩm đứng đầu danh sách rủi ro (B007RTR9G0): điểm 3 tháng trước → gần nhất | 3.08 → 2.83 | 3.08 → 2.83 | Đạt |
| K | Tự nhập dự đoán kèm mã sản phẩm trả đúng số liệu sản phẩm | 38 đánh giá, TB 2.97 | 38 đánh giá, TB 2.97 | Đạt |
