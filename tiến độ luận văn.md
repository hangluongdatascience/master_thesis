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
- [x] Phân tích optimization gap ban đầu bằng nearest neighbor.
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
  - optimization gap ban đầu bằng Nearest Neighbor fixed hub;
  - optimization gap từ GA 10% variants.
- Optimization gap ban đầu bằng Nearest Neighbor fixed hub:
  - valid routes: 919,366.
  - improved routes: 146,360.
  - improved route ratio: 15.92%.
  - avg original distance: 563.21 km.
  - avg predicted distance: 561.09 km.
  - avg improvement: 2.13 km.
  - avg improvement: 0.124%.
  - route 5 nodes có gap rõ hơn route ngắn: avg improvement 0.328%.
  - inter-region routes có avg improvement 0.207%, cao hơn nhiều nhóm intra-region.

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

- [x] Thử nghiệm các giá trị `lambda_1`, `lambda_2`.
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
- Chưa tinh chỉnh sâu population size, generations, mutation rate.
- Chưa có bảng kết quả chính thức cuối cùng cho full data sau khi fix schema summary.
- Chưa có phần viết luận văn đầy đủ theo các chương.
- Chưa bổ sung và rà soát tài liệu tham khảo mới.

### Ưu tiên làm tiếp

1. Chạy thử sâu hơn trên 10% với `population_size=50`, `generations=50`.
2. So sánh quick run vs deep run cho `ga_distance_only` và `ga_capacity_time_lc50_lt50`.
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

- [x] Chạy tuning nhỏ cho `lambda_capacity`, `lambda_time` trên 10% data:
  - thử `lambda_capacity`: 50, 100, 200;
  - thử `lambda_time`: 50, 100, 200;
  - giữ `population_size=20`, `generations=10` cho vòng thử nhanh.
- [x] So sánh các cấu hình theo:
  - avg improvement %;
  - improved route %;
  - avg capacity penalty;
  - avg time penalty;
  - avg runtime.
- [x] Chọn 2 cấu hình để chạy sâu hơn:
  - một cấu hình distance-only để làm ablation;
  - một cấu hình capacity+time tốt nhất.
- [x] Nếu thời gian ổn, chạy thử sâu trên 10%:
  - `population_size=50`;
  - `generations=50`;
  - so sánh với quick run.
- [ ] Chuẩn bị lệnh/chạy full data sau khi đã chốt cấu hình.

Kết quả mong muốn cuối ngày mai:

- Có bảng tuning lambda.
- Có cấu hình GA chính thức để chạy full.
- Biết rõ trade-off: giảm distance bao nhiêu khi thêm capacity/time penalty.

## Log ngày 2026-06-28 - Lambda tuning 10%

Đã chạy tuning `lambda_capacity` và `lambda_time` trên 10% valid routes.

- Script: `experiments/run_ga_lambda_tuning_10pct.py`.
- Output: `data/processed/ga_lambda_tuning_10pct/lambda_tuning_comparison.csv`.
- Sample: 91,937 valid routes.
- Population size: 20.
- Generations: 10.
- Lambda grid:
  - `lambda_capacity`: 50, 100, 200.
  - `lambda_time`: 50, 100, 200.

Kết quả tuning:

| Method | lambda_capacity | lambda_time | Avg improvement % | Improved route % | Avg capacity penalty | Avg time penalty | Avg runtime sec |
|---|---:|---:|---:|---:|---:|---:|---:|
| `ga_capacity_time_lc50_lt50` | 50 | 50 | 11.30% | 87.43% | 0.139 | 0.318 | 0.00293 |
| `ga_capacity_time_lc100_lt50` | 100 | 50 | 11.20% | 87.28% | 0.135 | 0.318 | 0.00296 |
| `ga_capacity_time_lc50_lt100` | 50 | 100 | 11.18% | 86.49% | 0.139 | 0.308 | 0.00297 |
| `ga_capacity_time_lc200_lt50` | 200 | 50 | 11.12% | 87.09% | 0.133 | 0.319 | 0.00293 |
| `ga_capacity_time_lc100_lt100` | 100 | 100 | 11.06% | 86.29% | 0.136 | 0.308 | 0.00299 |
| `ga_capacity_time_lc200_lt100` | 200 | 100 | 10.88% | 86.00% | 0.133 | 0.308 | 0.00297 |
| `ga_capacity_time_lc50_lt200` | 50 | 200 | 10.82% | 84.99% | 0.141 | 0.297 | 0.00300 |
| `ga_capacity_time_lc100_lt200` | 100 | 200 | 10.72% | 84.86% | 0.136 | 0.297 | 0.00297 |
| `ga_capacity_time_lc200_lt200` | 200 | 200 | 10.66% | 84.79% | 0.134 | 0.298 | 0.00292 |

Nhận xét:

