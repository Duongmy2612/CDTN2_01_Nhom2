# Đối chiếu số liệu độc lập – bộ đầy đủ (27/11/2026 23:32)

Dữ liệu: Reviews.csv – 393.890 đánh giá sạch, phiên bản `3f6b35ee`; API: http://localhost:8000.
Cột “Tính lại” được tính trực tiếp từ tệp trong data/processed bằng pandas (không gọi mã backend); cột “Hệ thống” là kết quả API hoặc tệp kết quả của pipeline. “Ghi nhận”: không phải lỗi, nêu số đo để biết mức ảnh hưởng.

**Kết quả: 40/40 kiểm tra đạt** (1 mục ghi nhận).

| Nhóm | Kiểm tra | Tính lại | Hệ thống | Kết quả |
|---|---|---|---|---|
| A | Số dòng sạch = số dòng gốc − số dòng bị loại (R1–R7) | 393890 | 393890 | Đạt |
| A | R1: Score là số nguyên 1–5 | Đúng | Đúng | Đạt |
| A | R2: ngày đánh giá trong khoảng 1995 – nay | Đúng | Đúng | Đạt |
| A | R3: không có Text rỗng | 0 | 0 | Đạt |
| A | R4: số phiếu hữu ích ≤ tổng phiếu | 0 | 0 | Đạt |
| A | R5: bỏ trùng theo nội dung gốc; số bản còn trùng sau khi chuẩn hóa văn bản (R6) | ≤ 0,1 % số dòng | 310 (0,08%) | Ghi nhận |
| A | R7: mọi đánh giá ≥ 3 từ | Đúng | Đúng | Đạt |
| A | R8: UserId đã băm (12 ký tự hex) | Đúng | Đúng | Đạt |
| A | R9: đã bỏ cột ProfileName (thông tin cá nhân) | không còn | không còn | Đạt |
| A | Nhãn cảm xúc khớp số sao (1–2 Tiêu cực, 3 Trung tính, 4–5 Tích cực) | Đúng | Đúng | Đạt |
| A | review_id không trùng | 0 | 0 | Đạt |
| B | Số đánh giá | 393890 | 393890 | Đạt |
| B | Số sản phẩm | 67612 | 67612 | Đạt |
| B | Số người đánh giá | 256059 | 256059 | Đạt |
| B | Điểm sao trung bình | 4.1794 | 4.1794 | Đạt |
| B | Tỷ lệ tiêu cực | 0.145 | 0.145 | Đạt |
| B | Chỉ số hài lòng = (điểm TB − 1)/4 × 100 | 79.48 | 79.48 | Đạt |
| C | Số đánh giá từng mức 1–5 sao | [36302, 20801, 29768, 56086, 250933] | [36302, 20801, 29768, 56086, 250933] | Đạt |
| D | Danh sách tháng (từng tháng trùng khớp) | 143 tháng, 1999-10 → 2012-10 | 143 tháng, 1999-10 → 2012-10 | Đạt |
| D | Số đánh giá mỗi tháng | Đúng | Đúng | Đạt |
| D | Điểm TB mỗi tháng (sai lệch lớn nhất) | 0 | 0.0 | Đạt |
| D | Chỉ tháng sau tháng trọn vẹn cuối (2012-09) bị đánh dấu chưa trọn | ['2012-10'] | ['2012-10'] | Đạt |
| E | Chỉ số hài lòng theo tháng (sai lệch lớn nhất) | 0 | 0.005 | Đạt |
| E | Chuỗi hài lòng có đủ mọi tháng như biểu đồ tháng (giao diện bỏ tháng chưa trọn khi vẽ cùng dự báo) | 143 tháng, 1999-10 → 2012-10 | 143 tháng, 1999-10 → 2012-10 | Đạt |
| F | Chuỗi dự báo: các tháng có ≥ 700 đánh giá, liền mạch đến 2012-09 | 2007-01 → 2012-09 (69 tháng) | 2007-01 → 2012-09 (69 tháng) | Đạt |
| F | MAE mô hình ngây thơ trên 12 tháng giữ lại (điểm chỉ số) | 1.5 | 1.5 | Đạt |
| F | Mô hình dự báo thắng ngây thơ (NFR-04) | Đúng | Đúng | Đạt |
| G | Tập sản phẩm đủ dữ liệu để xếp mức (≥ 10 đánh giá mỗi cửa sổ 3 tháng) | 211 | 211 | Đạt |
| G | Mức rủi ro trùng khớp cho từng sản phẩm | 211 | 211 | Đạt |
| G | Số sản phẩm rủi ro Cao (tính lại / API #10 / KPI) | 39 | 39 / 39 | Đạt |
| H | Tổng các chủ đề + chưa xếp = số đánh giá tiêu cực | 57103 | 57103 | Đạt |
| H | Mọi đánh giá được gán chủ đề đều là đánh giá 1–2 sao | Đúng | Đúng | Đạt |
| H | Số đánh giá từng chủ đề (tệp review_topics / API #9) | Đúng | Đúng | Đạt |
| I | Số đánh giá tập kiểm tra (API #11 / predictions.csv) | 20000 | 20000 | Đạt |
| I | F1-macro 3 lớp tính lại từ predictions.csv | 0.7117 | 0.7117 | Đạt |
| I | MAE số sao tính lại | 0.3874 | 0.3874 | Đạt |
| I | predictions.csv = đúng tập kiểm tra, mọi review_id có trong dữ liệu sạch | 20000 dòng, 0 mã lạ | 20000 dòng, 0 mã lạ | Đạt |
| J | Mã bằng chứng tồn tại và đúng sản phẩm/chủ đề (48 kết quả AI) | 695/695 | 695/695 | Đạt |
| K | Sản phẩm đứng đầu danh sách rủi ro (B00507A02Q): điểm 3 tháng trước → gần nhất | 3.85 → 2.32 | 3.85 → 2.32 | Đạt |
| K | Tự nhập dự đoán kèm mã sản phẩm trả đúng số liệu sản phẩm | 126 đánh giá, TB 2.84 | 126 đánh giá, TB 2.84 | Đạt |
