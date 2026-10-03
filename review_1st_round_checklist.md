# Checklist chỉnh sửa luận văn sau vòng phản hồi thứ nhất

## Mục tiêu của vòng chỉnh sửa

- [x] Hoàn thiện các yêu cầu tối thiểu về tính khả thi và độ ổn định của thuật toán cho cấu hình GA chính.
- [x] Bổ sung đối chứng công bằng trên cùng không gian nghiệm.
- [x] Cập nhật cách định vị bài toán, thiết kế thực nghiệm, kết quả và giới hạn nghiên cứu.
- [ ] Bảo đảm toàn bộ số liệu trong luận văn, phụ lục và slide nhất quán, có thể tái lập.

## P0 — Việc bắt buộc làm trước

### 1. Xây dựng bộ kiểm tra tính khả thi của lời giải

- [x] Xác định rõ toàn bộ điều kiện để một tuyến được xem là khả thi.
- [x] Kiểm tra hub đầu và hub cuối của tuyến đề xuất trùng với tuyến đầu vào.
- [x] Kiểm tra mọi node trung gian tồn tại trong danh mục node.
- [x] Kiểm tra mọi node được chọn thuộc tập ứng viên hợp lệ của tuyến.
- [x] Kiểm tra điều kiện vùng của node trung gian.
- [x] Kiểm tra node trùng lặp và xử lý theo đúng giả định của bài toán.
- [x] Kiểm tra số node và cấu trúc tuyến thỏa các quy tắc đã định nghĩa.
- [x] Kiểm tra các điều kiện về năng lực xử lý và thời gian.
- [x] Kiểm tra giá trị thiếu, `NaN`, vô hạn và khoảng cách bất thường.
- [x] Tính lại khoảng cách và hàm mục tiêu độc lập, sau đó đối chiếu với giá trị do thuật toán trả về.
- [x] Ghi lại nguyên nhân của từng lời giải không khả thi.
- [x] Tổng hợp số lượng và tỷ lệ lời giải khả thi cho cấu hình GA chính `(25,75)` theo từng seed và cùng 10 seed dùng trong bảng so sánh chính.
- [x] Bổ sung cùng thống kê khả thi cho baseline Candidate Nearest Neighbor.
- [x] Bổ sung cùng thống kê khả thi cho hai biến thể GA còn lại trên cùng 10 seed.
- [x] Đưa quy trình kiểm tra vào Chương 4.
- [x] Đưa kết quả kiểm tra vào Chương 5.
- [x] Xóa nội dung “kiểm tra tính khả thi” khỏi phần hướng nghiên cứu tiếp theo.

**Kết quả thực hiện bước kiểm thử (29/09/2026):**

- Đã thêm bộ audit độc lập tại `src/utils/solution_feasibility.py`, tách riêng tính khả thi cấu trúc và vi phạm hai ràng buộc vận hành mềm.
- Đã sửa bước repair của GA để ưu tiên node chưa sử dụng, tránh tạo node trung gian trùng khi vẫn còn ứng viên hợp lệ.
- 11/11 unit test đã vượt qua.
- Smoke test trên 100 tuyến thực tế: 100/100 lượt chạy thành công, 100/100 lời giải hợp lệ về cấu trúc, 28/100 lời giải không vi phạm proxy năng lực và thời gian; sai số tuyệt đối khi tính lại khoảng cách bằng 0 trên cả 100 tuyến.
- Kết quả 28/100 chỉ là kiểm thử pipeline với lookup ước lượng từ 5.000 dòng đầu, chưa phải kết quả thực nghiệm để đưa vào luận văn.

### 2. Thiết lập thực nghiệm với 10 random seeds

- [x] Chốt danh sách 10 seed cố định từ `42` đến `51` cho mọi cấu hình trong bảng so sánh chính.
- [x] Bảo đảm dữ liệu, tham số và điều kiện dừng giống nhau giữa các seed.
- [x] Bảo đảm seed được truyền tới nguồn ngẫu nhiên Python mà GA đang sử dụng.
- [x] Lưu experiment seed và route seed trong từng bản ghi kết quả để có thể tái lập.
- [x] Chạy thử một tập nhỏ để kiểm tra pipeline trước khi chạy toàn bộ.
- [x] Ước lượng thời gian chạy và dung lượng kết quả.
- [x] Thiết lập checkpoint hoặc cơ chế tiếp tục nếu tiến trình bị gián đoạn.
- [x] Theo dõi mức sử dụng CPU, RAM, GPU và bộ nhớ GPU.
- [x] Xác nhận chương trình hiện tại không dùng GPU.
- [x] Thiết lập chạy song song theo CPU worker vì GA hiện tại không dùng GPU.

**Kết quả thiết lập (29/09/2026):**

- Danh sách seed dùng để so sánh chính: `42, 43, ..., 51`; cùng danh sách được dùng cho mọi cấu hình.
- Cấu hình `(25,75)` đã chạy thêm seed `52–61`; các kết quả này được giữ làm kiểm tra độ bền bổ sung, không trộn vào bảng so sánh 10 seed.
- RNG được cô lập trong từng đối tượng GA và mỗi tuyến nhận một route seed xác định từ experiment seed cùng `row_id`; kết quả không còn phụ thuộc cách chia batch/worker.
- Runner `experiments/run_ga_multiseed_full.py` lưu riêng từng cấu hình/seed và chỉ bỏ qua lượt đã có `complete.json`.
- Dung lượng trống khi thiết lập khoảng 379 GB; ước lượng 60 tệp kết quả cần khoảng 14 GB.
- Ba lượt toàn dữ liệu cũ mất 8.104–9.587 giây/lượt với 4 worker. Máy có 20 logical CPU; RTX 3060 12 GB gần như nhàn vì mã hiện tại là Python/CPU.

### 3. Chạy 10 seeds cho các cấu hình chính

- [x] Chạy cấu hình GA chính đã chốt `(25,75)` với 10 seed so sánh trên toàn bộ dữ liệu.
- [x] Chạy biến thể GA chỉ tối ưu khoảng cách với cùng 10 seed.
- [x] Chạy cấu hình độ nhạy `(50,100)` với cùng 10 seed.
- [x] Xác nhận baseline cùng không gian nghiệm là tất định, vì vậy không cần chạy lặp theo random seed.
- [x] Chạy cấu hình chính trên toàn bộ 919.366 tuyến hợp lệ.
- [ ] Ghi lại phiên bản mã nguồn, dữ liệu, tham số, ngày chạy và môi trường chạy.
- [x] Không ghi đè kết quả giữa các seed hoặc cấu hình.
- [x] Kiểm tra tính đầy đủ của kết quả sau mỗi lượt chạy.