- `lambda_capacity=50`, `lambda_time=50` cho improvement tốt nhất trong nhóm constrained: 11.30%.
- Tăng `lambda_time` từ 50 lên 100/200 giúp giảm `avg_time_penalty`, nhưng làm giảm improvement và improved route ratio.
- Tăng `lambda_capacity` giúp giảm nhẹ `avg_capacity_penalty`, nhưng trade-off distance không lớn bằng time penalty.
- Với mục tiêu thesis là cân bằng distance và ràng buộc vận hành, cấu hình chính nên thử sâu hơn là:
  - ablation: `ga_distance_only`;
  - constrained candidate chính: `ga_capacity_time_lc50_lt50`;
  - constrained candidate dự phòng nếu muốn ưu tiên time hơn: `ga_capacity_time_lc50_lt100`.

Việc tiếp theo:

- [x] Chạy thử sâu trên 10% với `population_size=50`, `generations=50` cho `ga_distance_only`.
- [x] Chạy thử sâu trên 10% với `population_size=50`, `generations=50` cho `ga_capacity_time_lc50_lt50`.
- [x] Nếu còn thời gian, chạy thêm `ga_capacity_time_lc50_lt100` để xem giảm time penalty có đáng đổi improvement không.

## Log ngày 2026-06-28 - Deep run 10% `ga_distance_only`

Đã chạy deep run cho ablation model `ga_distance_only`.

- Script: `experiments/run_ga_deep_10pct.py`.
- Output: `data/processed/ga_deep_10pct/`.
- Variant: `ga_distance_only`.
- Sample: 91,937 valid routes.
- Population size: 50.
- Generations: 50.
- Failed routes: 0.

Kết quả:

| Method | Improved route % | Avg original km | Avg predicted km | Avg improvement km | Avg improvement % | Avg runtime sec |
|---|---:|---:|---:|---:|---:|---:|
| `ga_distance_only` quick p20/g10 | 89.79% | 563.58 | 510.99 | 52.60 | 11.89% | 0.00215 |
| `ga_distance_only` deep p50/g50 | 98.62% | 563.58 | 493.42 | 70.17 | 16.99% | 0.02446 |

Nhận xét:

- Deep run cải thiện distance rõ rệt: 11.89% -> 16.99%.
- Improved route ratio tăng mạnh: 89.79% -> 98.62%.
- Avg runtime tăng khoảng 11 lần: 0.00215s -> 0.02446s/route.
- Kết quả này đáng dùng làm ablation mạnh nhất cho mô hình tiến hóa không ràng buộc.

## Log ngày 2026-06-28 - Deep run 10% `ga_capacity_time_lc50_lt50`

Đã chạy deep run cho mô hình GA có cả ràng buộc capacity và time với `lambda_capacity=50`, `lambda_time=50`.

- Script: `experiments/run_ga_deep_10pct.py`.
- Output: `data/processed/ga_deep_10pct/`.
- Variant: `ga_capacity_time_lc50_lt50`.
- Sample: 91,937 valid routes.
- Population size: 50.
- Generations: 50.
- Failed routes: 0.

Kết quả:

| Method | Improved route % | Avg original km | Avg predicted km | Avg improvement km | Avg improvement % | Avg capacity penalty | Avg time penalty | Avg runtime sec |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `ga_capacity_time_lc50_lt50` quick p20/g10 | 87.43% | 563.58 | 512.49 | 51.09 | 11.30% | 0.139 | 0.318 | 0.00293 |
| `ga_capacity_time_lc50_lt50` deep p50/g50 | 96.72% | 563.58 | 495.25 | 68.34 | 16.47% | 0.125 | 0.283 | 0.03673 |

So với `ga_distance_only` deep p50/g50:

| Method | Avg predicted km | Avg improvement % | Avg capacity penalty | Avg time penalty | Avg runtime sec |
|---|---:|---:|---:|---:|---:|
| `ga_distance_only` deep p50/g50 | 493.42 | 16.99% | 0.000 | 0.000 | 0.02446 |
| `ga_capacity_time_lc50_lt50` deep p50/g50 | 495.25 | 16.47% | 0.125 | 0.283 | 0.03673 |

Nhận xét:

- Thêm penalty làm giảm nhẹ performance theo distance: 16.99% -> 16.47%, tức mất khoảng 0.52 điểm phần trăm improvement.
- Đổi lại, route được chọn có fitness phản ánh thêm yếu tố vận hành capacity/time, phù hợp hơn với đề cương.
- Runtime tăng so với distance-only vì fitness phải tính thêm penalty: 0.02446s -> 0.03673s/route.
- Cấu hình này đủ tốt để giữ làm constrained candidate chính trước khi chạy full.

## Log ngày 2026-06-28 - Deep run 10% `ga_capacity_time_lc50_lt100`

Đã chạy thêm constrained candidate dự phòng với `lambda_capacity=50`, `lambda_time=100` để kiểm tra trade-off khi ưu tiên time penalty hơn.

- Script: `experiments/run_ga_deep_10pct.py`.
- Output: `data/processed/ga_deep_10pct/`.
- Variant: `ga_capacity_time_lc50_lt100`.
- Sample: 91,937 valid routes.
- Population size: 50.
- Generations: 50.
- Failed routes: 0.

