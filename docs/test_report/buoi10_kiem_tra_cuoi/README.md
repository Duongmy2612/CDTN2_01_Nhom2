# Kiểm tra cuối trước bảo vệ (buổi 10 – 27/11/2026)

Mục tiêu: xác nhận mã nguồn trên nhánh `diemmy` (bản 1.5.1) tải về mới từ GitHub chạy được từ đầu đến cuối và **mọi con số trên
dashboard đúng với dữ liệu**, trước buổi tổng duyệt 28/11. Máy kiểm tra: Linux, Python 3.11, Node.js 22, Chromium (Playwright).

| # | Kiểm tra | Cách làm | Kết quả |
|---|---|---|---|
| 1 | Kiểm thử tự động | `pytest backend/tests -q` trên bản sao mới tải từ GitHub | 128/128 đạt |
| 2 | Dựng giao diện | `npm ci && npm run build` | thành công |
| 3 | Chạy lại toàn bộ pipeline từ tệp gốc | tải `reviews_sample_100k.csv` qua API vào thư mục làm việc trống (`FRI_WORK_DIR`) – 7 bước nền | 100.000 → 87.622 đánh giá sạch, LR F1-macro 0,6918, 9 chủ đề, 1 sản phẩm rủi ro Cao |
| 4 | Đối chiếu số liệu độc lập – bộ đầy đủ | `scripts/data_audit.py`: tính lại bằng pandas trực tiếp từ tệp đã xử lý, không gọi mã backend, so với API | **40/40** (1 mục ghi nhận) – `data_audit_full_20261127.md` |
| 5 | Đối chiếu số liệu độc lập – bộ mẫu | như trên, trên kết quả của bước 3 | **39/39** (1 mục ghi nhận; bộ mẫu không có kết quả AI nên không có nhóm J) – `data_audit_sample_20261127.md` |
| 6 | Chạy thử toàn hệ thống | `scripts/smoke_test.py` – 27 lời gọi API | 27/27 trên cả hai bộ dữ liệu |
| 7 | Nhất quán giữa các màn hình | `scripts/integration_check.py` – 17 chỉ số | 17/17 trên cả hai bộ dữ liệu |
| 8 | Giao diện thật trên trình duyệt | `scripts/ui_check.js` – 9 tab, 10 thao tác chính, tải PDF + 6 CSV, `/docs` | 20/20 bước chạy được; chỉ có HTTP 422 đúng thiết kế khi nhập câu tiếng Việt (giao diện báo “mô hình chỉ học từ đánh giá tiếng Anh…”) |

## Nhóm kiểm tra của `data_audit.py`
A – dữ liệu sạch đúng R1–R9 · B – KPI · C – phân bố sao · D – chuỗi tháng · E – chỉ số hài lòng · F – chuỗi dự báo và mô hình ngây thơ ·
G – mức rủi ro của từng sản phẩm tính lại theo quy tắc (không dùng `alert_service`) · H – chủ đề phàn nàn · I – F1/MAE tính lại từ
`predictions.csv` · J – mã đánh giá làm bằng chứng của trợ lý AI · K – một sản phẩm cụ thể (đứng đầu danh sách rủi ro).

## Phát hiện và cách xử lý
- **Không có số liệu sai.** Các con số chính của bộ đầy đủ (393.890 đánh giá, 67.612 sản phẩm, điểm TB 4,1794, chỉ số hài lòng 79,48,
  tỷ lệ tiêu cực 14,5 %, 39 sản phẩm rủi ro Cao, F1-macro 0,7117, MAE dự báo 0,61 so với 1,50 của mô hình ngây thơ) khớp phép tính độc lập.
- **Ghi nhận (hạn chế L12):** R5 bỏ trùng theo nội dung *gốc* (UserId, Time, Text). Sau khi R6 bỏ thẻ HTML và gộp khoảng trắng, 310 bản ghi
  (0,08 %) trên bộ đầy đủ và 15 (0,02 %) trên bộ mẫu trở nên giống nhau. Bỏ thêm 310 bản này thì chỉ số hài lòng đổi từ 79,48
  thành 79,49 và tỷ lệ tiêu cực vẫn là 14,5 % – không đổi kết luận nào.
  Nhóm giữ nguyên quy tắc trong bản 1.5.1 (đổi sẽ đổi phiên bản dữ liệu và kết quả Gemini đã lưu); hướng sửa: chạy R5 sau R6.
- **Bằng chứng của trợ lý AI:** 48 kết quả lưu trong `demo_data/cache` có 695 mã đánh giá, 695/695 tồn tại và đúng sản phẩm/chủ đề.
  Biên bản chạy hàng loạt ngày 07/11 ghi 698 mã vì sau đó sản phẩm B00507A02Q được phân tích lại (13 → 10 mã).