**Kết quả full-run sơ bộ cấu hình `(50,50)` trước khi tinh chỉnh (29/09/2026):**

- Seed 42 đã hoàn tất trên đủ 919.366 tuyến trong 1.375,89 giây (~22,9 phút), không có tuyến lỗi.
- 919.366/919.366 lời giải hợp lệ về cấu trúc (100%); 480.074/919.366 không vi phạm hai proxy vận hành (52,22%).
- Vi phạm vận hành: 362.717 tuyến vượt proxy thời gian; 41.986 tuyến vượt proxy năng lực; 34.589 tuyến vi phạm cả hai.
- Sai số lớn nhất khi tính lại khoảng cách là `9,09e-13` km; sai số lớn nhất khi tính lại fitness bằng `0`.
- Bảy seed `42–48` có checkpoint hoàn chỉnh và được giữ lại để truy vết; full-run này đã dừng sau khi vòng xác nhận chọn `(25,75)` làm cấu hình chính, nên không dùng làm kết quả tổng hợp cuối cùng.

**Kết quả full-run chính dùng chung 10 seed `(25,75)` (cập nhật 02/10/2026):**

- Hoàn thành đủ 10/10 seed `42–51`, population 50, generation 50 trên toàn bộ 919.366 tuyến; tổng cộng 9.193.660 lượt tuyến-seed, không có lượt chạy lỗi.
- 100% lời giải hợp lệ về cấu trúc. Tỷ lệ không vi phạm cả hai proxy vận hành trung bình là 54,3087% (95% CI `[54,2987%; 54,3188%]`).
- Cải thiện khoảng cách trung bình qua 10 seed là 16,4685% (SD `0,0047` điểm phần trăm; 95% CI `[16,4651%; 16,4718%]`).
- Với ngưỡng sai số `1e-9` km, trên 9.193.530 quan sát có thể tính phần trăm cải thiện: 96,1723% cải thiện, 0,5157% không đổi và 3,3119% xấu hơn. Có 130 quan sát thiếu chỉ số này do 13 tuyến có khoảng cách lịch sử bằng 0 ở cả 10 seed.
- Thời gian chạy trung vị là 22,28 phút/seed; seed 46 mất 56,40 phút do bất thường tạm dừng/throttle.
- Kết quả 10 seed nằm tại `data/processed/ga_multiseed_full/ga_capacity_time_lc25_lt75_analysis_10seeds/`; bộ 20 seed cũ vẫn được giữ nguyên làm kiểm tra bổ sung.

**Kết quả các biến thể đối chứng/độ nhạy (hoàn tất 02/10/2026):**

- `ga_distance_only` và `ga_capacity_time_lc50_lt100` đều hoàn thành đủ 10/10 seed `42–51` trên 919.366 tuyến với population 50, generation 50 và 16 CPU worker.
- Hoàn thành đủ 20 lượt, mỗi lượt có kết quả, summary và `complete.json`; không còn tiến trình chạy nền.
- Hai kết quả full-run một seed cũ không được dùng thay thế vì được tạo trước khi bổ sung audit; distance-only cũ không lưu đúng penalty vận hành.
- Log thực nghiệm: `data/processed/ga_multiseed_full/logs/variants_10seeds_stdout.log` và `variants_10seeds_stderr.log`.
- Cả ba cấu hình đã được tổng hợp bằng cùng tập seed và cùng quy trình tại các thư mục có hậu tố `_analysis_10seeds`.

**Kiểm tra hậu chạy và nguyên tắc so sánh (02/10/2026):**

- Bảng so sánh chính chỉ sử dụng 10 seed chung `42–51` cho cả distance-only, `(25,75)` và `(50,100)`; không trộn seed `52–61` của mô hình chính vào ước lượng chính.
- Các kết quả bổ sung của `(25,75)` được giữ nguyên để truy vết và kiểm tra độ bền, không xóa hoặc ghi đè.
- Đã xác nhận không còn tiến trình Python chạy nền sau khi hoàn tất các lượt thực nghiệm.
- 11/11 unit test vượt qua sau lần cập nhật cuối.
- Chương 4–6 đã được cập nhật theo bộ kết quả 10 seed; các nhãn hình bị trùng trong Chương 2–5 và nhãn phương trình bị trùng trong Chương 3 đã được đổi thành nhãn duy nhất.
- Kiểm tra tĩnh cho thấy môi trường `figure`, `table`, `equation` và các môi trường danh sách trong Chương 4–6 cân bằng; không còn nhãn trùng trên toàn bộ các tệp chương.
- Máy hiện không có trình biên dịch LaTeX khả dụng trong dòng lệnh, vì vậy bước biên dịch PDF và kiểm tra cảnh báo hiển thị cần thực hiện trên Overleaf.

**Xử lý tuyến hai node (cập nhật sau rà soát):**

- Tuyến hai node không có node trung gian và không có biến quyết định, nên pipeline bỏ qua toàn bộ vòng tiến hóa.
- `predicted_route` được gán trực tiếp bằng `original_route`, `predicted_distance` dùng đúng `original_distance`, và mức cải thiện được ghi chính xác bằng 0; chỉ validator tính lại một lần để audit.
- Candidate Nearest Neighbor áp dụng cùng quy tắc, nên không thực hiện lại một quyết định tham lam rỗng.
- Không cần chạy lại full-run: bộ phân tích hiện tại đã phân loại mọi sai số dưới `1e-9` km là không đổi, nên điều chỉnh chỉ loại sai số dấu cỡ `1e-13` trong tệp thô tương lai và không làm thay đổi các kết luận/bảng 10 seed.

### 4. Các trường cần lưu cho mỗi lượt chạy