Kết quả:

| Method | Improved route % | Avg original km | Avg predicted km | Avg improvement km | Avg improvement % | Avg capacity penalty | Avg time penalty | Avg runtime sec |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `ga_capacity_time_lc50_lt50` deep p50/g50 | 96.72% | 563.58 | 495.25 | 68.34 | 16.47% | 0.125 | 0.283 | 0.03673 |
| `ga_capacity_time_lc50_lt100` deep p50/g50 | 95.77% | 563.58 | 496.41 | 67.17 | 16.23% | 0.126 | 0.268 | 0.04824 |

Nhận xét:

- Tăng `lambda_time` từ 50 lên 100 giúp giảm `avg_time_penalty`: 0.283 -> 0.268.
- Đổi lại, avg improvement giảm: 16.47% -> 16.23%, và improved route ratio giảm: 96.72% -> 95.77%.
- Avg predicted distance tăng khoảng 1.16 km/route so với `lc50_lt50`.
- Nếu ưu tiên cân bằng giữa distance và ràng buộc, `ga_capacity_time_lc50_lt50` vẫn là candidate chính.
- Nếu chương thực nghiệm muốn minh họa trade-off time rõ hơn, có thể giữ `ga_capacity_time_lc50_lt100` làm cấu hình phụ.

## Kế hoạch 2 ngày tiếp theo - cập nhật ngày 2026-06-28

### Ngày 2026-07-11

Mục tiêu: chốt cấu hình thực nghiệm chính thức và chuẩn bị chạy full data theo cách có thể kiểm soát thời gian.

- [x] Tổng hợp bảng so sánh deep run 10% cho 3 cấu hình:
  - `ga_distance_only`;
  - `ga_capacity_time_lc50_lt50`;
  - `ga_capacity_time_lc50_lt100`.

  | Variant | Vai trò | Avg improvement % | Improved route % | Avg predicted km | Capacity penalty | Time penalty | Avg runtime sec/route |
  |---|---|---:|---:|---:|---:|---:|---:|
  | `ga_distance_only` | Ablation không ràng buộc | 16.99% | 98.62% | 493.42 | 0.000 | 0.000 | 0.02446 |
  | `ga_capacity_time_lc50_lt50` | Constrained model chính | 16.47% | 96.72% | 495.25 | 0.125 | 0.283 | 0.03673 |
  | `ga_capacity_time_lc50_lt100` | Sensitivity ưu tiên time | 16.23% | 95.77% | 496.41 | 0.126 | 0.268 | 0.04824 |

  Output report:

  - Report: `data/processed/report_ga_deep_10pct/ga_deep_10pct_comparison.md`.
  - Script: `experiments/build_ga_deep_10pct_report.py`.

- [x] Chốt cấu hình chính để chạy full:
  - ablation chính: `ga_distance_only`;
  - constrained model chính: `ga_capacity_time_lc50_lt50`;
  - cấu hình phụ/trade-off: `ga_capacity_time_lc50_lt100` nếu còn thời gian chạy.

  Cấu hình cụ thể:

  | Model | Vai trò | population_size | generations | crossover_rate | mutation_rate | elitism_size | tournament_size | lambda_capacity | lambda_time |
  |---|---|---:|---:|---:|---:|---:|---:|---:|---:|
  | `ga_distance_only` | Ablation chính, tối ưu distance thuần | 50 | 50 | 0.9 | 0.1 | 2 | 3 | 0 | 0 |
  | `ga_capacity_time_lc50_lt50` | Constrained model chính theo đề cương | 50 | 50 | 0.9 | 0.1 | 2 | 3 | 50 | 50 |
  | `ga_capacity_time_lc50_lt100` | Cấu hình phụ để phân tích trade-off time penalty | 50 | 50 | 0.9 | 0.1 | 2 | 3 | 50 | 100 |

  Ghi chú chạy full:

  - Dùng `random_seed = 42`.
  - Dùng tối đa `GA_MAX_WORKERS = 4` để tránh quá tải RAM/CPU.
  - Chỉ chạy trên valid routes có ít nhất 2 nodes.
  - Output lưu riêng theo từng method/config trong `data/processed/ga_full/`.

- [x] Kiểm tra lại script full run trước khi chạy:
  - chỉ dùng valid routes có ít nhất 2 nodes;
  - ghi `success`, `error_reason`, `runtime_sec`;
  - ghi đầy đủ `best_fitness`, `capacity_penalty`, `time_penalty`;
  - đặt tên output rõ theo method/config.
  - script full run: `experiments/run_ga_full.py`;
  - output full run sau này lưu riêng vào `data/processed/ga_full/`, không ghi đè `ga_results.csv` cũ.
