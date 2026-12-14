# Hướng dẫn thực hành tiếng Việt — Project 05

Mục tiêu: tự giải thích quy trình thực nghiệm từ thiết kế, mô hình dữ liệu đến khuyến nghị kinh doanh; phù hợp với nền tảng SQL/DWH của Thơ khi chuyển sang Product/Marketing Analytics. Đây là dữ liệu giả lập, không phải kinh nghiệm công ty thực tế.

## Bước 1 — Setup GitHub và Colab (20 phút)

- Giải nén ZIP, giữ nguyên thư mục. Tạo repository tên ab-testing-uplift-analysis.
- Upload toàn bộ nội dung trong thư mục gốc (không upload ZIP làm file duy nhất). Nếu dùng Git: git init; git add .; git commit -m "Initial experimentation analytics project"; git branch -M main; git remote add origin URL_CUA_REPO; git push -u origin main.
- Mở Google Colab, File > Upload notebook, chọn notebook 01; chạy từng cell. Khi được yêu cầu, upload ZIP. Sau đó mở notebook 02, 03 và chạy tuần tự. Nếu runtime mới, upload ZIP lại.
- Kiểm tra data/raw, data/processed, reports. Không chia sẻ thông tin khách hàng thật.

## Bước 2 — Business và DWH (45 phút)

Đọc business_case.md, data_dictionary.md và xem star_schema.png. Xác định grain từng fact. Một user có thể nhiều event/order; join raw facts gây nhân bản. Mở sql/01_schema.sql rồi sql/02_views.sql: vì sao phải aggregate event và order riêng, LEFT JOIN assignment và COALESCE zero? Kiểm tra 74.000 user, số order, reconciliation.csv. Chạy notebook 01.

## Bước 3 — A/B test (60 phút)

Chạy notebook 02. Bắt đầu với landing: control 14,33%, treatment 16,81%. Absolute lift 2,48 điểm phần trăm; relative lift khoảng 17,31%. Tự viết lại công thức pooled z-test và CI bằng Python. Giải thích p-value không phải xác suất H0 đúng; CI không đảm bảo mọi user hưởng lợi; không filter exposed vì sai ITT. Tự tính SRM và giải thích Holm cho 4 tests. MDE khác effect thực tế; không dừng test sớm chỉ vì p-value đẹp. Đọc KPI contract để hiểu sample size và guardrail.

## Bước 4 — Financial guardrails (30 phút)

So sánh promotion và landing. Promotion có lift lớn nhất nhưng giảm contribution $3,24/user và tăng refund risk. Tự kiểm tra net revenue, COGS, contact costs bằng SQL. Onboarding có activation lift nhưng CI contribution chưa đạt guardrail. Viết decision memo 3 câu: kết quả, rủi ro, hành động tiếp theo. Không nói đã triển khai hay tiết kiệm chi phí thật.

## Bước 5 — Uplift (60 phút)

Chạy notebook 03. Phân biệt response model (ai dễ mua) với uplift model (ai có khả năng thay đổi hành vi do tác động). T-learner học hai xác suất từ hai arm; score = p1 − p0. Fit trên train 60%, đánh giá holdout 40%. Kiểm tra user ID không trùng; không dùng feature sau randomization. Vẽ cumulative gain và random baseline; giải thích top20 vs random coverage, Qini và AUUC. Không dùng nhãn outcome của holdout để huấn luyện hoặc chọn ngưỡng. Uplift cá nhân không quan sát trực tiếp.

## Bước 6 — Power BI (60–90 phút)

Đọc powerbi/dashboard_spec.md. Import CSV, đổi tên table đúng spec, set kiểu Date và Whole Number, thiết lập quan hệ 1:* một chiều. Tạo từng measure bằng New measure và dán công thức DAX. Tạo 4 page theo spec; không đưa p-value tĩnh vào chart có slicer ngày/channel. Đối chiếu KPI không lọc với reports/experiment_results.csv. Xuất screenshot dashboard của chính bạn, bổ sung GitHub README nếu đã dựng xong. File ZIP không có PBIX.

## Bước 7 — Tự kiểm tra và trình bày (30 phút)

Chạy toàn bộ pipeline và tests; đọc reports/test_results.txt. Trình bày 5 phút theo cấu trúc: business problem → experiment design → data model → results → decision → limitations. Tự trả lời:
1. Tại sao randomization theo user thay vì event?
2. Conversion tăng nhưng lợi nhuận giảm — quyết định thế nào?
3. Sample ratio mismatch phát hiện vấn đề gì?
4. Vì sao uplift holdout không dùng để tune?
5. Vì sao không tính ROAS khi không có attribution?
6. Tại sao không kết luận guardrail an toàn chỉ vì p > 0,05?

Bài tập nâng cao: thêm guardrail power, bootstrap trên tập đánh giá với quy trình được định trước, thử causal trees bằng tập validation riêng và kiểm định policy độc lập. Không đổi seed để tìm kết quả đẹp.
