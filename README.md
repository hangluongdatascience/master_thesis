# Thesis Official — Tối ưu tuyến middle-mile

Repository hiện thực luận văn về **tái cấu trúc tuyến middle-mile thông qua lựa chọn các node logistics trung gian**. Hai hub đầu–cuối được giữ cố định; tại mỗi vị trí trung gian, thuật toán được phép chọn node khác trong cùng vùng địa lý. Vì vậy, formulation của đề tài không hoàn toàn đồng nhất với TSP/VRP cổ điển và không chỉ là bài toán sắp xếp lại các node hiện hữu.

Phương pháp chính là Genetic Algorithm (GA). Adapted Hybrid Genetic Search (HGS) được bổ sung làm đối chứng mở rộng trên cùng biểu diễn và cùng hàm đánh giá cuối.

> Dữ liệu doanh nghiệp trong repository đã được mã hóa. Các CSV lớn trong `data/raw/` và `data/processed/` không được đưa lên Git.

## Điều hướng nhanh

- [Notebook EDA đầy đủ](notebooks/full_eda_analysis.ipynb): toàn bộ code, bảng và 23 hình EDA có output sẵn.
- [Hướng dẫn mở code khi bảo vệ](docs/defense-code-guide.html): đi từ dữ liệu, baseline, GA, HGS đến validator và kết quả.
- [Code story 20 slide](slides/thesis_code_story_20_slides.html): phiên bản trình bày từ logic code đến kết quả.
- [Quy chuẩn biểu đồ](docs/chart_style_skills.md): palette, font, bố cục và quy ước xuất hình.
- [Chương 4](overleaf/thamkhao_chuong4.tex) và [Chương 5](overleaf/thamkhao_chuong5.tex): phương pháp, thiết kế thực nghiệm và kết quả.
- [`tiến độ luận văn.md`](tiến%20độ%20luận%20văn.md): nhật ký cấu hình, kết quả và quyết định nghiên cứu.

## Luồng xử lý tổng thể

```mermaid
flowchart LR
    A[Hai CSV đã mã hóa] --> B[Load, parse và kiểm tra tuyến]
    B --> C[EDA toàn bộ dữ liệu]
    B --> D[Lookup vận hành từ bảng tuyến đã nạp]
    B --> E[Tập 919.366 tuyến hợp lệ]
    D --> F[Capacity, waiting và edge-time proxy]
    E --> G[Historical / NN-Historical]
    E --> H[NN-Candidate / GA / HGS]
    F --> H
    H --> I[Validator độc lập]
    G --> J[Kết quả theo tuyến]
    I --> J
    J --> K[Phân tích 10 seed, subgroup và failure cases]
```

Trong pipeline full hiện tại, lookup vận hành được ước lượng từ **toàn bộ bảng tuyến đã nạp**, còn quá trình tối ưu chạy trên **919.366 tuyến hợp lệ**. Hai phạm vi này cần được phân biệt khi đối chiếu EDA và kết quả mô hình.

## Bản đồ source code