- [x] Ước lượng runtime full data từ deep run 10%:
  - `ga_distance_only`: khoảng 0.02446s/route;
  - `ga_capacity_time_lc50_lt50`: khoảng 0.03673s/route;
  - `ga_capacity_time_lc50_lt100`: khoảng 0.04824s/route.

  Ước lượng nếu chạy full trên 919,366 valid routes:

  | Variant | CPU-route time ước lượng | Wall time ước lượng với 4 workers | Ghi chú |
  |---|---:|---:|---|
  | `ga_distance_only` | khoảng 6.25 giờ | khoảng 1.6-1.8 giờ | Nên chạy đầu tiên |
  | `ga_capacity_time_lc50_lt50` | khoảng 9.38 giờ | khoảng 2.4-2.7 giờ | Model chính theo đề cương |
  | `ga_capacity_time_lc50_lt100` | khoảng 12.32 giờ | khoảng 3.1-3.5 giờ | Chỉ chạy nếu cần sensitivity |

- [x] Nếu máy ổn, chạy full cho `ga_distance_only` trước để có ablation final.
- [x] Sau khi chạy xong, tạo summary và kiểm tra:
  - số route success/failed;
  - avg improvement %;
  - improved route %;
  - min improvement để xem route bị tệ hơn;
  - runtime trung bình.

  Kết quả full `ga_distance_only`:

  | Metric | Value |
  |---|---:|
  | Total valid routes | 919,366 |
  | Success routes | 919,366 |
  | Failed routes | 0 |
  | Improved routes | 906,235 |
  | Improved route % | 98.57% |
  | Avg original distance km | 563.21 |
  | Avg predicted distance km | 493.04 |
  | Avg improvement km | 70.18 |
  | Avg improvement % | 17.09% |
  | Min improvement km | -178.08 |
  | Min improvement % | -805.14% |
  | Avg runtime sec/route | 0.04090 |
  | Wall runtime | 9,587.44 sec, khoảng 2.66 giờ |

  Output:

  - Results: `data/processed/ga_full/ga_distance_only_full_p50_g50_results.csv`.
  - Summary: `data/processed/ga_full/ga_distance_only_full_p50_g50_summary.csv`.
  - Route validity: `data/processed/ga_full/route_validity_summary.csv`.

Kết quả mong muốn cuối ngày:

- Có quyết định cấu hình chính thức cho full experiment.
- Có ít nhất một full result sạch; `ga_distance_only` chỉ ưu tiên chạy trước để làm ablation/upper-bound distance, không phải mô hình chính thức.
- File tiến độ được cập nhật bằng số liệu full run thật, không dùng ước lượng.

### Ngày 2026-07-12

Mục tiêu: hoàn thiện kết quả thực nghiệm để bắt đầu viết chương 4.

- [x] Chạy full cho constrained model chính `ga_capacity_time_lc50_lt50`.
- [x] Nếu thời gian/máy cho phép, chạy thêm full hoặc sample lớn hơn cho `ga_capacity_time_lc50_lt100`.
- [x] Tạo bảng report cuối cùng gồm:
  - Historical baseline fixed hub;
  - Nearest Neighbor fixed hub;
  - `ga_distance_only`;
  - `ga_capacity_time_lc50_lt50`;
  - `ga_capacity_time_lc50_lt100` nếu có.

  Report full hiện tại:

  - Report: `data/processed/report_full/model_comparison_full.md`.
  - CSV: `data/processed/report_full/model_comparison_full.csv`.
  - Script: `experiments/build_report_full.py`.

  | Method | Scope | Success routes | Failed routes | Improved route % | Avg predicted km | Avg improvement km | Avg improvement % | Avg capacity penalty | Avg time penalty |
  |---|---|---:|---:|---:|---:|---:|---:|---:|---:|
  | Historical baseline | full data | 920,523 | 0 | 0.00% | 562.51 | 0.00 | 0.00% | 0.000 | 0.000 |
  | Nearest Neighbor fixed hub | full data | 920,523 | 0 | 15.90% | 560.38 | 2.13 | 0.12% | 0.000 | 0.000 |
  | `ga_distance_only` | full valid routes | 919,366 | 0 | 98.57% | 493.04 | 70.18 | 17.09% | 0.000 | 0.000 |
  | `ga_capacity_time_lc50_lt50` | full valid routes | 919,366 | 0 | 96.59% | 494.81 | 68.40 | 16.56% | 0.132 | 0.211 |
  | `ga_capacity_time_lc50_lt100` | full valid routes | 919,366 | 0 | 95.63% | 496.15 | 67.06 | 16.31% | 0.132 | 0.195 |

  Nhận xét nhanh:

  - `ga_distance_only` tối ưu distance tốt nhất: 17.09% improvement, nhưng chỉ là ablation vì không có ràng buộc bắt buộc.
  - `ga_capacity_time_lc50_lt50` là mô hình chính thức của luận văn vì có cả `penalty_capacity` và `penalty_time`.
  - Mức distance improvement của model chính giảm nhẹ xuống 16.56%, đây là trade-off chấp nhận được để phản ánh ràng buộc vận hành.
  - `ga_capacity_time_lc50_lt100` giảm thêm time penalty xuống 0.195, nhưng làm giảm distance improvement xuống 16.31% và giảm improved route ratio xuống 95.63%.
  - Ba model GA full đều chạy sạch trên 919,366 valid routes, failed routes = 0.
  - Vì ràng buộc capacity/time là bắt buộc nhưng vẫn cần cân bằng distance, `ga_capacity_time_lc50_lt50` tiếp tục là mô hình đề xuất chính thức; `lc50_lt100` chỉ dùng cho sensitivity analysis.