- [x] Tên phương pháp và cấu hình.
- [x] Random seed cấp thực nghiệm và route seed.
- [x] Mã tuyến (`row_id`).
- [x] Tuyến lịch sử và tuyến đề xuất.
- [ ] Danh sách node ứng viên của từng tuyến chưa được lưu trực tiếp trong tệp kết quả.
- [x] Giá trị hàm mục tiêu tổng hợp.
- [x] Thành phần khoảng cách.
- [x] Thành phần năng lực xử lý.
- [x] Thành phần thời gian và các mức phạt.
- [x] Trạng thái khả thi và nguyên nhân vi phạm, nếu có.
- [ ] Số thế hệ hoặc số lần đánh giá lời giải.
- [x] Thời gian chạy.
- [x] Thông tin lỗi hoặc timeout.

## P1 — Đối chứng và phân tích kết quả

### 5. Bổ sung baseline trên cùng không gian nghiệm

- [x] Chọn và triển khai Candidate Nearest Neighbor làm baseline.
- [x] Điều chỉnh Nearest Neighbor để dùng cùng tập node ứng viên theo từng vị trí/vùng.
- [ ] Cân nhắc Random Search hoặc Local Search nếu cần thêm đối chứng.
- [x] Giữ cố định cùng hub đầu và hub cuối.
- [x] Sử dụng cùng tập node ứng viên.
- [x] Áp dụng cùng bộ audit cấu trúc và hai proxy vận hành.
- [x] Đánh giá bằng cùng hàm mục tiêu `(25,75)` và cùng bộ chỉ số.
- [x] Giải thích chênh lệch ngân sách: baseline tất định, chọn tham lam một lần; GA dùng population 50 × generation 50 và 10 seed.
- [x] Tách ảnh hưởng của thuật toán tìm kiếm khỏi ảnh hưởng của không gian nghiệm bằng cách giữ nguyên hai hub, candidate map và hàm đánh giá.

**Kết quả baseline cùng không gian nghiệm (01/10/2026):**

- Candidate Nearest Neighbor chọn node hợp lệ gần node vừa chọn nhất tại từng vị trí, ưu tiên node chưa sử dụng; phương pháp hoàn toàn tất định nên chỉ chạy một lần.
- Full-run hoàn thành 919.366/919.366 tuyến trong 73,34 giây với 16 shard; đủ 16/16 checkpoint, không có tuyến lỗi, 100% lời giải hợp lệ về cấu trúc.
- Baseline cải thiện khoảng cách trung bình 11,1103%; khoảng cách đề xuất trung bình 533,4405 km proxy; fitness `(25,75)` trung bình 638,2993.
- Capacity penalty trung bình là 3,1508; time penalty trung bình là 0,3478; 317.926 tuyến (34,5810%) không vi phạm cả hai proxy vận hành.
- So với baseline, GA trung bình 10 seed tăng mức cải thiện khoảng cách thêm 5,3581 điểm phần trăm (95% CI `[5,3291; 5,3872]`), giảm khoảng cách 38,0104 km proxy (95% CI `[-38,2366; -37,7841]`) và giảm fitness chung 124,3827 (95% CI `[-127,6130; -121,1524]`).
- GA giảm capacity penalty trung bình 3,0148 và time penalty 0,1467; tỷ lệ không vi phạm hai proxy vận hành cao hơn 19,7277 điểm phần trăm.
- Xét theo từng tuyến, GA có fitness trung bình tốt hơn trên 777.309 tuyến (84,5484%) và khoảng cách trung bình tốt hơn trên 683.488 tuyến (74,3434%).
- Kết quả baseline: `data/processed/candidate_nearest_neighbor_full/`; đối chiếu ghép cặp: `data/processed/comparisons/candidate_nn_vs_ga_lc25_lt75/`.

### 6. Tổng hợp thống kê qua 10 seeds

- [x] Tính mean cho từng chỉ số.
- [x] Tính median cho từng chỉ số.
- [x] Tính standard deviation.
- [x] Tính min–max.
- [x] Tính khoảng tin cậy 95% khi phù hợp.
- [x] Báo cáo tỷ lệ lời giải khả thi.
- [x] Báo cáo tỷ lệ tuyến cải thiện, không đổi và xấu hơn tuyến lịch sử.
- [x] Báo cáo mức cải thiện khoảng cách và các chỉ báo vận hành.
- [x] Báo cáo thời gian chạy và độ biến động thời gian chạy.
- [x] Phân biệt kết quả trung bình qua 10 seed với kết quả `best-of-10`.
- [x] Không chỉ chọn seed tốt nhất làm kết quả đại diện.

**Thống kê độ ổn định của cấu hình chính `(25,75)` trên 10 seed (02/10/2026):**

- Cải thiện trung bình theo tuyến khi lấy trung bình 10 seed là 16,4685%; trung bình `best-of-10` là 18,1574% và trung bình `worst-of-10` là 13,6656%.
- Trung vị độ lệch chuẩn theo tuyến là 0,6170 điểm phần trăm; phân vị 95% là 6,2864 điểm phần trăm.
- 823.932 tuyến (89,6196%) cải thiện trong cả 10 seed; 910.218 tuyến (99,0050%) cải thiện trong ít nhất một seed.
- 5.084 tuyến (0,5530%) xấu hơn trong cả 10 seed; 89.807 tuyến (9,7684%) xấu hơn trong ít nhất một seed.
- 355.918 tuyến (38,7134%) không vi phạm hai proxy vận hành trong cả 10 seed; 660.751 tuyến (71,8703%) đạt trạng thái này trong ít nhất một seed; 258.615 tuyến (28,1297%) không đạt ở seed nào.
- Các bảng chi tiết: `seed_summaries.csv`, `seed_metrics_with_ci.csv`, `route_stability_summary.csv`, `route_stability_overview.csv` và `analysis_manifest.json` trong thư mục phân tích nói trên.

### 7. Phân tích độ ổn định và độ nhạy

- [x] So sánh phân bố kết quả giữa 10 seed chung cho cấu hình chính `(25,75)`.
- [x] Xác định các tuyến ổn định qua nhiều seed.
- [x] Xác định các tuyến có kết quả biến động lớn bằng độ lệch chuẩn và khoảng min–max theo tuyến.
- [x] Kiểm tra cấu hình `(50,50)` còn phù hợp sau vòng xác nhận nhiều seed.
- [x] So sánh cấu hình chính `(25,75)` với tối ưu khoảng cách và `(50,100)` trên cùng 10 seed.
- [x] Phân tích đánh đổi giữa khoảng cách và các chỉ báo vận hành.
- [x] Phân tích định lượng các trường hợp tuyến đề xuất xấu hơn, không cải thiện hoặc biến động cao.
- [x] Tính khoảng tin cậy 95% và paired differences trên cùng năm seed.