| Câu hỏi | File/hàm chính | Nội dung cần xem |
|---|---|---|
| CSV được đọc và parse thế nào? | [`src/data/load_data.py`](src/data/load_data.py) | `parse_route`, `parse_latlong`, `load_routes`, `load_locations` |
| Tuyến nào đủ điều kiện tối ưu? | [`src/utils/route_filter.py`](src/utils/route_filter.py) | Gắn cờ tuyến rỗng/1 node và lấy tập có ít nhất 2 node |
| Hub được tách và ghép lại ở đâu? | [`src/utils/route_utils.py`](src/utils/route_utils.py) | `split_route` và `build_full_route` giữ hai đầu mút ngoài chromosome |
| Tập ứng viên `C_i` được tạo thế nào? | [`src/utils/candidate_utils.py`](src/utils/candidate_utils.py) | Lấy region của từng vị trí trung gian, chọn node cùng vùng và loại hai hub |
| Khoảng cách được tính ở đâu? | [`src/utils/distance.py`](src/utils/distance.py) | Haversine, tổng khoảng cách tuyến và ma trận khoảng cách cho HGS |
| Capacity/time proxy được xây ở đâu? | [`src/utils/operational_penalty.py`](src/utils/operational_penalty.py) | P95 × 1,10 tại node; waiting trung bình; edge time có hướng và fallback |
| Historical và NN-Historical ở đâu? | [`src/core/baseline_runner.py`](src/core/baseline_runner.py) | Giữ tuyến lịch sử hoặc reorder node hiện hữu với hai hub cố định |
| NN-Candidate dùng cùng `C_i` với GA ở đâu? | [`src/core/candidate_greedy_runner.py`](src/core/candidate_greedy_runner.py) | Chọn tham lam từ candidate map theo vị trí; không chỉ reorder tuyến cũ |
| GA biểu diễn và tiến hóa nghiệm thế nào? | [`src/models/basic_ga.py`](src/models/basic_ga.py) | Khởi tạo, tournament, crossover, replace/swap mutation, repair, elitism và fitness |
| Route seed được tạo thế nào? | [`src/core/basic_ga_runner.py`](src/core/basic_ga_runner.py) | `derive_route_seed(experiment_seed, row_id)` dùng BLAKE2s, không phụ thuộc worker/shard |
| HGS bổ sung gì so với GA? | [`src/models/hybrid_genetic_search.py`](src/models/hybrid_genetic_search.py) | Local search, Hamming diversity, diversity-aware survivor và adaptive search penalty |
| Kết quả được kiểm tra độc lập thế nào? | [`src/utils/solution_feasibility.py`](src/utils/solution_feasibility.py) | Kiểm tra hub, số vị trí, candidate membership, node lặp, distance và fitness tính lại |
| Luồng chạy GA/HGS theo từng tuyến ở đâu? | [`src/core/basic_ga_runner.py`](src/core/basic_ga_runner.py), [`src/core/hgs_runner.py`](src/core/hgs_runner.py) | Tạo context, seed cấp tuyến, chạy solver, validate và ghi metric |

## Cấu trúc thư mục

```text
Thesis Official/
├── data/
│   ├── raw/                  # Hai CSV đầu vào đã mã hóa, không track trên Git
│   └── processed/            # Kết quả, manifest, bảng phân tích và hình sinh ra
├── src/
│   ├── data/                 # Đọc dữ liệu và tạo lookup tọa độ/vùng
│   ├── utils/                # Distance, candidate, penalty, filter và validator
│   ├── models/               # Historical, GA và adapted HGS
│   ├── core/                 # Runner nối dữ liệu với từng phương pháp
│   ├── analysis/             # EDA dạng module/legacy
│   └── visualization/        # Style biểu đồ dùng lại trong script
├── experiments/              # Entry point chạy/tổng hợp từng giai đoạn
├── notebooks/                # EDA và trực quan hóa kết quả
├── tests/                    # Test candidate, feasibility và HGS
├── docs/                     # Code guide, methodology, style và tài liệu phụ
├── slides/                   # HTML slide và code story
└── overleaf/                 # Nội dung luận văn LaTeX và references.bib
```

### Phân lớp trong `src/`

- `src/data/`: chỉ chịu trách nhiệm đọc và chuẩn hóa dữ liệu đầu vào.
- `src/utils/`: chứa logic dùng chung, không điều phối một thực nghiệm hoàn chỉnh.
- `src/models/`: hiện thực thuật toán và trả về nghiệm/metric.
- `src/core/`: tạo candidate/context cho từng route, gọi model, validate và tạo DataFrame kết quả.
- `experiments/`: cấu hình nghiên cứu, sampling, multiprocessing, checkpoint, manifest và phân tích đầu ra.

## Các phương pháp được so sánh