- [x] Bổ sung phân tích trade-off:
  - distance improvement;
  - capacity penalty;
  - time penalty;
  - runtime.

  Trade-off chính:

  | So sánh | Chênh lệch |
  |---|---:|
  | Distance improvement giảm khi thêm penalty | 17.09% -> 16.56%, giảm 0.53 điểm phần trăm |
  | Avg predicted distance tăng khi thêm penalty | 493.04 km -> 494.81 km, tăng 1.78 km/route |
  | Improved route ratio giảm khi thêm penalty | 98.57% -> 96.59%, giảm 1.99 điểm phần trăm |
  | Capacity penalty của constrained model | 0.132 |
  | Time penalty của constrained model | 0.211 |
  | Wall runtime | `ga_distance_only`: 2.66 giờ; `lc50_lt50`: 2.25 giờ |
  | Tăng `lambda_time` từ 50 lên 100 | time penalty giảm 0.211 -> 0.195, nhưng improvement giảm 16.56% -> 16.31% |

  Nhận xét: `ga_distance_only` chỉ đóng vai trò upper-bound/ablation cho mục tiêu distance. Vì ràng buộc capacity và time là bắt buộc, mô hình chính phải là biến thể có penalty. Trong hai biến thể capacity+time đã chạy full, `ga_capacity_time_lc50_lt50` cân bằng tốt hơn giữa distance improvement và time penalty, nên dùng làm model chính để đưa vào kết luận luận văn.

- [x] Kiểm tra các route GA làm tệ hơn route gốc:
  - đếm số route có `improvement_km < 0`;
  - xem mức tệ nhất;
  - chọn vài case để giải thích rủi ro của GA.

  Output:

  - Risk summary: `data/processed/report_full/ga_full_risk_summary.md`.
  - Worst routes distance-only: `data/processed/report_full/ga_distance_only_worst_routes.csv`.
  - Worst routes constrained: `data/processed/report_full/ga_capacity_time_lc50_lt50_worst_routes.csv`.
  - Worst routes sensitivity: `data/processed/report_full/ga_capacity_time_lc50_lt100_worst_routes.csv`.
  - Script: `experiments/analyze_ga_full_risk.py`.

  | Method | Worse routes | Worse route % | Non-improved routes | Non-improved route % | Worst improvement km | Median improvement km |
  |---|---:|---:|---:|---:|---:|---:|
  | `ga_distance_only` | 8,751 | 0.95% | 13,131 | 1.43% | -178.08 | 36.64 |
  | `ga_capacity_time_lc50_lt50` | 26,744 | 2.91% | 31,395 | 3.41% | -399.00 | 34.68 |
  | `ga_capacity_time_lc50_lt100` | 35,360 | 3.85% | 40,173 | 4.37% | -495.63 | 33.30 |

  Nhận xét: model constrained có nhiều route bị tệ hơn distance-only vì objective không chỉ tối ưu distance mà còn cân bằng capacity/time penalty. Đây không phải lỗi logic, mà là hệ quả của việc ràng buộc vận hành là bắt buộc trong bài toán. `lc50_lt100` có tỷ lệ route tệ hơn cao hơn `lc50_lt50`, nên không nên chọn làm model chính nếu không có yêu cầu ưu tiên time penalty mạnh hơn.

- [x] Viết nháp dàn ý chương 4:
  - setup thực nghiệm;
  - baseline;
  - cấu hình GA;
  - bảng kết quả;
  - nhận xét trade-off;
  - giới hạn thực nghiệm.

  Dàn ý chương 4:

  1. Thiết lập thực nghiệm:
     - dữ liệu full gồm 920,523 routes;
     - GA chạy trên 919,366 valid routes sau khi loại 1,157 route không đủ node;
     - máy chạy, số workers, random seed.
  2. Baseline:
     - Historical baseline giữ nguyên tuyến;
     - Nearest Neighbor fixed hub giữ cố định Hub đầu/cuối.
  3. Cấu hình GA:
     - `ga_distance_only`: ablation tối ưu distance thuần, dùng để so sánh upper-bound;
     - `ga_capacity_time_lc50_lt50`: model đề xuất chính thức vì có đủ `penalty_capacity` và `penalty_time`;
     - `ga_capacity_time_lc50_lt100`: sensitivity analysis khi tăng trọng số time penalty;
     - thông số chung: population 50, generations 50, crossover 0.9, mutation 0.1.
  4. Kết quả full data:
     - bảng so sánh baseline và GA;
     - phân tích improvement %, predicted distance, improved route ratio;
     - nhấn mạnh GA full fail 0 route.
  5. Phân tích trade-off:
     - distance-only tốt nhất về distance nhưng không thỏa formulation đầy đủ vì thiếu ràng buộc bắt buộc;
     - constrained model giảm nhẹ improvement nhưng là mô hình chính phù hợp formulation theo đề cương;
     - `lc50_lt100` giảm time penalty thêm nhưng làm giảm improvement và tăng rủi ro route tệ hơn;
     - giải thích vai trò của capacity/time penalty.
  6. Phân tích rủi ro:
     - route bị tệ hơn tuyến gốc;
     - worst cases;
     - nguyên nhân có thể đến từ objective đa mục tiêu và candidate replacement theo region.
  7. Giới hạn thực nghiệm:
     - chưa có traffic realtime;
     - chưa có time window chi tiết;
     - capacity/time là proxy từ lịch sử;
     - chưa tối ưu phân công xe.