**So sánh chính trên cùng 10 seed `42–51` (02/10/2026):**

- Distance-only đạt cải thiện khoảng cách cao nhất, 17,0858% (95% CI `[17,0835%; 17,0882%]`), nhưng tỷ lệ không vi phạm hai proxy vận hành chỉ 39,8371% và fitness khi đánh giá chung theo `(25,75)` là 544,5540.
- Cấu hình chính `(25,75)` đạt cải thiện 16,4685%, khả thi vận hành 54,3087% và fitness chung thấp nhất, 513,9167 (95% CI `[513,8965; 513,9369]`).
- Cấu hình `(50,100)` đạt cải thiện 16,3100%, khả thi vận hành cao nhất 56,0124% và fitness chung 514,1236.
- So với `(25,75)`, distance-only cải thiện khoảng cách thêm 0,6174 điểm phần trăm nhưng giảm khả thi vận hành 14,4716 điểm và làm fitness chung xấu hơn 30,6374.
- So với `(25,75)`, `(50,100)` tăng khả thi vận hành 1,7036 điểm phần trăm nhưng giảm cải thiện khoảng cách 0,1584 điểm và làm fitness chung xấu hơn 0,2069.
- Ở cấp tuyến, `(25,75)` có fitness chung tốt hơn distance-only trên 73,8460% tuyến; so với `(50,100)`, `(25,75)` tốt hơn trên 43,7506%, `(50,100)` tốt hơn trên 32,2801% và hòa trên 23,9693%.
- Kết quả củng cố lựa chọn `(25,75)` là điểm cân bằng theo hàm mục tiêu đã chốt; `(50,100)` vẫn hữu ích khi ưu tiên vận hành hơn khoảng cách.
- Bảng đầy đủ: `data/processed/comparisons/ga_variants_10seeds/method_summary_with_ci.csv` và `paired_seed_differences_vs_main.csv`.

**Phân tích các tuyến xấu hơn và biến động cao (02/10/2026):**

- Áp dụng ngưỡng `1e-9` km để xem sai số Haversine nhỏ hơn ngưỡng là không đổi; nhờ đó 1.338 tuyến hai node không còn bị gắn nhầm là xấu hơn do sai số dấu cỡ `1e-13`.
- Có 5.084 tuyến (0,5530%) xấu hơn trong cả 10 seed. Khoảng cách lịch sử trung bình của nhóm này là 205,91 km, thấp hơn nhiều mức 563,21 km của toàn bộ dữ liệu; mức cải thiện trung bình là `-7,4679%`.
- Nhóm xấu hơn cố định chỉ không vi phạm hai proxy vận hành trong trung bình 25,8556% số seed, cho thấy đây không chỉ là sự đánh đổi khoảng cách để đạt khả thi vận hành.
- Tuyến ba node chiếm 3.045/5.084 trường hợp xấu hơn cố định; tỷ lệ xấu hơn cố định giảm từ 1,5928% ở tuyến ba node xuống 0,3662% ở tuyến bốn node và 0,1290% ở tuyến năm node.
- Có 45.968 tuyến thuộc 5% biến động cao nhất, với ngưỡng độ lệch chuẩn cải thiện 6,2864 điểm phần trăm; khoảng cách lịch sử trung bình của nhóm này là 201,16 km.
- Các kết quả cho thấy tỷ lệ phần trăm nhạy hơn trên tuyến ngắn và không gian lựa chọn nhỏ; đây là bằng chứng mô tả, không phải kết luận nhân quả.
- Chi tiết: `data/processed/analysis/ga_main_failure_cases_10seeds/`.

**Phân tích lại các nhóm tuyến trên cùng 10 seed (02/10/2026):**

- Đã thay các bảng phân nhóm một seed cũ bằng thống kê cấp tuyến tổng hợp trên 10 seed `42–51` cho phạm vi địa lý, tứ phân vị khoảng cách và nhóm lượng đơn.
- Các cột Improved/Worse trong bảng mới được định nghĩa rõ là cải thiện/xấu hơn trong cả 10 seed, không còn trộn với tỷ lệ của một seed đại diện.
- Đã cập nhật Bảng phân nhóm và Hình 5.7 trong Chương 5; hình mới được tạo trực tiếp từ các CSV 10 seed.
- Kết quả và manifest: `data/processed/analysis/ga_main_subgroups_10seeds/`.
- Script tái lập: `experiments/analyze_ga_subgroups_10seeds.py` và `experiments/build_ga_subgroup_figure_10seeds.py`.

**Thiết kế bổ sung sau khi rà soát lưới hệ số (29/09/2026):**

- Lưới cũ chỉ gồm `{50, 100, 200} × {50, 100, 200}`; `(50,50)` nằm ở biên dưới nên chưa đủ cơ sở gọi là tối ưu.
- Tạm dừng full-run `(50,50)` tại 7 checkpoint hoàn chỉnh (seed 42–48); lượt seed 49 đang tính dở không tạo kết quả và đã được dừng.
- Vòng sàng lọc cục bộ dùng 9 cặp `{25, 50, 75} × {25, 50, 75}` và ba điểm biên `(0,0)`, `(0,50)`, `(50,0)`.
- Mỗi cặp chạy ba seed `42–44`, population 20, generation 10 trên cùng mẫu tuning 10% cố định.
- Cấu hình không được chọn chỉ theo cải thiện khoảng cách; tiêu chí gồm tỷ lệ khả thi vận hành, vi phạm năng lực/thời gian, tỷ lệ tuyến xấu đi và vị trí trên Pareto frontier.
- Sau sàng lọc, 3–4 cấu hình Pareto/knee point được xác nhận với năm seed, population 50 và generation 50; full-run so sánh cuối cùng dùng chung 10 seed.

**Kết quả sàng lọc cục bộ (29/09/2026):**

