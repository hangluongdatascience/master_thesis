# Tiến độ luận văn

## Log ngày 2026-06-11

### Trạng thái hiện tại

Project đã có pipeline chạy end-to-end cho 3 phương pháp:

- Historical baseline
- Nearest Neighbor
- Genetic Algorithm (GA)

Các kết quả đã được sinh trong thư mục `data/processed`.

### Bảng kết quả hiện tại

| Method | Total routes | Valid routes | Failed routes | Avg original km | Avg predicted km | Avg improvement km | Avg improvement % |
|---|---:|---:|---:|---:|---:|---:|---:|
| Historical baseline | 920,523 | 920,523 | 0 | 562.51 | 562.51 | 0.00 | 0.00% |
| Nearest Neighbor | 920,523 | 920,523 | 0 | 562.51 | 542.80 | 19.70 | 3.75% |
| Genetic Algorithm | 920,523 | 916,260 | 4,263 | 564.97 | 492.12 | 72.84 | 17.72% |

### Nhận xét kết quả

- GA đang cho kết quả tốt nhất theo metric hiện tại.
- GA giảm trung bình khoảng 72.84 km mỗi route hợp lệ.
- Nearest Neighbor giảm trung bình khoảng 19.70 km mỗi route.
- Historical baseline giữ nguyên route ban đầu nên improvement bằng 0.
- Kết quả GA hiện chỉ tính trên 916,260 route hợp lệ vì có 4,263 route bị lỗi/null.

### Vấn đề tồn đọng

1. GA có 4,263 route lỗi.
   - Cần thêm cột `success` và `error_reason` để biết route nào lỗi và lỗi vì sao.
   - Summary nên tách rõ `num_total_routes`, `num_success_routes`, `num_failed_routes`.

2. `improvement_pct` chưa thống nhất đơn vị.
   - GA đang tính theo phần trăm, ví dụ `17.72`.
   - Baseline và Nearest Neighbor đang lưu dạng fraction, ví dụ `0.0375`.
   - Cần sửa code để tất cả cùng dùng phần trăm hoặc cùng dùng fraction.

3. Cần xác nhận lại formulation của GA.
   - GA hiện đang thay node trung gian bằng candidate cùng region.
   - Đây không chỉ là tối ưu thứ tự route ban đầu.
   - Nếu luận văn là bài toán route reordering/TSP-like thì cần sửa GA để chỉ reorder các node có sẵn.
   - Nếu luận văn là bài toán đề xuất node thay thế theo region thì cần mô tả rõ trong methodology.

4. Nearest Neighbor có thể chưa cố định hub cuối.
   - Code hiện tại greedy qua tất cả node còn lại.
   - Nếu bài toán yêu cầu fixed start hub và fixed end hub thì cần sửa lại để chỉ reorder intermediate nodes.

5. Project chưa reproducible đầy đủ.
   - `README.md` đang rỗng.
   - `requirements.txt` gần như rỗng.
   - Cần bổ sung hướng dẫn chạy lại experiment và dependency như `pandas`, `numpy`.

### Việc nên làm tiếp theo

1. Sửa metric `improvement_pct` cho thống nhất. - Đã sửa trong code, tất cả dùng đơn vị phần trăm.
2. Bổ sung error tracking cho GA. - Đã thêm `success` và `error_reason`.
3. Quyết định rõ GA là reorder route hay replace node theo region. - Đã ghi rõ: GA hiện là replace/select node theo region, không chỉ reorder node cũ.
4. Sửa Nearest Neighbor nếu cần fixed start/end hub. - Đã sửa để giữ nguyên start hub và end hub.
5. Viết README và requirements. - Đã bổ sung nội dung cơ bản.

## Log ngày 2026-06-13 - Checklist theo đề cương luận văn

### Thông tin đề tài từ đề cương