Kết quả mong muốn cuối ngày:

- Có bảng kết quả gần-final cho chương 4.
- Có luận điểm rõ: GA không ràng buộc chỉ là ablation/upper-bound distance; GA có `penalty_capacity` và `penalty_time` là mô hình chính thức vì ràng buộc vận hành là bắt buộc.
- Chốt `lc50_lt100` chỉ nên giữ trong phần sensitivity analysis, không dùng làm model chính.

### Ngày 2026-07-13

Mục tiêu: chuyển kết quả code/experiment thành nội dung viết được cho Chương 3 - Phương pháp nghiên cứu và mô hình đề xuất.

- [ ] Viết nháp phần mô tả bài toán:
  - input: route hiện hữu, logistics nodes, tọa độ, region, order amount, waiting/travel time;
  - output: route đề xuất sau tối ưu;
  - ràng buộc bắt buộc: Hub đầu/cuối cố định, capacity, time;
  - phạm vi: middle-mile route optimization, chưa xét vehicle assignment.
- [ ] Viết phần tiền xử lý dữ liệu:
  - parse route;
  - loại route không hợp lệ dưới 2 nodes;
  - build `location_dict`, `region_lookup`;
  - tính Haversine distance;
  - mô tả 919,366 valid routes và 1,157 invalid routes.
- [ ] Viết phần baseline:
  - Historical baseline;
  - Nearest Neighbor fixed hub;
  - lý do Nearest Neighbor chỉ reorder intermediate nodes và giữ Hub đầu/cuối.
- [ ] Viết phần formulation GA:
  - chromosome là danh sách node trung gian;
  - candidate node theo region;
  - start/end Hub cố định;
  - operators: initialization, tournament selection, crossover, mutation, repair, elitism.
- [ ] Viết rõ fitness chính thức:

```text
fitness = distance + lambda_capacity * penalty_capacity + lambda_time * penalty_time
```

- [ ] Nhấn mạnh `ga_capacity_time_lc50_lt50` là mô hình đề xuất chính thức vì capacity/time là ràng buộc bắt buộc.
- [ ] Ghi rõ `ga_distance_only` chỉ là ablation/upper-bound để so sánh, không phải model chính.
- [ ] Ghi rõ `ga_capacity_time_lc50_lt100` là sensitivity analysis khi tăng trọng số time penalty.
- [ ] Tạo file draft nếu chưa có:
  - ưu tiên: `docs/chapter_3_methodology_draft.md`;
  - có thể copy sau vào file Word luận văn.

Kết quả mong muốn cuối ngày:

- Có bản nháp Chương 3 đủ khung để đưa vào luận văn.
- Người đọc hiểu vì sao model chính phải có cả `penalty_capacity` và `penalty_time`.
- Công thức, biến, dữ liệu và quy trình chạy experiment được mô tả nhất quán với code.

### Ngày 2026-07-14

Mục tiêu: viết nháp Chương 4 - Thiết kế thực nghiệm, kết quả và phân tích.

- [ ] Viết phần setup thực nghiệm:
  - dataset: 920,523 total routes;
  - GA valid routes: 919,366;
  - invalid routes: 1,155 single-node, 2 empty;
  - cấu hình GA: population 50, generations 50, crossover 0.9, mutation 0.1, workers 4.
- [ ] Đưa bảng kết quả full vào Chương 4:
  - Historical baseline;
  - Nearest Neighbor fixed hub;
  - `ga_distance_only`;
  - `ga_capacity_time_lc50_lt50`;
  - `ga_capacity_time_lc50_lt100`.
- [ ] Viết phần đọc kết quả chính:
  - Historical baseline không cải thiện;
  - Nearest Neighbor cải thiện nhẹ 0.12%;
  - `ga_distance_only` đạt 17.09% nhưng không có ràng buộc bắt buộc;
  - `ga_capacity_time_lc50_lt50` đạt 16.56% và là model chính;
  - `lc50_lt100` đạt 16.31%, giảm time penalty nhưng trade-off distance/risk cao hơn.