- Hoàn thành 36/36 lượt trên đúng 91.937 tuyến; mỗi cặp có ba seed `42–44`; tổng thời gian 601,53 giây.
- `(0,0)` đạt cải thiện khoảng cách cao nhất (11,917%) nhưng khả thi vận hành thấp nhất (40,553%).
- `(0,50)` là knee point nếu chỉ xét khoảng cách và tỷ lệ khả thi, nhưng capacity penalty trung bình là 0,932, cao hơn khoảng 6–7 lần các cấu hình có `lambda_capacity > 0`; vì vậy chỉ giữ làm ablation.
- Trong lưới cục bộ, tỷ lệ khả thi tăng từ 44,293% tại `(25,25)` lên 46,976% tại `(75,75)`, trong khi cải thiện khoảng cách giảm từ 11,512% xuống 11,154%.
- `(25,50)` đạt 11,386% cải thiện và 45,805% khả thi; `(50,50)` đạt 11,308% và 45,851%; chênh lệch khả thi rất nhỏ nhưng `(25,50)` tốt hơn về khoảng cách.
- Bốn cấu hình được chọn cho xác nhận sâu: `(25,50)`, `(50,50)`, `(25,75)` và `(75,75)`.
- Bảng đầy đủ: `data/processed/ga_lambda_local_tuning_10pct/pair_summary.csv`; toàn bộ 36 summary và marker đều đã được kiểm tra tồn tại.

**Kết quả xác nhận sâu và cấu hình được chốt (30/09/2026):**

- Hoàn thành 20/20 lượt: bốn cấu hình, mỗi cấu hình chạy năm seed `42–46`, population 50, generation 50 trên cùng 91.937 tuyến.
- Tất cả cấu hình đều nằm trên Pareto frontier nếu chỉ xét cải thiện khoảng cách và tỷ lệ khả thi vận hành.

| Cấu hình | Cải thiện khoảng cách TB | Khả thi vận hành | Capacity penalty TB | Time penalty TB | Tuyến xấu đi |
| --- | ---: | ---: | ---: | ---: | ---: |
| `(25,50)` | 16,510% | 52,200% | 0,129035 | 0,281639 | 2,905% |
| `(50,50)` | 16,465% | 52,257% | 0,125340 | 0,281820 | 2,991% |
| `(25,75)` | 16,385% | 54,387% | 0,129525 | 0,272227 | 3,413% |
| `(75,75)` | 16,314% | 54,457% | 0,123864 | 0,272654 | 3,567% |

- So với `(50,50)`, `(25,75)` tăng tỷ lệ khả thi vận hành 2,130 điểm phần trăm, CI 95% `[2,047; 2,212]`; time penalty giảm 0,009593, CI 95% `[-0,009883; -0,009303]`.
- Đổi lại, `(25,75)` giảm mức cải thiện khoảng cách 0,080 điểm phần trăm, CI 95% `[-0,091; -0,069]`, và tăng tỷ lệ tuyến xấu đi 0,421 điểm phần trăm, CI 95% `[0,397; 0,446]`.
- `(75,75)` chỉ tăng thêm khoảng 0,070 điểm phần trăm khả thi so với `(25,75)`, nhưng giảm thêm khoảng 0,071 điểm phần trăm cải thiện khoảng cách và làm tăng thêm tỷ lệ tuyến xấu đi. Vì vậy `(75,75)` thiên về penalty hơn nhưng không phải knee point khoảng cách–khả thi.
- **Chốt `(25,75)` làm cấu hình chính** theo quy tắc knee point giữa cải thiện khoảng cách và khả thi vận hành. Trong vòng xác nhận trên mẫu, giữ `(50,50)` làm cấu hình tham chiếu và `(75,75)` làm điểm thiên về vận hành; đánh giá cuối trên toàn dữ liệu sử dụng `(50,100)` làm cấu hình độ nhạy theo thiết kế ban đầu.
- Kết quả có CI: `data/processed/ga_lambda_confirmation_10pct/analysis/confirmation_summary_with_ci.csv`.
- Paired differences so với `(50,50)`: `data/processed/ga_lambda_confirmation_10pct/analysis/paired_differences_vs_50_50.csv`.
- Full-run `(25,75)` sau đó đã hoàn thành 20 seed; bảng so sánh chính chỉ dùng 10 seed chung `42–51`, còn seed `52–61` được giữ làm kiểm tra bổ sung.

## P1 — Chỉnh sửa nội dung luận văn

**Trạng thái vòng sửa theo từng chương (03/10/2026):** Chương 1--5 đã được review và approve; Chương 6 đã sửa xong và đang chờ review. Trong lượt này chỉ sửa các tệp chương liên quan, giữ nguyên citation/source nếu nội dung nguồn không thay đổi và không chỉnh sửa file hình.

### 8. Chương 1 — Mục tiêu, phạm vi và tên gọi bài toán

- [x] Không đặt mục tiêu phải chứng minh bài toán hoàn toàn khác VRP.
- [x] Định vị bài toán là một biến thể hoặc trường hợp chuyên biệt có liên hệ với VRP.
- [x] Nêu rõ hai đầu mút của từng tuyến được cố định.
- [x] Nêu rõ quyết định tối ưu là lựa chọn/thay thế node trung gian.
- [x] Nêu rõ luận văn tối ưu từng tuyến riêng lẻ.
- [x] Nêu rõ các thành phần của VRP tổng quát chưa được xét.
- [x] Không xem sự khác biệt với VRP là đóng góp chính.
- [x] Nhấn mạnh đóng góp ứng dụng trên dữ liệu logistics quy mô lớn.
- [x] Kiểm tra tên đề tài và thuật ngữ được dùng nhất quán trong toàn luận văn.

**Trạng thái:** Đã được người viết approve. Không có hình cần thay đổi.

### 9. Chương 2 — Tổng quan nghiên cứu

- [x] Rà soát mức độ chồng lấn giữa các nhóm công trình.
- [x] Giữ nguyên 5 nhóm nghiên cứu theo quyết định của người viết; không gộp thành 4 nhóm.
- [x] Hạn chế trình bày tuần tự từng bài báo bằng đoạn tổng hợp theo vai trò phương pháp.
- [x] Giữ hình tổng quan năm nhóm và cấu trúc nguồn hiện có; chỉ cập nhật bảng khi nội dung thay đổi thực sự yêu cầu.
- [x] So sánh bài toán, dữ liệu, phương pháp, mục tiêu, ràng buộc và kết quả ở mức cần thiết cho khoảng trống nghiên cứu.
- [x] Làm rõ khoảng trống nghiên cứu dẫn tới thiết kế của luận văn.
- [x] Phân biệt rõ `NN-Historical` và `NN-Candidate`; xác định `NN-Candidate` là baseline dùng cùng các tập ứng viên theo vị trí, không phải thuật toán đề xuất mới.
- [x] Giữ nguyên toàn bộ citation key của Chương 2 trong lượt chỉnh sửa này.
- [ ] Nếu hội đồng yêu cầu audit thư mục đầy đủ, đối chiếu thủ công metadata của toàn bộ 50 nguồn với bản công bố gốc.