| Phương pháp | Không gian tìm kiếm | Vai trò |
|---|---|---|
| Historical | Giữ nguyên toàn bộ tuyến | Mốc improvement bằng 0 |
| NN-Historical | Chỉ sắp xếp lại node trung gian hiện hữu | Baseline heuristic đơn giản |
| NN-Candidate | Chọn tham lam từ cùng `C_i` theo vị trí như GA | Baseline có không gian tìm kiếm gần GA hơn |
| GA distance-only | Thay/chọn node từ `C_i`, chỉ tối ưu distance proxy | Ablation |
| GA capacity-time | Thay/chọn node từ `C_i`, tối ưu distance và hai penalty | Mô hình GA chính |
| Adapted HGS | Cùng representation/objective với GA, thêm local search, diversity và penalty tìm kiếm thích nghi | Đối chứng tiến hóa mở rộng |

NN-Historical và GA không có cùng không gian tìm kiếm: NN-Historical chỉ reorder các node sẵn có, trong khi GA có thể thay node. Vì vậy, NN-Historical là baseline vận hành, không phải phép đối chứng hoàn toàn tương đương.

Adapted HGS trong repository **không phải bản tái lập HGS-CVRP nguyên gốc**. Cấu trúc gán xe, trao đổi route và capacity của CVRP không tương thích trực tiếp với formulation chọn node theo vị trí của luận văn.

## Biểu diễn nghiệm và hàm đánh giá

Với tuyến lịch sử:

```text
[hub_start, node_1, node_2, ..., node_m, hub_end]
```

chromosome chỉ lưu:

```text
[node_1, node_2, ..., node_m]
```

Số vị trí trung gian và chuỗi vùng theo vị trí được giữ nguyên. Mỗi gene tại vị trí `i` phải thuộc candidate set `C_i`; hai hub bị loại khỏi candidate set và được ghép lại sau khi giải.

Hàm đánh giá cuối:

```text
F(r) = D(r) + lambda_C * P_C(r) + lambda_T * P_T(r)
```

- `D(r)`: distance proxy Haversine.
- `P_C(r)`: mức vượt capacity proxy tại các node.
- `P_T(r)`: mức vượt ngưỡng thời gian của tuyến.
- Cấu hình chính hiện tại: `lambda_C = 25`, `lambda_T = 75`.

### Capacity proxy

```text
C_hat_v = 1.10 * P95(order_amount lịch sử đi qua node v)
```

Đây là proxy tải tương đối từ dữ liệu lịch sử, không phải công suất thiết kế theo giờ/ca/ngày. Nếu lookup không hợp lệ, node không đóng góp penalty; penalty bằng 0 không chứng minh node đủ công suất vật lý.

### Time proxy

Thời gian tuyến ước lượng cộng waiting time trung bình tại node và travel time trung bình trên cạnh có hướng. Nếu thiếu edge time, code dùng khoảng cách nhân trung vị giây/km; nếu thiếu waiting time, code dùng trung vị waiting lookup.

```text
T_limit = 1.10 * T_historical_observed
```

Hai hệ số `1.10` là biên dự phòng thực nghiệm, không phải giá trị tối ưu được suy ra trực tiếp từ EDA.

## GA và HGS

### Genetic Algorithm

[`src/models/basic_ga.py`](src/models/basic_ga.py) hiện thực:

1. Khởi tạo quần thể từ candidate map theo vị trí;
2. Tournament selection;
3. Uniform crossover theo gene;
4. Replace/swap mutation;
5. Repair candidate membership và hạn chế node trung gian lặp khi còn lựa chọn;
6. Elitism;
7. Dừng sau số thế hệ cấu hình.

### Adapted HGS

[`src/models/hybrid_genetic_search.py`](src/models/hybrid_genetic_search.py) kế thừa GA và bổ sung:

- Local search bằng các phép thay/đổi chỗ node hợp lệ;
- Diversity contribution tương đương Hamming distance chuẩn hóa trung bình, tính hiệu quả qua tần suất node tại từng vị trí;
- Biased fitness kết hợp fitness rank và diversity rank với trọng số cấu hình `0.3`;
- Loại chromosome trùng hoàn toàn trước survivor selection;
- Điều chỉnh penalty dùng trong tìm kiếm sau mỗi 5 thế hệ theo tỷ lệ nghiệm không vi phạm.