- Tên tiếng Việt: Ứng dụng tính toán tiến hóa vào bài toán tối ưu tuyến đường cho nhà cung cấp dịch vụ vận chuyển đơn hàng thương mại điện tử.
- Tên tiếng Anh: Application of Evolutionary Computation to Route Optimization for E-commerce Logistics Service Providers.
- Hướng đề tài: hướng ứng dụng.
- Phạm vi bài toán: tối ưu tuyến Middle mile gồm Hub/SOC, với Hub đầu và Hub cuối cố định.
- Input dự kiến: tuyến hiện hữu dạng Hub_start - các logistics nodes trung gian - Hub_end, tọa độ nodes, ràng buộc thời gian và capacity ước tính.
- Output dự kiến: tuyến tái cấu trúc, tổng quãng đường, mức cải thiện phần trăm so với tuyến ban đầu/baseline.

### Checklist tổng thể cần làm cho luận văn

#### 1. Dữ liệu, mã hóa và tiền xử lý

- [x] Có dữ liệu route đã mã hóa trong `data/raw/df_raw_encoded.csv`.
- [x] Có dữ liệu logistics node, tọa độ và region trong `data/raw/df_location_encoded.csv`.
- [x] Có hàm parse route và parse lat/long.
- [x] Có hàm build `location_dict` và `region_lookup`.
- [x] Có công thức Haversine để tính khoảng cách địa lý.
- [x] Đã kiểm tra thống kê dữ liệu raw ngày 2026-06-13.
- [x] Số tuyến trong `df_raw_encoded.csv`: 920,523 routes.
- [x] Số logistics nodes trong `df_location_encoded.csv`: 979 nodes.
- [x] Số node trùng trong location file: 0.
- [x] Số tọa độ lỗi/không parse được: 0.
- [x] Số node xuất hiện trong route nhưng thiếu trong location file: 0.
- [x] Số unique nodes xuất hiện trong route: 979 nodes.
- [x] Phân bố region:
  - `north`: 389 nodes.
  - `middle`: 256 nodes.
  - `south`: 334 nodes.
- [x] Phân bố độ dài route:
  - 0 node: 2 routes.
  - 1 node: 1,155 routes.
  - 2 nodes: 3,106 routes.
  - 3 nodes: 191,172 routes.
  - 4 nodes: 465,338 routes.
  - 5 nodes: 259,750 routes.
- [x] Độ dài route trung bình: 4.064 nodes/route.
- [x] Số node trung gian trung bình: 2.065 nodes/route.
- [x] `order_amount` có đủ 920,523 dòng, trung bình khoảng 74.31.
- [ ] Xử lý/đánh dấu các route không hợp lệ cho tối ưu:
  - 2 route rỗng.
  - 1,155 route chỉ có 1 node.
- [ ] Viết mô tả rõ quá trình mã hóa dữ liệu trong báo cáo.
- [ ] Ghi rõ giả định về dữ liệu đã được affine/noise để bảo mật.
- [ ] Mô tả các cột vận hành có thể dùng cho ràng buộc thời gian/capacity:
  - `avg_waiting_time_fm`
  - `avg_waiting_time_soc1`
  - `avg_waiting_time_soc2`
  - `avg_waiting_time_soc3`
  - `avg_waiting_time_lm`
  - `avg_travel_time_fm_to_soc1`
  - `avg_travel_time_soc1_to_soc2`
  - `avg_travel_time_soc2_to_soc3`
  - `avg_travel_time_soc3_to_lm`
  - `order_amount`
- [ ] Làm rõ cách xử lý missing value ở các cột waiting/travel time vì route có số node trung gian khác nhau.

#### 2. EDA dữ liệu thực tế

- [x] Phân tích phân bố số node trung gian trong tuyến.
- [x] Phân tích phân bố tổng quãng đường tuyến hiện tại.
- [x] Phân tích quan hệ giữa số SOC/node trung gian và tổng quãng đường.
- [ ] Phân tích optimization gap ban đầu bằng nearest neighbor.
- [x] Vẽ biểu đồ phục vụ chương phân tích dữ liệu.
- [x] Lưu bảng/ảnh EDA vào thư mục kết quả hoặc notebook có thể chạy lại.

EDA full dataset được port từ notebook prototype intra-region south:

- Script: `experiments/run_full_eda.py`.
- Notebook để mở xem/copy hình: `notebooks/full_eda_report.ipynb`.
- Output: `data/processed/eda_full/`.
- Report chính: `data/processed/eda_full/eda_full_report.md`.
- Tổng routes: 920,523.
- Valid routes có ít nhất 2 nodes: 919,366.
- Route bị skip do dưới 2 nodes: 1,157.
- Route scope:
  - inter-region: 581,171.
  - intra-north: 166,553.
  - intra-south: 141,356.
  - intra-middle: 31,441.
  - unknown: 2.
- Route length distribution:
  - 0 node: 2.
  - 1 node: 1,155.
  - 2 nodes: 3,106.
  - 3 nodes: 191,172.
  - 4 nodes: 465,338.
  - 5 nodes: 259,750.
- Insight chính:
  - Full dataset không chỉ là intra-south; inter-region chiếm phần lớn.
  - Route 4-5 nodes chiếm đa số nên tối ưu node trung gian là hợp lý.
  - SOC là bottleneck rõ ràng: top logistics nodes theo frequency đều là `S...`.
  - Khi route dài hơn, average total time và geographic distance tăng mạnh.
- Notebook đã được bổ sung để mang đầy đủ tinh thần EDA demo:
  - processing time vs travel time;
  - SOC vs HUB frequency;
  - SOC vs HUB processing time;
  - SOC/HUB relative position trong route;
  - distance vs travel time scatter;
  - optimization gap từ GA 10% variants.

#### 3. Baseline và heuristic

- [x] Có Historical baseline: giữ nguyên route hiện tại.
- [x] Có Nearest Neighbor baseline.
- [x] Đã sửa Nearest Neighbor để giữ cố định Hub đầu và Hub cuối.
- [x] Đã thống nhất `improvement_pct` theo đơn vị phần trăm trong code.
- [x] Đã bổ sung `success` và `error_reason` cho baseline results.
- [x] Đã bổ sung `runtime_sec` cho từng route baseline.
- [x] Đã bổ sung metric tỷ lệ tuyến được cải thiện trong summary.
- [x] Đã bổ sung metric mức cải thiện lớn nhất/nhỏ nhất trong summary.
- [x] Đã bổ sung runtime trung bình mỗi tuyến cho baseline summary.
- [x] Chạy lại Historical baseline sau khi sửa code để sinh summary mới.
- [x] Chạy lại Nearest Neighbor sau khi sửa code để sinh summary mới.
- [x] Kiểm tra kết quả mới sau khi chạy lại để xác nhận Nearest Neighbor fixed hub còn cải thiện bao nhiêu.

Kết quả baseline mới sau khi fixed Hub đầu/cuối:

| Method | Total routes | Success routes | Failed routes | Improved routes | Improved route % | Avg original km | Avg predicted km | Avg improvement km | Avg improvement % | Max improvement km | Min improvement km | Avg runtime sec |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Historical baseline | 920,523 | 920,523 | 0 | 0 | 0.00% | 562.51 | 562.51 | 0.00 | 0.00% | 0.00 | 0.00 | 0.0000066 |
| Nearest Neighbor fixed hub | 920,523 | 920,523 | 0 | 146,360 | 15.90% | 562.51 | 560.38 | 2.13 | 0.124% | 1,979.85 | -914.64 | 0.0000295 |

Nhận xét:

- Sau khi sửa Nearest Neighbor để giữ cố định Hub đầu và Hub cuối, mức cải thiện trung bình giảm mạnh từ số cũ khoảng 3.75% xuống còn khoảng 0.124%.
- Có 146,360/920,523 routes được cải thiện, tương đương 15.90%.
- Có route bị tệ hơn sau Nearest Neighbor, thể hiện qua `min_improvement_km = -914.64 km` và `min_improvement_pct = -82.56%`.
- Kết quả này hợp lý hơn cho bài toán fixed start/end hub, và nên dùng làm baseline chính thức thay cho summary cũ.

#### 4. Mô hình Genetic Algorithm hiện tại