- [ ] Viết phần sensitivity analysis:
  - so sánh `lc50_lt50` và `lc50_lt100`;
  - time penalty giảm 0.211 -> 0.195;
  - improvement giảm 16.56% -> 16.31%;
  - worse route ratio tăng 2.91% -> 3.85%;
  - kết luận chọn `lc50_lt50`.
- [ ] Viết phần risk analysis:
  - route bị tệ hơn route gốc;
  - giải thích vì GA có objective đa mục tiêu và candidate replacement theo region;
  - nhấn mạnh đây là điểm cần kiểm soát khi triển khai thực tế.
- [ ] Viết phần giới hạn thực nghiệm:
  - capacity/time là proxy từ dữ liệu lịch sử;
  - chưa có traffic realtime;
  - chưa có time window chi tiết;
  - chưa xét vehicle assignment;
  - chưa kiểm tra nhiều random seed do giới hạn thời gian tính toán.
- [ ] Tạo file draft nếu chưa có:
  - ưu tiên: `docs/chapter_4_results_draft.md`;
  - bảng nguồn: `data/processed/report_full/model_comparison_full.md`;
  - risk source: `data/processed/report_full/ga_full_risk_summary.md`.

Kết quả mong muốn cuối ngày:

- Có bản nháp Chương 4 đủ bảng và luận điểm chính.
- Chốt narrative chính: model có penalty là model chính thức, distance-only chỉ là ablation.
- Có thể bắt đầu chuyển nội dung sang file Word luận văn.

## Log ngày 2026-09-16 - Notebook full EDA có output

- [x] Tạo `notebooks/full_eda_analysis.ipynb`: tính lại trực tiếp từ hai CSV raw, không chỉ đọc báo cáo đã xuất.
- [x] Chạy trên 920.523 bản ghi, gồm 919.366 tuyến hợp lệ và 979 node tham chiếu.
- [x] Lưu output của 14 ô code trong notebook; kiểm tra không có lỗi thực thi.
- [x] Xuất 38 bảng CSV và 21 hình, mỗi hình có PNG 300 DPI và SVG trong `data/processed/eda_full_notebook/`.
- [x] Đồng bộ hình với `docs/chart_style_skills.md` qua `src/visualization/chart_style.py`: xanh–navy, nền trắng, font DejaVu Sans và định dạng số Việt Nam.
- [x] Bao phủ chất lượng/missing, cấu trúc tuyến, vùng/OD, tọa độ biến đổi, khoảng cách, lượng đơn, thời gian, node SOC/HUB, capacity proxy, tương quan, ngoại lệ và gap NN.
- [x] Tách thống kê full data với scatter lấy mẫu tối đa 50.000 tuyến, seed 42; lưu row_id của mẫu.
- [x] Thêm `experiments/execute_eda_notebook.py` và `requirements-eda.txt` để tái chạy và lưu output.
- [x] Thêm sáu kiểm tra hồi quy trong `experiments/test_eda_helpers.py`; tất cả đạt.
- [x] Lưu manifest gồm hash input/style, phiên bản thư viện, seed và quy ước metric.
- Giữ nguyên notebook `full_eda_report.ipynb` và script EDA cũ; dùng `full_eda_analysis.ipynb` làm notebook phân tích mới.
- Lưu ý: `WAITING_MAPPING='pipeline'` là mặc định để bám mã nguồn hiện tại. Bảng `waiting_mapping_audit` đối chiếu cách gắn FM/SOC/LM theo tên cột; số quan sát HUB khác đáng kể ở tuyến ngắn. Không âm thầm sửa thuật toán tối ưu.
- Không coi tổng thời gian một phần là lead time đầy đủ, capacity proxy là công suất thiết kế, hoặc gap NN là optimality gap có chứng minh. Không tự loại outlier hay bản ghi tuyến lặp.

### Cập nhật - Chuyển full EDA thành notebook độc lập

- Theo yêu cầu chỉnh trực tiếp từng hình, `notebooks/full_eda_analysis.ipynb` đã được chuyển sang toàn bộ mã nguồn inline: không import từ `src`, không dùng lớp `FullEDA`, không gọi script bên ngoài khi Run All.
- Parse dữ liệu, Haversine, quy ước waiting time, thống kê, palette/style và hàm xuất kết quả đều được định nghĩa trong notebook.
- Có 21 ô vẽ riêng tương ứng 21 file hình. Mỗi ô có lệnh Matplotlib và `figsize` rõ ràng; tự lấy lại dữ liệu vẽ để hạn chế phụ thuộc biến tạm của hình khác.
- Đã chạy lại thành công toàn bộ bản inline: 49 ô code, không có lỗi; lưu sẵn output trong notebook. Phạm vi vẫn là 920.523 bản ghi, 919.366 tuyến hợp lệ, 38 bảng CSV và 21 cặp PNG/SVG.
- Thêm `experiments/test_inline_eda_notebook.py` để kiểm tra không tải mã ngoài, các hàm hỗ trợ được nhúng, mỗi hình có một ô riêng và chạy lại exporter không tăng đếm hình. Tổng 12 kiểm tra EDA đạt.
- Kiểm tra bổ sung tái chạy hình theo thứ tự đảo ngược không được thực hiện vì yêu cầu cấp quyền chạy bị từ chối; không đánh dấu kiểm tra này là đã đạt.
- Sau khi sửa một hình: chạy lại ô hình, rồi chạy lại ô manifest cuối nếu cần cập nhật danh mục; Save notebook để giữ output.

