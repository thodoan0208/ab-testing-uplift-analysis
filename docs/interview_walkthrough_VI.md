# A/B Testing & Uplift | Hướng dẫn trình bày khi phỏng vấn

> Dự án portfolio độc lập, toàn bộ dữ liệu và kết quả là giả lập. Không phải kinh nghiệm triển khai experiment production tại công ty. Hãy tự chạy lại code và hiểu các con số trước khi dùng trong CV.

## Bài giới thiệu 90 giây

Tôi xây dựng một bài toán thử nghiệm cho một doanh nghiệp bán lẻ đa kênh giả định: chọn thay đổi giúp tăng chuyển đổi nhưng không làm suy giảm biên đóng góp. Tôi thiết kế dữ liệu theo grain người dùng được randomize, sau đó tạo data mart SQL để tránh nhân bản khi join sự kiện và đơn hàng. Tôi sử dụng ITT, kiểm tra SRM, đánh giá chênh lệch tỷ lệ bằng kiểm định hai tỷ lệ, điều chỉnh Holm cho bốn giả thuyết chính và kiểm tra guardrail về contribution và refund. Kết quả mô phỏng cho thấy promotion tăng purchase mạnh nhất nhưng giảm contribution; tôi không đề xuất rollout. Với campaign, tôi thực hành T-learner logistic trên tập train, đánh giá uplift ở holdout riêng bằng propensity đã biết. Cuối cùng tôi kiểm tra khả năng tái lập, viết quyết định kinh doanh và ghi rõ giới hạn.

## 12 câu hỏi quan trọng

| Câu hỏi | Phương pháp trả lời |
|---|---|
| 1. Khi nào nên A/B test? | Khi có can thiệp, kết quả đo lường được, randomization khả thi và có giả thuyết rõ. Xác định đơn vị, thời gian, MDE, metric chính, guardrails trước. |
| 2. Vì sao chọn ITT? | Giữ người dùng theo nhóm đã phân bổ dù không exposure; bảo toàn randomization. Chỉ phân tích người thực sự exposure có thể gây selection bias. |
| 3. Conversion tăng từ 11.55% lên 13.70% là bao nhiêu? | +2.15 điểm phần trăm; lift tương đối khoảng 18.6%. Không gọi hai đại lượng này là một. |
| 4. p-value nghĩa gì? | Nếu H0 và giả định mô hình đúng, xác suất quan sát thống kê cực đoan ít nhất như thực tế. Không phải xác suất H0 đúng. |
| 5. CI 95% nghĩa gì? | Thủ tục lặp lại có độ bao phủ 95% theo giả định. CI danh nghĩa campaign khoảng 1.31–2.99 pp; không phải CI điều chỉnh cho nhiều thử nghiệm. |
| 6. Chọn sample size? | Dùng baseline, MDE, alpha, power và allocation đã định trước. MDE nhỏ hơn cần nhiều người hơn. Không kéo dài tùy theo p-value. |
| 7. SRM và baseline balance khác gì? | SRM kiểm tra số lượng phân bổ so với 50/50 kỳ vọng. SMD đo chênh lệch covariate trước phân bổ; ngưỡng 0.1 chỉ là diagnostic. Không chứng minh randomization đúng tuyệt đối. |
| 8. Vì sao Holm? | Có bốn primary hypotheses; Holm kiểm soát family-wise error. Phân tích exploratory nhiều segment phải được ghi rõ. |
| 9. Vì sao promotion không nên ship? | +4.53 pp purchase nhưng contribution -3.24 USD/người và refund risk tăng; guardrail không đạt. Dữ liệu giả lập chưa đủ để triển khai thực tế. |
| 10. Uplift khác propensity mua hàng thế nào? | Uplift xấp xỉ P(Y=1|T=1,X) - P(Y=1|T=0,X); người có xác suất mua cao chưa chắc hưởng lợi từ can thiệp. |
| 11. Kiểm tra uplift như thế nào? | Tách train/holdout theo user trước huấn luyện; chỉ dùng feature trước assignment; xếp hạng dự báo; IPW holdout dùng xác suất phân bổ 0.5; so với random cùng coverage, đánh giá Qini/AUUC. |
| 12. Nếu Product muốn rollout ngay? | Trình bày effect và uncertainty, guardrail, SRM, maturity, sample size; đề xuất xác nhận độc lập, theo dõi margin/retention, rollback criteria. Không coi p-value là lệnh rollout. |

## Bài thực hành tự kiểm

1. Chạy các lệnh ở README và xem 33 test. Giải thích được mục đích của từng nhóm test.
2. Đọc SQL `v_unit_metrics`: giải thích tại sao phải aggregate event và order riêng trước khi join.
3. Mở `reports/planning_sensitivity.csv`. So sánh MDE 1 pp và 2 pp với cùng baseline/power. Vì sao thời gian tuyển mẫu khác nhau?
4. Mở `reports/baseline_balance.csv`. Kiểm tra chênh lệch device/channel, thiếu dữ liệu và cửa sổ mature.
5. Tự tính chênh lệch conversion và relative lift trực tiếp từ số lượng thành công/assignment; đối soát với báo cáo Python.
6. Tự trả lời: nếu số liệu conversion tăng nhưng margin âm thì phải khuyến nghị gì?

## Mapping với CV

- Senior/Product Data Analyst: experiment charter, event tracking, KPI definitions, data mart, guardrail decision.
- Middle Data Scientist: statistical inference, T-learner, holdout/IPW evaluation, feature leakage prevention.
- Analytics Engineer: SQL grain, conformed dimensions, source reconciliation, reproducibility and unit tests.

Mẫu bullet tiếng Anh (chỉ dùng sau khi tự hiểu và tái lập):
- Built a reproducible synthetic experimentation analytics portfolio covering four randomized user-level experiments (74,000 assignments), SQL outcome marts, ITT analysis, multiple-testing correction and business guardrails.
- Evaluated a logistic T-learner on a separate randomized holdout using inverse-propensity estimates, Qini/AUUC and targeting comparisons; documented limitations and validation requirements.