**Kết quả chỉnh Chương 2 — đã được người viết approve:**

- Giữ nguyên năm nhóm tổng quan nghiên cứu và hình phân nhóm hiện có.
- Tách rõ `NN-Historical` và `NN-Candidate`: phương pháp đầu chỉ sắp xếp lại node trung gian lịch sử; phương pháp sau chọn tham lam từ cùng các tập ứng viên theo vị trí như GA.
- GA vẫn là phương pháp đề xuất duy nhất; `NN-Candidate` chỉ là baseline đối chứng và không được mô tả như một thuật toán mới của luận văn.
- Giữ HGS trong nhóm phương pháp tiến hóa hiện đại nhưng nêu rõ không thể áp dụng trực tiếp cho biểu diễn lựa chọn node theo vị trí.
- Không thay đổi danh sách nguồn hoặc citation key trong Chương 2.
- Không có hình bắt buộc phải vẽ lại ở Chương 2.

### 10. Chương 3 — Dữ liệu và tiền xử lý

- [x] Giữ phần chất lượng dữ liệu, EDA và tiền xử lý vì đây là thành phần của nghiên cứu ứng dụng.
- [x] Với mỗi bước tiền xử lý, giải thích vấn đề và tác động tới mô hình.
- [x] Kiểm tra lại các số liệu: 920.523 bản ghi, 979 node và 919.366 tuyến hợp lệ.
- [x] Giải thích rõ việc loại 2 tuyến rỗng và 1.155 tuyến một node.
- [x] Phân biệt dữ liệu quan sát, dữ liệu biến đổi bảo mật và biến ước lượng.
- [x] Làm rõ giới hạn của khoảng cách Haversine trên tọa độ đã biến đổi.
- [x] Làm rõ cách ước lượng năng lực xử lý và thời gian.
- [x] Kiểm tra nguy cơ data leakage; ghi rõ lookup được ước lượng và đánh giá trên cùng giai đoạn dữ liệu, nên chưa phải kiểm chứng ngoài mẫu theo thời gian.
- [ ] Chuyển biểu đồ mô tả ít liên quan sang phụ lục nếu chương quá dài.

**Trạng thái:** Đã được người viết approve. Chương 3 hiện là tệp tự chứa, đã tích hợp EDA và tiền xử lý. Tuyến hai node được sao chép nguyên trạng và không chạy GA. Hình `3.4.23_nn_initial_gap.png` chỉ cần đổi nhãn “NN” thành `NN-Historical` nếu người viết muốn đồng bộ tuyệt đối; dữ liệu hình không thay đổi.

### 11. Chương 4 — Phương pháp và thiết kế thực nghiệm

- [x] Mô tả bộ kiểm tra tính khả thi.
- [x] Mô tả thiết kế 10 random seeds.
- [x] Công bố danh sách hoặc quy tắc chọn seed.
- [x] Mô tả cách kiểm soát các nguồn ngẫu nhiên.
- [x] Mô tả `NN-Candidate` dùng cùng các tập ứng viên theo vị trí với GA và nêu rõ ngân sách tìm kiếm khác nhau.
- [x] Làm rõ quy trình chọn cấu hình `(25,75)`.
- [x] Phân biệt giai đoạn khảo sát trên mẫu 10% và giai đoạn đánh giá cuối.
- [x] Mô tả cấu hình phần cứng và phần mềm.
- [x] Mô tả tiêu chí dừng và ngân sách tính toán.
- [x] Mô tả cách tổng hợp thống kê và so sánh phương pháp.
- [x] Bảo đảm không dùng tập đánh giá cuối để chọn siêu tham số mà không giải thích.

**Trạng thái:** Đã được người viết approve. Không chỉnh sửa file hình. Cần người viết cập nhật:

- `4.1.1_working_proces.png`: thể hiện Historical, `NN-Historical`, `NN-Candidate`, GA và bước kiểm định độc lập.
- `4.5.1_experiment_design.png`: thể hiện chuỗi quick ablation → lưới 9 cặp → 12 cặp × 3 seed → 4 cấu hình × 5 seed → chọn `(25,75)` → ba cấu hình GA × 10 seed.

### 12. Chương 5 — Kết quả

- [x] Bổ sung kết quả kiểm tra tính khả thi.
- [x] Bổ sung kết quả tổng hợp qua 10 seed.
- [x] Bổ sung độ phân tán và khoảng tin cậy, không chỉ báo cáo trung bình.
- [x] Bổ sung `NN-Candidate` dùng cùng các tập ứng viên theo vị trí với GA.
- [x] So sánh với Historical, `NN-Historical` và `NN-Candidate`.
- [x] Phân tích cấu hình `(25,75)`, tối ưu khoảng cách và `(50,100)`.
- [x] Phân tích độ ổn định theo tuyến và theo seed.
- [x] Phân tích các trường hợp thành công, thất bại và ngoại lệ.
- [x] Phân biệt ý nghĩa thống kê với ý nghĩa vận hành.
- [x] Không diễn giải khoảng cách Haversine là quãng đường thực tế.
- [x] Không khẳng định khả năng triển khai thực tế vượt quá bằng chứng hiện có.

**Trạng thái:** Đã được người viết approve.

**Kết quả chỉnh Chương 5:**