### Cập nhật - Bảng màu nóng–lạnh và nhận diện vùng

- Cập nhật `docs/chart_style_skills.md` và palette inline của notebook: Bắc xanh dương `#3B6FB6`, Trung cam san hô `#E76F51`, Nam xanh ngọc `#2A9D8F`; dùng nhất quán ở các hình theo vùng.
- Bổ sung vàng ấm và tím cho các nhóm không phải vùng; SOC vàng, HUB tím. Heatmap vẫn mã hóa giá trị số bằng thang màu chung; scatter tuyến ghi rõ màu theo vùng hub đầu.
- Chạy lại thành công 49 ô code, không có lỗi; cập nhật output notebook và 21 cặp PNG 300 DPI/SVG. Số liệu và phạm vi EDA không thay đổi.
- Manifest lưu cả bảng màu vùng, phạm vi tuyến và nhóm phân loại để truy xuất quy ước màu.
- Tổng 14 kiểm tra hồi quy đạt; đã xem hình phân bố vùng và bố trí tọa độ để xác nhận ba màu riêng biệt.

### Log ngày 2026-09-17 - Tổ chức EDA theo câu hỏi

- Tổ chức `notebooks/full_eda_analysis.ipynb` theo 8 câu hỏi Q1–Q8: chất lượng dữ liệu, cấu trúc mạng lưới, phân bố biến chính, khác biệt nhóm tuyến, sàng lọc node, tương quan, ngoại lệ và dư địa cải thiện NN.
- Thêm bản đồ câu hỏi đầu notebook; từng hình có tiêu đề câu hỏi con và mã câu hỏi. Cuối mỗi nhóm có câu trả lời tính trực tiếp từ dữ liệu, nguồn bằng chứng, giới hạn diễn giải và hàm ý.
- Bổ sung grid 3×3 cho 9 trường thời gian, grid 2×3 cho ba biến chính toàn miền/log1p; mở rộng hình theo nhóm tuyến và scatter thành grid 2×2. Giữ các hình phân bố riêng để chỉnh sửa và chọn đưa vào luận văn.
- Xuất `tables/eda_question_answers.csv` và lưu câu hỏi/câu trả lời vào manifest. Không biến dấu hiệu chờ thành kết luận quá tải, proxy thành công suất thực, hay heuristic gap thành optimality gap.
- Chạy lại thành công 59 ô code, không có lỗi; đã lưu output. Có 39 bảng CSV và 23 cặp PNG 300 DPI/SVG, phạm vi vẫn là 920.523 bản ghi và 919.366 tuyến hợp lệ.
- Tổng 16 kiểm tra hồi quy đạt; xác nhận mọi hình có mã câu hỏi, đủ 8 ô trả lời và bố cục grid được khai báo trực tiếp trong mã inline.

### Cập nhật - Style pastel fill–stroke theo cấu hình mới

- Thay palette bão hòa/navy bằng bốn cặp pastel do người dùng cung cấp: xanh dương, xanh lá, cam, tím; nền trắng và chữ `#2F3A45`.
- Bắc dùng cặp xanh dương, Trung dùng cam, Nam dùng xanh lá. Cột/histogram/scatter có fill và stroke cùng tông; nhãn vùng heatmap dùng stroke, bảng dùng nền nhạt và chữ đậm để dễ đọc.
- Cấu hình font sans-serif ưu tiên Helvetica → Arial → Aptos → DejaVu Sans; mặc định 14 pt, tiêu đề 20 pt, nhãn trục 15 pt. Máy hiện chọn Arial; không cài thêm font.
- Tăng `figsize` và hỗ trợ xuống dòng tiêu đề/nhãn của grid; giữ toàn bộ mã style và vẽ inline, không thêm phụ thuộc `src`.
- Đồng bộ `docs/chart_style_skills.md`, README và manifest (fill, stroke, bảng màu vùng, danh sách font và phiên bản style). Giữ cấu trúc 8 câu hỏi EDA và số liệu không đổi.
- Chạy lại bản cuối thành công: 59 ô code, không lỗi, 39 bảng CSV và 23 cặp PNG 300 DPI/SVG; đủ 8 câu trả lời và hash style khớp file hiện hành.
- Tổng 19 kiểm tra hồi quy đạt; đã kiểm tra trực quan hình vùng, grid thời gian, grid chỉ báo theo nhóm và heatmap OD.