- [x] Có prototype Genetic Algorithm.
- [x] Chromosome hiện là danh sách node trung gian.
- [x] Hub đầu và Hub cuối được giữ cố định.
- [x] Candidate node được chọn theo region của từng vị trí trung gian.
- [x] Có các thao tác GA cơ bản: khởi tạo quần thể, tournament selection, crossover, mutation, repair, elitism.
- [x] Fitness hiện tại tối ưu tổng quãng đường.
- [x] Có runner chạy song song bằng `ProcessPoolExecutor`.
- [x] Đã thêm `success` và `error_reason` cho GA results.
- [x] Đã giữ lại GA cũ dưới dạng `ga_distance_only` với `lambda_capacity = 0` và `lambda_time = 0`.
- [x] Đã tạo biến thể `ga_capacity_only` chỉ dùng `penalty_capacity`.
- [x] Đã tạo biến thể `ga_time_only` chỉ dùng `penalty_time`.
- [x] Đã tạo biến thể `ga_capacity_time` dùng cả `penalty_capacity` và `penalty_time`.
- [x] Đã chạy thử 4 biến thể GA trên 10% data với cấu hình quick `population_size=20`, `generations=10`.
- [ ] Chạy lại GA distance-only full data sau khi thêm error tracking để sinh `ga_results.csv` và `ga_summary.csv` mới.
- [ ] Điều tra/loại bỏ route không hợp lệ dưới 2 nodes trước khi chạy full.
- [ ] Bổ sung thống kê tỷ lệ route GA cải thiện so với tuyến hiện tại.
- [ ] Bổ sung mức cải thiện trung bình, lớn nhất, nhỏ nhất.
- [ ] Bổ sung thời gian tính toán trung bình mỗi tuyến.
- [ ] Kiểm tra tính ổn định GA qua nhiều random seed.
- [ ] So sánh nhiều cấu hình GA: population size, generations, mutation rate, crossover rate.

Kết quả quick run 10% ngày 2026-06-14:

| Method | Success routes | Failed routes | Improved route % | Avg original km | Avg predicted km | Avg improvement km | Avg improvement % | Avg fitness | Avg capacity penalty | Avg time penalty | Avg runtime sec |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ga_distance_only` | 91,937 | 0 | 89.79% | 563.58 | 510.99 | 52.60 | 11.89% | 510.99 | 0.000 | 0.000 | 0.00215 |
| `ga_capacity_only` | 91,937 | 0 | 88.55% | 563.58 | 511.86 | 51.72 | 11.43% | 525.38 | 0.135 | 0.000 | 0.00238 |
| `ga_time_only` | 91,937 | 0 | 87.20% | 563.58 | 512.68 | 50.90 | 11.41% | 543.34 | 0.000 | 0.307 | 0.00318 |
| `ga_capacity_time` | 91,937 | 0 | 86.29% | 563.58 | 513.45 | 50.14 | 11.06% | 557.77 | 0.136 | 0.308 | 0.00333 |

Nhận xét quick run:

- Code hoạt động ổn trên 10% data cho cả 4 biến thể.
- Script đã skip 1,157 route dưới 2 nodes trước khi sample.
- Không còn failed route trong quick run 10%.
- Thêm penalty làm mức cải thiện distance giảm nhẹ, đúng kỳ vọng vì mô hình đang cân bằng thêm ràng buộc vận hành.
- Khi chạy full, cần áp dụng cùng nguyên tắc lọc route dưới 2 nodes để summary sạch hơn.

#### 5. Ràng buộc vận hành theo đề cương

- [x] Xây dựng hoặc ước lượng capacity tại node từ dữ liệu lịch sử.
- [x] Xây dựng hoặc ước lượng thời gian di chuyển giữa các node.
- [x] Xây dựng hoặc ước lượng thời gian xử lý/waiting time tại node.
- [x] Thiết kế `penalty_capacity`.
- [x] Thiết kế `penalty_time`.
- [x] Cập nhật fitness theo công thức trong đề cương:

```text
f = distance + lambda_1 * penalty_capacity + lambda_2 * penalty_time
```

- [ ] Thử nghiệm các giá trị `lambda_1`, `lambda_2`.
- [x] Báo cáo rõ phiên bản mô hình không ràng buộc và có ràng buộc.
- [ ] Ghi rõ giới hạn phạm vi: chưa xét traffic thời gian thực, chưa xét time window chi tiết, chưa xét phân công phương tiện.

#### 6. Đánh giá kết quả

- [x] Đã có kết quả ban đầu cho 920,523 route ở 3 phương pháp.
- [x] Kết quả cũ:
  - Historical baseline: 562.51 km trung bình, 0.00% improvement.
  - Nearest Neighbor: 542.80 km trung bình, khoảng 3.75% improvement.
  - GA: 492.12 km trung bình trên route hợp lệ, khoảng 17.72% improvement.
- [x] Đã chạy lại Historical baseline và Nearest Neighbor fixed hub sau khi sửa metric/schema.
- [x] Đã tạo report v1 từ CSV hiện có.
- [x] Bảng kết quả v1 gồm: total/success/failed routes, avg original distance, avg predicted distance, avg improvement km, avg improvement %, improved route ratio, avg runtime, avg penalty.
- [x] So sánh GA variants 10% với Historical baseline và Nearest Neighbor.
- [ ] Tách đánh giá theo số node trung gian/region nếu có thời gian.
- [ ] Kiểm tra các route GA làm tệ hơn tuyến gốc để phân tích rủi ro.

Report v1:

- Script: `experiments/build_report_v1.py`.
- Output: `data/processed/report_v1/`.
- File chính: `data/processed/report_v1/model_comparison_v1.md`.

| Method | Scope | Success routes | Failed routes | Improved route % | Avg original km | Avg predicted km | Avg improvement km | Avg improvement % |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Historical baseline | full data | 920,523 | 0 | 0.00% | 562.51 | 562.51 | 0.00 | 0.00% |
| Nearest Neighbor fixed hub | full data | 920,523 | 0 | 15.90% | 562.51 | 560.38 | 2.13 | 0.12% |
| `ga_distance_only` | 10% valid routes | 91,937 | 0 | 89.79% | 563.58 | 510.99 | 52.60 | 11.89% |
| `ga_capacity_only` | 10% valid routes | 91,937 | 0 | 88.55% | 563.58 | 511.86 | 51.72 | 11.43% |
| `ga_time_only` | 10% valid routes | 91,937 | 0 | 87.20% | 563.58 | 512.68 | 50.90 | 11.41% |
| `ga_capacity_time` | 10% valid routes | 91,937 | 0 | 86.29% | 563.58 | 513.45 | 50.14 | 11.06% |

#### 7. Báo cáo luận văn

- [ ] Chương 1: giới thiệu bối cảnh logistics thương mại điện tử và Middle mile.
- [ ] Chương 1: nêu rõ bài toán, input, output, phạm vi và giả định.
- [ ] Chương 2: tổng quan VRP, heuristic, metaheuristic, evolutionary computation, GA cho route optimization.
- [ ] Chương 3: mô tả dữ liệu, mã hóa dữ liệu, tiền xử lý, cách tính khoảng cách.
- [ ] Chương 3: mô hình hóa bài toán, chromosome, candidate set, constraints, fitness.
- [ ] Chương 4: thiết kế thực nghiệm, baseline, cấu hình GA, môi trường chạy.
- [ ] Chương 4: trình bày kết quả, bảng so sánh, biểu đồ, phân tích lỗi.
- [ ] Chương 5: kết luận, giới hạn, hướng phát triển.
- [ ] Cập nhật tài liệu tham khảo gần đây về VRP/metaheuristic/GA.
- [ ] Rà soát thuật ngữ để thống nhất: route, node, Hub, SOC, Middle mile, baseline, heuristic, candidate node.

### Đã làm được đến hiện tại

- Đã có project code chạy được ở mức prototype.
- Đã có pipeline load dữ liệu, build lookup, tính distance.
- Đã có Historical baseline, Nearest Neighbor và GA.
- Đã sinh kết quả ban đầu trên 920,523 route.
- Đã phát hiện và sửa một số vấn đề kỹ thuật:
  - thống nhất `improvement_pct`;
  - thêm error tracking cho GA;
  - sửa Nearest Neighbor giữ fixed start/end hub;
  - bổ sung README và requirements.
- Đã xác định rõ formulation hiện tại: GA đang replace/select node trung gian theo region, không chỉ reorder node gốc.
- Đã setup 4 biến thể GA: distance-only, capacity-only, time-only, capacity+time.
- Đã chạy quick experiment trên 10% data cho 4 biến thể GA.
- Đã có EDA full dataset dạng script, notebook và output hình/bảng.
- Đã có report v1 so sánh baseline và GA 10%.
- Đã có methodology draft cho GA variants.

### Chưa làm hoặc cần làm tiếp

- Chưa chạy full GA sau khi thêm penalty/error tracking.
- Chưa tinh chỉnh `lambda_capacity`, `lambda_time`, population size, generations, mutation rate.
- Chưa có bảng kết quả chính thức cuối cùng cho full data sau khi fix schema summary.
- Chưa có phần viết luận văn đầy đủ theo các chương.
- Chưa bổ sung và rà soát tài liệu tham khảo mới.

### Ưu tiên làm tiếp

1. Tinh chỉnh nhanh `lambda_capacity`, `lambda_time` trên 10% data.
2. Chạy thử sâu hơn trên 10% với cấu hình tốt nhất.
3. Chạy full GA cho cấu hình tốt nhất và giữ `ga_distance_only` làm ablation chính.
4. Tạo bảng kết quả chính thức cuối cùng từ full-data outputs.
5. Viết outline báo cáo theo chương và gắn từng kết quả vào chương tương ứng.

## Kế hoạch tuần này - cập nhật ngày 2026-06-27

### Hôm nay - 2026-06-27

Mục tiêu hôm nay: chốt nền dữ liệu và tạo output có thể đưa vào chương 3/chương 4, chưa vội chạy full GA.

- [x] Tạo script lọc valid routes dùng chung cho baseline/GA:
  - giữ route có ít nhất 2 nodes;
  - lưu số route bị loại: 1,157/920,523;
  - ghi rõ lý do loại: route rỗng hoặc route chỉ có 1 node.
- [x] Làm EDA tối thiểu cho luận văn:
  - phân bố số nodes/route;
  - phân bố số intermediate nodes;
  - phân bố region của logistics nodes;
  - phân bố original route distance;
  - phân bố `order_amount`.
- [x] Tạo notebook EDA để mở xem và copy hình vào luận văn: `notebooks/full_eda_report.ipynb`.
- [x] Tạo bảng report chính thức v1 từ các CSV hiện có:
  - Historical baseline fixed hub;
  - Nearest Neighbor fixed hub;
  - GA 10% variants.
- [x] Cập nhật phần “Đánh giá kết quả” trong file này bằng bảng report v1.
- [x] Viết nháp 1 đoạn methodology cho GA variants:
  - `ga_distance_only`;
  - `ga_capacity_only`;
  - `ga_time_only`;
  - `ga_capacity_time`.

Kết quả mong muốn cuối ngày:

- Có dữ liệu/EDA đủ để viết chương dữ liệu.
- Có bảng 10% GA variants sạch, không failed route.
- Có quyết định rõ: full run sẽ chạy trên valid routes, không chạy trên route dưới 2 nodes.

### Ngày mai - 2026-06-28

Mục tiêu ngày mai: tuning nhẹ trên 10% data rồi chọn cấu hình để chạy full.

- [ ] Chạy tuning nhỏ cho `lambda_capacity`, `lambda_time` trên 10% data:
  - thử `lambda_capacity`: 50, 100, 200;
  - thử `lambda_time`: 50, 100, 200;
  - giữ `population_size=20`, `generations=10` cho vòng thử nhanh.
- [ ] So sánh các cấu hình theo:
  - avg improvement %;
  - improved route %;
  - avg capacity penalty;
  - avg time penalty;
  - avg runtime.
- [ ] Chọn 2 cấu hình để chạy sâu hơn:
  - một cấu hình distance-only để làm ablation;
  - một cấu hình capacity+time tốt nhất.
- [ ] Nếu thời gian ổn, chạy thử sâu trên 10%:
  - `population_size=50`;
  - `generations=50`;
  - so sánh với quick run.
- [ ] Chuẩn bị lệnh/chạy full data sau khi đã chốt cấu hình.

Kết quả mong muốn cuối ngày mai:

- Có bảng tuning lambda.
- Có cấu hình GA chính thức để chạy full.
- Biết rõ trade-off: giảm distance bao nhiêu khi thêm capacity/time penalty.