- Chuẩn hóa ba baseline thành Historical, `NN-Historical` và `NN-Candidate`; GA vẫn là phương pháp đề xuất duy nhất.
- Bổ sung bảng xác nhận bốn cấu hình trên năm seed và giải thích `(25,75)` là điểm cân bằng theo ưu tiên thiết kế, không phải tối ưu phổ quát.
- Bảng so sánh cuối chỉ dùng cùng 10 seed `42–51` cho ba cấu hình GA; đã xóa nội dung về 10 seed bổ sung khỏi chương.
- Cập nhật đúng kết quả `NN-Candidate`, ba cấu hình GA, độ ổn định, failure analysis và các bảng phân nhóm 10 seed.
- Phân biệt hợp lệ cấu trúc, không vi phạm hai proxy và khả thi vận hành thực tế; dùng “đơn vị khoảng cách quy ước” thay cho diễn giải quãng đường thực.
- Giữ nguyên sáu citation key của Chương 5; kiểm tra tĩnh không phát hiện label trùng, đối tượng không được dẫn chiếu hoặc môi trường LaTeX mất cân bằng.
- Rà soát lần hai ngày 03/10/2026: giới hạn kết luận `(50,50)` về đúng lưới ban đầu; công khai mẫu tuning 10% nằm trong full-data; bổ sung 13 tuyến không có improvement percentage; làm rõ CI được tính qua seed; bỏ các diễn giải nhân quả và nguyên nhân runtime chưa được artifact xác nhận; sửa kết chương để không tạo cảm giác chọn mô hình bằng kết quả full-data.

**Hình Chương 5 cần người viết cập nhật:**

- `5.1_baseline_comparison.png`: đổi nhãn Nearest Neighbor thành `NN-Historical`; số liệu không đổi.
- `5.5_full_model_comparison.png`: vẽ lại theo bảng cuối gồm ba baseline và ba cấu hình GA.
- `5.6_tradeoff.png`: vẽ lại bằng kết quả trung bình đúng 10 seed `42–51`.
- `5.2`, `5.3`, `5.4` không cần thay đổi; `5.7_group_small_multiples.png` hiện khớp số liệu phân nhóm 10 seed.

**Cập nhật notebook hình Chương 5 (03/10/2026):** Đã sửa `notebooks/chapter5_visualization.ipynb`, chạy lại thành công và tạo đủ bảy tệp `5.1`--`5.7` dạng PNG 300 DPI. Hình 5.5 dùng ba baseline và ba cấu hình GA; Hình 5.6--5.7 dùng đúng kết quả 10 seed `42–51`; notebook không còn tạo SVG hoặc Hình 5.8.

### 13. Chương 6 — Kết luận, giới hạn và hướng phát triển

- [x] Cập nhật kết luận dựa trên kết quả 10 seed.
- [x] Cập nhật kết luận về tỷ lệ lời giải hợp lệ cấu trúc và tỷ lệ không vi phạm hai proxy.
- [x] Xóa “chạy nhiều random seed” khỏi hướng phát triển.
- [x] Không đưa kiểm tra cấu trúc lời giải vào hướng phát triển; phân biệt validator đã thực hiện với kiểm chứng vận hành cần dữ liệu nghiệp vụ mới.
- [x] Giữ giới hạn về khoảng cách đường bộ thực.
- [x] Giữ giới hạn về ràng buộc vận hành chưa đầy đủ.
- [x] Giữ giới hạn về tác động cộng dồn ở cấp toàn mạng.
- [x] Giữ giới hạn về việc chưa kiểm chứng thực địa.
- [x] Đề xuất thử nghiệm trên dữ liệu và mạng đường bộ thực tế.
- [x] Đề xuất pilot với chuyên gia hoặc đơn vị vận hành.
- [x] Đề xuất tối ưu đồng thời nhiều tuyến, phân công xe và lịch vận hành.
- [x] Đề xuất đánh giá tải cộng dồn và tắc nghẽn tại node.
- [x] Đề xuất so sánh với HGS và các phương pháp hiện đại trên cùng formulation và ngân sách tương đương.

**Trạng thái:** Đã sửa xong, đang chờ người viết review và approve. Chương 6 không có hình cần cập nhật.

**Kết quả chỉnh Chương 6:**