Trọng số diversity `0.3` là cấu hình heuristic cố định, chưa được chứng minh tối ưu. Penalty thích nghi chỉ dẫn đường tìm kiếm; nghiệm tốt nhất vẫn được chấm lại bằng objective cố định `(25, 75)` để so sánh công bằng với GA.

## Dữ liệu

Hai file đầu vào bắt buộc:

```text
data/raw/df_raw_encoded.csv
data/raw/df_location_encoded.csv
```

- Bảng route: chuỗi tuyến, lượng đơn, waiting time và travel time.
- Bảng node: node ID, tọa độ đã biến đổi và region.
- EDA ghi nhận 920.523 bản ghi đầu vào và 919.366 tuyến hợp lệ có ít nhất 2 node.

Các file lớn được `.gitignore`; repository chỉ lưu source, cấu hình, tài liệu và một số artifact nhỏ phục vụ kiểm chứng.

## Cài đặt môi trường

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py -m pip install -r requirements-eda.txt
```

## EDA có output sẵn

Notebook chính là [`notebooks/full_eda_analysis.ipynb`](notebooks/full_eda_analysis.ipynb). Notebook chứa toàn bộ mã nguồn trong từng cell, không gọi logic EDA từ `src`, nên có thể sửa riêng từng bảng/hình.

EDA được tổ chức thành tám câu hỏi:

1. Chất lượng và dữ liệu thiếu;
2. Cấu trúc mạng lưới và vị trí có thể can thiệp;
3. Phân bố khoảng cách, lượng đơn và thời gian;
4. Khác biệt theo nhóm tuyến;
5. Bottleneck cấp node;
6. Quan hệ giữa distance, order và time;
7. Tuyến cực trị;
8. Dư địa cải thiện của NN-Historical.

Chạy và lưu lại toàn bộ output:

```powershell
py experiments/execute_eda_notebook.py
```

Artifact được xuất vào:

```text
data/processed/eda_full_notebook/
├── figures/                 # PNG 300 DPI
├── tables/                  # CSV, gồm eda_question_answers.csv
└── run_manifest.json        # Seed, phiên bản package và hash input/style
```

`full_eda_report.ipynb` và `experiments/run_full_eda.py` được giữ như phiên bản report/EDA cũ; nguồn ưu tiên hiện tại là `full_eda_analysis.ipynb`.

## Thứ tự chạy thực nghiệm

### 1. Test logic cốt lõi

```powershell
py -m unittest discover -s tests -p "test_*.py"
```

Các test kiểm tra Candidate NN, reproducibility, candidate membership, validator, HGS diversity và fitness tính lại.

### 2. Historical và NN-Historical

```powershell
py experiments/run_baseline.py
py experiments/run_nearest_neighbor.py
```

### 3. NN-Candidate trên toàn bộ dữ liệu hợp lệ

```powershell
py experiments/run_candidate_greedy_full.py
```

Kết quả được lưu tại `data/processed/candidate_nearest_neighbor_full/`.

### 4. Quick ablation trên mẫu 10%

```powershell
py experiments/run_ga_variants_10pct.py
```

Script lấy ngẫu nhiên đơn 91.937/919.366 tuyến với seed lấy mẫu 42. Mọi cấu hình dùng cùng mẫu; sampling không phân tầng theo số node, scope hoặc region.

Bốn biến thể:

- `ga_distance_only`: `(lambda_C, lambda_T) = (0, 0)`;
- `ga_capacity_only`: chỉ capacity penalty;
- `ga_time_only`: chỉ time penalty;
- `ga_capacity_time`: bật cả hai penalty.

Quick ablation mặc định dùng population 20 và 10 generations nhằm kiểm tra logic với chi phí thấp, không dùng để kết luận kết quả full.

### 5. Tuning và confirmation trên mẫu 10%

```powershell
py experiments/run_ga_lambda_tuning_10pct.py
py experiments/run_ga_lambda_local_tuning.py
py experiments/run_ga_lambda_confirmation.py
py experiments/analyze_ga_lambda_confirmation.py
```

- Coarse grid ban đầu: `{50, 100, 200}`;
- Local grid: `{25, 50, 75}` và các boundary ablation;
- Confirmation: các cặp đã chọn trên seed 42–46.

### 6. GA trên toàn bộ dữ liệu và nhiều seed

Chạy đúng 10 seed dùng trong luận văn:

```powershell
$env:GA_SEEDS = "42,43,44,45,46,47,48,49,50,51"
$env:GA_VARIANTS = "ga_distance_only,ga_capacity_time_lc25_lt75,ga_capacity_time_lc50_lt50,ga_capacity_time_lc50_lt100"
$env:GA_MAX_WORKERS = "4"
py experiments/run_ga_multiseed_full.py
```

Mặc định script đăng ký seed 42–61; biến môi trường `GA_SEEDS` giới hạn đúng tập cần chạy. Mỗi variant/seed có `complete.json`; run đã hoàn tất sẽ được bỏ qua khi chạy lại.

Phân tích cấu hình chính `(25, 75)`:

```powershell
$env:GA_ANALYSIS_VARIANT = "ga_capacity_time_lc25_lt75"
py experiments/analyze_ga_multiseed_full.py
py experiments/analyze_ga_variant_comparison.py
py experiments/analyze_ga_subgroups_10seeds.py
py experiments/analyze_ga_failure_cases.py
```

### 7. Adapted HGS trên cùng 10 seed

Smoke test không chạm checkpoint full:

```powershell
$env:HGS_MAX_ROUTES = "1000"
$env:HGS_SEEDS = "42"
py experiments/run_hgs_multiseed_full.py
```

Full run:

```powershell
Remove-Item Env:HGS_MAX_ROUTES -ErrorAction SilentlyContinue
$env:HGS_SEEDS = "42,43,44,45,46,47,48,49,50,51"
$env:HGS_MAX_WORKERS = "16"
$env:HGS_NUM_SHARDS = "64"
py experiments/run_hgs_multiseed_full.py
py experiments/analyze_hgs_vs_ga.py
```

HGS checkpoint theo shard và seed. Smoke output nằm ở `data/processed/hgs_smoke/`; full output nằm ở `data/processed/hgs_multiseed_full/`.

## Danh mục script thực nghiệm

| Giai đoạn | Script chính | Output/ý nghĩa |
|---|---|---|
| EDA | `execute_eda_notebook.py` | Notebook có output, figure/table và manifest |
| Historical | `run_baseline.py` | Tuyến lịch sử và summary |
| NN-Historical | `run_nearest_neighbor.py` | Reorder node hiện hữu |
| NN-Candidate | `run_candidate_greedy_full.py` | Greedy trên cùng candidate set với GA |
| Quick ablation | `run_ga_variants_10pct.py` | Bật/tắt từng penalty trên cùng mẫu |
| Coarse tuning | `run_ga_lambda_tuning_10pct.py` | Grid lambda rộng |
| Local tuning | `run_ga_lambda_local_tuning.py` | Grid quanh vùng tốt |
| Confirmation | `run_ga_lambda_confirmation.py` | Kiểm tra cặp lambda qua nhiều seed |
| Full GA | `run_ga_multiseed_full.py` | Variant × seed, marker và manifest |
| Full HGS | `run_hgs_multiseed_full.py` | Shard checkpoint và manifest |
| GA stability | `analyze_ga_multiseed_full.py` | Summary seed/route và validator audit |
| Variant comparison | `analyze_ga_variant_comparison.py` | So sánh các cấu hình GA |
| Subgroup | `analyze_ga_subgroups_10seeds.py` | Theo node, scope, distance, order và region |
| Failure cases | `analyze_ga_failure_cases.py` | Tuyến xấu đi, biến động và fallback candidates |
| HGS vs GA | `analyze_hgs_vs_ga.py` | Ghép cặp theo `row_id` và seed trên cùng F |

`experiments/run_basic_ga.py` và `experiments/run_ga_full.py` là các entry point sớm/đơn giản, hữu ích để đọc hoặc smoke test nhưng không phải pipeline tạo kết quả nhiều seed cuối cùng.

## Tái lập và kiểm chứng

### Seed

- Seed lấy mẫu 10%: `42`.
- Seed thực nghiệm luận văn: `42–51`.
- Seed cấp tuyến được tạo từ `BLAKE2s("experiment_seed:row_id")`, nên kết quả không phụ thuộc cách chia worker hoặc shard.

### Validator độc lập

Sau khi solver trả nghiệm, `check_solution_feasibility` kiểm tra:

- Hub đầu và cuối không thay đổi;
- Số node không thay đổi;
- Mỗi node trung gian thuộc đúng candidate set theo vị trí;
- Không có node trung gian lặp;
- Node tồn tại trong location lookup;
- Distance hữu hạn và khớp giá trị tính lại;
- Fitness khớp `distance + lambda_C * capacity_penalty + lambda_T * time_penalty`.

Operational feasibility được báo cáo riêng vì capacity/time là soft constraint và proxy.

### Manifest và checkpoint

Các full runner ghi cấu hình, seed, số worker, phiên bản môi trường và marker hoàn tất. Không xem CSV tồn tại là bằng chứng run hoàn tất nếu chưa có marker tương ứng.

## Metrics

Mức cải thiện từng tuyến:

```text
improvement_km  = original_distance_km - predicted_distance_km
improvement_pct = improvement_km / original_distance_km * 100
```

Nếu khoảng cách lịch sử bằng 0, `improvement_pct` được để trống thay vì chia cho 0.

Hai cách tổng hợp không đồng nhất:

- `avg_route_improvement_pct`: trung bình phần trăm cải thiện của từng tuyến;
- `aggregate_distance_reduction_pct`: tỷ lệ giảm của tổng khoảng cách trên toàn bộ tuyến.

Kết quả theo tuyến lưu tối thiểu:

- `row_id`, `method`, `experiment_seed`, `route_seed`;
- `original_route`, `predicted_route`;
- `original_distance_km`, `predicted_distance_km`;
- `improvement_km`, `improvement_pct`;
- `best_fitness`, `capacity_penalty`, `time_penalty`;
- `runtime_sec`, `success`, `error_reason`;
- trạng thái structural/operational feasibility và sai số tính lại.

## Giới hạn cần nhớ khi đọc kết quả

- Haversine là distance proxy, không phải khoảng cách đường bộ thực tế.
- Capacity và time là proxy từ dữ liệu lịch sử, không phải công suất vật lý hoặc SLA đã xác nhận.
- Số vị trí trung gian và mẫu vùng được giữ nguyên; mô hình chưa quyết định thêm/bớt node.
- Candidate cùng vùng chưa tự động chứng minh node thay thế khả thi về nghiệp vụ.
- Quick sample 10% không phân tầng; phép so sánh cấu hình công bằng vì dùng cùng mẫu, nhưng nhóm hiếm có thể chưa đại diện tốt.
- HGS dùng thêm objective evaluations cho local search; kết quả tốt hơn không được diễn giải như so sánh cùng ngân sách tuyệt đối.
- Kết quả HGS phản ánh toàn bộ gói local search + diversity + adaptive penalty, chưa cô lập đóng góp từng thành phần.

## Quy ước phát triển

- Không commit dữ liệu nhận diện doanh nghiệp hoặc CSV kết quả lớn.
- Mọi hình luận văn phải theo [`docs/chart_style_skills.md`](docs/chart_style_skills.md).
- Khi thêm experiment, lưu cấu hình và seed trong manifest.
- Khi thêm metric, cập nhật cả result row, summary, validator và README.
- Ưu tiên pipeline hiện tại trong `run_ga_multiseed_full.py` và `run_hgs_multiseed_full.py`; đánh dấu rõ script legacy nếu giữ lại để tham khảo.