- Đồng bộ ba baseline thành Historical, \`NN-Historical\` và \`NN-Candidate\`; xác định GA là phương pháp đề xuất chính.
- Tổng kết đúng quy trình chọn \`(25,75)\`, ba cấu hình GA và kết quả trên cùng 10 seed \`42–51\`.
- Phân biệt tỷ lệ không vi phạm hai proxy với khả thi vận hành thực tế; giới hạn kết luận ở mức proof-of-concept.
- Ghi rõ khoảng tin cậy được tổng hợp qua seed, 13 tuyến có khoảng cách lịch sử bằng 0 và mẫu tuning 10% không phải hold-out độc lập.
- Nêu rõ tuyến hai node được sao chép nguyên trạng, không chạy vòng lặp GA.
- Giữ các giới hạn về road network, hard constraints, tối ưu toàn mạng và kiểm chứng thực địa; bỏ yêu cầu chạy thêm seed khỏi hướng tương lai.
- Giải thích vì sao HGS-CVRP không thể dùng trực tiếp và chỉ đề xuất đối chứng sau khi điều chỉnh representation, decoder và ngân sách đánh giá.

## P2 — Công việc mở rộng nếu còn thời gian

### 14. Đánh giá khả năng triển khai Hybrid Genetic Search

- [x] Kiểm tra mức độ tương thích của HGS với biểu diễn bài toán hiện tại: HGS-CVRP không phải bộ giải thay thế trực tiếp cho vector lựa chọn theo vị trí.
- [x] Xác định các thành phần cần điều chỉnh: representation/decoder, local search giữ candidate membership, penalty và ngân sách đánh giá.
- [x] Ước lượng tối thiểu 3–5 ngày làm việc cho triển khai, smoke test và kiểm tra công bằng, chưa gồm full-run; không phù hợp với hạn nộp hiện tại.
- [x] Không triển khai trong bản hiện tại vì chưa thể bảo đảm tính đúng đắn và so sánh công bằng.
- [x] Giải thích rõ quyết định trong Chương 6 và giữ HGS ở phần nghiên cứu liên quan/hướng phát triển.

## Kiểm tra tính tái lập và quản lý kết quả

- [ ] Lưu cấu hình thực nghiệm trong tệp có kiểm soát phiên bản.
- [ ] Lưu mã commit hoặc phiên bản mã nguồn cho từng đợt chạy.
- [x] Lưu log lỗi và log tiến trình.
- [x] Có quy tắc đặt tên thư mục/tệp theo phương pháp, cấu hình và seed.
- [x] Tách kết quả thô và kết quả đã tổng hợp.
- [x] Viết script tổng hợp tự động để tránh chép số liệu thủ công.
- [x] Kiểm tra một số tuyến thủ công để xác nhận pipeline.
- [ ] Sao lưu kết quả trước khi chạy bước tổng hợp hoặc làm sạch.

## Kiểm tra bản thảo trước khi gửi lại

- [ ] Số liệu trong phần tóm tắt, các chương và kết luận khớp nhau.
- [x] Tên cấu hình và ký hiệu hệ số nhất quán trong Chương 1 và Chương 4–6.
- [x] Mọi bảng, hình và thuật toán đều được dẫn chiếu trong nội dung.
- [ ] Tiêu đề, đơn vị và chú thích bảng/hình đầy đủ.
- [x] Các tuyên bố thực nghiệm chính trong Chương 5–6 đều có bảng, hình hoặc kết quả hỗ trợ.
- [x] Phân biệt rõ kết quả trên mẫu 10% và toàn bộ dữ liệu.
- [x] Phân biệt rõ kết quả đại diện ở giai đoạn sơ bộ, trung bình 10 seed và `best-of-10`.
- [ ] Kiểm tra lỗi chính tả, thuật ngữ tiếng Việt/tiếng Anh và định dạng trích dẫn.
- [ ] Cập nhật mục lục, danh mục bảng, danh mục hình và phụ lục.
- [ ] Biên dịch bản PDF cuối và kiểm tra lỗi hiển thị.
- [ ] Đồng bộ đủ thư mục `HangLT/Figures` với Overleaf và tải hình mới `Chapter5/5.7_group_small_multiples.png` lên dự án.

**Kết quả kiểm tra tĩnh cuối ngày 02/10/2026:**

- Đã kiểm tra 7 tệp TeX: 119 nhãn và 73 tham chiếu; không có nhãn trùng, tham chiếu thiếu, hình/bảng/thuật toán chưa được dẫn chiếu hoặc môi trường `begin/end` mất cân bằng.
- Đã kiểm tra 50 khóa trích dẫn đang dùng với 52 mục BibTeX; không có khóa thiếu hoặc khóa trùng.
- Bộ kiểm thử mã nguồn đạt 12/12 bằng `unittest`, bao gồm tính tái lập theo seed, kiểm tra tính khả thi, Candidate Nearest Neighbor và xử lý tuyến hai node.
- Chưa thể xác nhận bố cục PDF tại máy cục bộ do chưa có LaTeX compiler; cần biên dịch trên Overleaf và rà tràn lề, ngắt trang, mục lục, danh mục bảng/hình trước khi nộp.
- Bản local hiện chỉ chứa hình mới `5.7_group_small_multiples.png`; 19 hình cũ được tham chiếu trong TeX không có trong workspace, nên cần xác nhận chúng vẫn tồn tại trên Overleaf trước khi biên dịch.

## Hồ sơ và chuẩn bị phản biện

- [ ] Hoàn thành các hồ sơ cần nộp đúng hạn.
- [ ] Tiếp tục cập nhật luận văn sau mốc nộp hồ sơ.
- [ ] Chuẩn bị bản luận văn mới nhất để gửi cán bộ phản biện.
- [ ] Chuẩn bị slide từ số liệu của bản cập nhật mới nhất.
- [ ] Kiểm tra số liệu giữa slide và luận văn.
- [x] Chuẩn bị câu trả lời về quan hệ giữa bài toán và VRP.
- [x] Chuẩn bị câu trả lời về tính khả thi của lời giải.
- [x] Chuẩn bị câu trả lời về 10 random seeds và độ ổn định.
- [x] Chuẩn bị câu trả lời về sự công bằng của baseline.
- [x] Chuẩn bị câu trả lời về lý do không triển khai HGS trực tiếp trong bản hiện tại.

**Câu trả lời ngắn để chuẩn bị phản biện:**

- **Quan hệ với VRP:** Bài toán được xem là trường hợp chuyên biệt có liên hệ với họ VRP. Luận văn tối ưu độc lập từng tuyến, giữ hai đầu mút và số vị trí, rồi chọn node trung gian theo candidate set; chưa giải đồng thời phân công xe, gom khách hàng, lịch và tải toàn mạng.
- **Tính khả thi:** Validator độc lập xác nhận 100% lời giải full-run hợp lệ về cấu trúc. Tỷ lệ 54,3087% của mô hình chính là tỷ lệ không vi phạm hai proxy mềm capacity/time, không phải tuyên bố 54,3087% tuyến khả thi ngoài thực địa.
- **Mười seed:** Ba cấu hình chính dùng chung seed `42–51`, dữ liệu và ngân sách p50/g50. Mức cải thiện trung bình của `(25,75)` là 16,4685% với SD 0,0047 điểm phần trăm; phân tích cấp tuyến vẫn được báo cáo để không che khuất biến động cục bộ.
- **Công bằng baseline:** Candidate Nearest Neighbor dùng cùng candidate map và cùng hàm đánh giá với GA, nên kiểm soát được không gian nghiệm; tuy nhiên ngân sách tìm kiếm nhỏ hơn, vì vậy luận văn nêu rõ đây chưa phải so sánh ngang bằng về chi phí tính toán.
- **HGS:** HGS-CVRP giả định cấu trúc customer--vehicle khác vector lựa chọn theo vị trí. Đưa HGS vào cần adapter/decoder, local search bảo toàn candidate membership, penalty tương thích và ngân sách ngang bằng; triển khai vội sẽ tạo đối chứng sai nên được giữ cho nghiên cứu tiếp theo.

## Tiêu chí hoàn thành vòng review thứ nhất

- [x] Có bộ kiểm tra tính khả thi và báo cáo kết quả kiểm tra cho cấu hình chính.
- [x] Hoàn thành 10 random seeds chung cho ba cấu hình GA; giữ thêm 10 seed của cấu hình chính làm kiểm tra bổ sung.
- [x] Có thống kê độ ổn định và độ phân tán cho cấu hình GA chính.
- [x] Có ít nhất một baseline trên cùng không gian nghiệm.
- [x] Chương 1 định vị bài toán hợp lý trong quan hệ với VRP.
- [x] Chương 4 mô tả thiết kế thực nghiệm multi-seed, validator và baseline mới.
- [x] Chương 5 phản ánh kết quả 10 seed, baseline, độ ổn định và failure analysis.
- [x] Chương 6 không còn đưa yêu cầu thực nghiệm tối thiểu vào hướng phát triển.
- [ ] Bản PDF, phụ lục kết quả và slide sử dụng số liệu nhất quán.
