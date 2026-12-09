<div align="center">

# 🚚 Tối ưu tuyến Middle-Mile bằng lựa chọn node trung gian

**Genetic Algorithm (mô hình chính) · Adapted Hybrid Genetic Search (đối chứng mở rộng)**

`919.366 tuyến hợp lệ` · `10 seed (42–51)` · `F = D + 25·P_C + 75·P_T` · `validator độc lập`

</div>

---

Repository hiện thực luận văn về **tái cấu trúc tuyến middle-mile thông qua lựa chọn các node logistics trung gian**.

- Hai hub đầu–cuối **cố định**.
- Tại mỗi vị trí trung gian, thuật toán được chọn **node khác trong cùng vùng địa lý** (tập ứng viên `C_i`).
- Vì vậy bài toán **không đồng nhất với TSP/VRP cổ điển**, cũng không chỉ là sắp xếp lại các node có sẵn.

> 🔒 Dữ liệu doanh nghiệp đã được mã hóa. Các CSV lớn trong `data/raw/` và `data/processed/` **không** được đưa lên Git.

## 📑 Mục lục

1. [⚡ Tra cứu nhanh khi bảo vệ](#-tra-cứu-nhanh-khi-bảo-vệ)
2. [🔁 Một tuyến đi qua code như thế nào](#-một-tuyến-đi-qua-code-như-thế-nào)
3. [🧬 Bản đồ dòng code GA và HGS](#-bản-đồ-dòng-code-ga-và-hgs)
4. [🗂️ Danh mục hàm theo file](#️-danh-mục-hàm-theo-file)
5. [📐 Formulation: biểu diễn nghiệm và hàm mục tiêu](#-formulation-biểu-diễn-nghiệm-và-hàm-mục-tiêu)
6. [⚖️ Các phương pháp được so sánh](#️-các-phương-pháp-được-so-sánh)
7. [📁 Cấu trúc thư mục](#-cấu-trúc-thư-mục)
8. [🛠️ Cài đặt và chạy thực nghiệm](#️-cài-đặt-và-chạy-thực-nghiệm)
9. [🔬 Tái lập, metric và giới hạn](#-tái-lập-metric-và-giới-hạn)

### Tài liệu đi kèm

| Tài liệu | Dùng khi |
|---|---|
| [📓 Notebook EDA đầy đủ](notebooks/full_eda_analysis.ipynb) | Cần xem code, bảng và 23 hình EDA có output sẵn |
| [🧭 Hướng dẫn mở code khi bảo vệ](docs/defense-code-guide.html) | Đi lần lượt dữ liệu → baseline → GA → HGS → validator → kết quả |
| [🎞️ Code story 20 slide](slides/thesis_code_story_20_slides.html) | Trình bày từ logic code đến kết quả |
| [❓ 100 câu hỏi bảo vệ](defense_100_questions_answers.md) | Ôn câu hỏi – trả lời |
| [🎨 Quy chuẩn biểu đồ](docs/chart_style_skills.md) | Palette, font, bố cục, xuất hình |
| [📄 Chương 4](overleaf/thamkhao_chuong4.tex) · [Chương 5](overleaf/thamkhao_chuong5.tex) | Phương pháp, thiết kế thực nghiệm, kết quả |
| [📝 Tiến độ luận văn](tiến%20độ%20luận%20văn.md) | Nhật ký cấu hình, kết quả và quyết định |
| [🖥️ Demo Streamlit](demo/README.md) | So sánh NN-Candidate / GA / HGS trực quan trên 1 tuyến |

---

## ⚡ Tra cứu nhanh khi bảo vệ

> Bấm vào link để nhảy thẳng tới dòng code. Số dòng ứng với commit hiện tại.

### Dữ liệu và tiền xử lý

| Hội đồng hỏi… | Mở ở đâu | Trả lời ngắn |
|---|---|---|
| CSV được đọc thế nào? | [`load_routes`](src/data/load_data.py#L50) · [`parse_route`](src/data/load_data.py#L25) | Đọc CSV, `ast.literal_eval` chuỗi tuyến thành list node |
| Tọa độ parse ra sao? | [`parse_latlong`](src/data/load_data.py#L7) · [`build_location_dict`](src/data/build_lookup.py#L6) | Bóc `np.float64(...)`, tạo dict `node → (lat, lon)` |
| Vùng của node lấy ở đâu? | [`build_region_lookup`](src/data/build_lookup.py#L15) | Dict `node → region` |
| Tuyến nào đủ điều kiện tối ưu? | [`filter_valid_routes`](src/utils/route_filter.py#L14) · [`add_route_validity_columns`](src/utils/route_filter.py#L4) | Giữ tuyến ≥ 2 node; gắn cờ `empty_route` / `single_node_route` |

### Biểu diễn nghiệm và không gian tìm kiếm

| Hội đồng hỏi… | Mở ở đâu | Trả lời ngắn |
|---|---|---|
| Hub được giữ cố định ở đâu? | [`split_route`](src/utils/route_utils.py#L1) · [`build_full_route`](src/utils/route_utils.py#L15) | Tách hub ra ngoài chromosome, ghép lại sau khi giải |
| Tập ứng viên `C_i` tạo thế nào? | [`build_position_candidate_map`](src/utils/candidate_utils.py#L18) | Lấy region từng vị trí → mọi node cùng region, **loại 2 hub** |
| Sao không quét toàn bộ node mỗi tuyến? | [`build_region_candidate_lookup`](src/utils/candidate_utils.py#L9) | Index node theo region **một lần**, dùng lại cho mọi tuyến |
| Chuỗi vùng theo vị trí? | [`get_position_region_sequence`](src/utils/candidate_utils.py#L1) | `[region(node_1), …, region(node_m)]` |

### Hàm mục tiêu

| Hội đồng hỏi… | Mở ở đâu | Trả lời ngắn |
|---|---|---|
| Khoảng cách tính thế nào? | [`haversine`](src/utils/distance.py#L6) · [`route_distance`](src/utils/distance.py#L26) | Haversine, bán kính 6371 km, cộng các cạnh liên tiếp |
| Ma trận khoảng cách để tăng tốc? | [`build_distance_matrix`](src/utils/distance.py#L52) · [`_route_distance`](src/models/basic_ga.py#L341) | Ma trận dense NumPy; GA tra ma trận nếu có, ngược lại tính Haversine |
| Fitness được tính ở đâu? | [`evaluate_components`](src/models/basic_ga.py#L190) | `distance + λ_C·capacity_penalty + λ_T·time_penalty` ([dòng 206](src/models/basic_ga.py#L206)) |
| Capacity proxy (P95 × 1,10)? | [`estimate_operational_lookups`](src/utils/operational_penalty.py#L28) ([dòng 87](src/utils/operational_penalty.py#L87)) | P95 lượng đơn lịch sử qua node × 1,10 |
| Capacity penalty? | [`_capacity_penalty`](src/models/basic_ga.py#L303) | Σ `max(0, order − cap) / cap` trên các node |
| Waiting / edge time / fallback? | [`estimate_operational_lookups`](src/utils/operational_penalty.py#L89) (dòng 89–107) | Trung bình waiting theo node, travel theo cạnh có hướng; fallback = trung vị giây/km và trung vị waiting |
| Thời gian tuyến dự kiến? | [`_route_time_sec`](src/models/basic_ga.py#L323) | Σ waiting + Σ edge time; thiếu cạnh → `km × sec_per_km` |
| `T_limit = 1,10 × T_lịch sử`? | [`build_operational_context`](src/utils/operational_penalty.py#L131) · [`observed_route_time_sec`](src/utils/operational_penalty.py#L118) | Cộng 5 cột waiting + 4 cột travel rồi × 1,10 |
| Time penalty? | [`_time_penalty`](src/models/basic_ga.py#L355) | `max(0, T − T_limit) / T_limit` |

### Thuật toán

| Hội đồng hỏi… | Mở ở đâu | Trả lời ngắn |
|---|---|---|
| Historical / NN-Historical? | [`historical_replay`](src/core/baseline_runner.py#L7) · [`nearest_neighbor_route`](src/core/baseline_runner.py#L58) | Giữ nguyên tuyến / reorder node có sẵn, hub cố định |
| NN-Candidate? | [`candidate_nearest_neighbor_route`](src/core/candidate_greedy_runner.py#L16) | Tham lam: tại mỗi vị trí chọn node gần nhất trong `C_i`, tránh trùng |
| Vòng lặp GA? | [`GeneticAlgorithm.run`](src/models/basic_ga.py#L74) | Xem [bản đồ dòng GA](#genetic-algorithm--srcmodelsbasic_gapy) |
| HGS khác GA thế nào? | [`HybridGeneticSearch.run`](src/models/hybrid_genetic_search.py#L97) | Local search + diversity + penalty thích nghi — xem [bản đồ dòng HGS](#adapted-hgs--srcmodelshybrid_genetic_searchpy) |
| Local search? | [`_local_search`](src/models/hybrid_genetic_search.py#L390) | Thử thay node (≤ 6 ứng viên/vị trí) và swap hợp lệ, first-best, tối đa 2 pass |
| Diversity tính thế nào? | [`_diversity_contributions`](src/models/hybrid_genetic_search.py#L307) | Hamming chuẩn hóa trung bình, tính qua tần suất allele → O(N·m) thay vì O(N²) |
| Biased fitness 0,3? | [`_rank_by_fitness_and_diversity`](src/models/hybrid_genetic_search.py#L339) | `rank_fitness + 0,3 · rank_diversity` (đã chuẩn hóa) |
| Penalty thích nghi? | [`_updated_penalty`](src/models/hybrid_genetic_search.py#L468) · [`_feasible_rate`](src/models/hybrid_genetic_search.py#L460) | Mỗi 5 thế hệ: tỷ lệ khả thi < 45% → ×1,10; > 55% → ×0,90; kẹp trong [0,25; 4]×base |
| Sao HGS vẫn so sánh công bằng với GA? | [`hybrid_genetic_search.py#L165`](src/models/hybrid_genetic_search.py#L165) | `best` luôn được chọn theo **fitness cố định (25, 75)**, không theo `search_fitness` |

### Tái lập và kiểm chứng

| Hội đồng hỏi… | Mở ở đâu | Trả lời ngắn |
|---|---|---|
| Seed cấp tuyến? | [`derive_route_seed`](src/core/basic_ga_runner.py#L21) | `BLAKE2s("seed:row_id")` 4 byte → không phụ thuộc worker/shard |
| GA có làm bẩn RNG toàn cục? | [`set_random_seed`](src/models/basic_ga.py#L69) | Mỗi solver dùng `random.Random` riêng |
| Validator độc lập? | [`check_solution_feasibility`](src/utils/solution_feasibility.py#L22) | Kiểm tra hub, độ dài, `C_i`, node lặp, distance & fitness tính lại |
| Lookup ước lượng trên tập nào? | [`run_ga_multiseed_full.py#L147`](experiments/run_ga_multiseed_full.py#L147) | Trên **toàn bộ bảng đã nạp**; tối ưu trên 919.366 tuyến hợp lệ ([dòng 139](experiments/run_ga_multiseed_full.py#L139)) |
| Cấu hình GA full? | [`BASE_GA_CONFIG`](experiments/run_ga_multiseed_full.py#L33) | pop 50 · gen 50 · crossover 0,9 · mutation 0,1 · elitism 2 · tournament 3 |
| Cấu hình HGS full? | [`BASE_HGS_CONFIG`](experiments/run_hgs_multiseed_full.py#L35) | Như GA + offspring 50, elitism 0, LS rate 0,2, 2 pass, 6 ứng viên, diversity 0,3 |
| Test ở đâu? | [`tests/`](tests/) | Candidate NN, reproducibility, validator, HGS diversity |

---

## 🔁 Một tuyến đi qua code như thế nào

Runner GA ([`evaluate_ga`](src/core/basic_ga_runner.py#L27)), HGS ([`evaluate_hgs`](src/core/hgs_runner.py#L21)) và NN-Candidate ([`evaluate_candidate_nearest_neighbor`](src/core/candidate_greedy_runner.py#L63)) dùng **chung một khung**:

```mermaid
flowchart TD
    R["Tuyến lịch sử<br/>[hub_s, n1, …, nm, hub_e]"] --> S["① split_route<br/>route_utils.py:1"]
    S --> C["② build_position_candidate_map → C_1…C_m<br/>candidate_utils.py:18"]
    C --> SD["③ derive_route_seed(seed, row_id)<br/>basic_ga_runner.py:21"]
    SD --> OC["④ build_operational_context → order, T_limit<br/>operational_penalty.py:131"]
    OC --> RUN["⑤ GA.run / HGS.run<br/>basic_ga.py:74 · hybrid_genetic_search.py:97"]
    RUN --> V["⑥ check_solution_feasibility<br/>solution_feasibility.py:22"]
    V --> OUT["⑦ improvement_km / pct → 1 dòng kết quả"]
```

| Bước | GA runner | HGS runner |
|---|---|---|
| ① Tách hub | [L58](src/core/basic_ga_runner.py#L58) | [L42](src/core/hgs_runner.py#L42) |
| ② Tạo `C_i` (loại 2 hub) | [L60](src/core/basic_ga_runner.py#L60) | [L43](src/core/hgs_runner.py#L43) |
| ③ Seed cấp tuyến | [L68](src/core/basic_ga_runner.py#L68) | [L50](src/core/hgs_runner.py#L50) |
| ④ + ⑤ Context vận hành và chạy solver | [L73](src/core/basic_ga_runner.py#L73) | [L53](src/core/hgs_runner.py#L53) |
| ⑥ Validator | [L90](src/core/basic_ga_runner.py#L90) | [L64](src/core/hgs_runner.py#L64) |
| ⑦ Tính improvement | [L108](src/core/basic_ga_runner.py#L108) | [L76](src/core/hgs_runner.py#L76) |
| Lỗi → ghi `error_reason`, không dừng pipeline | [L151](src/core/basic_ga_runner.py#L151) | [L122](src/core/hgs_runner.py#L122) |

Tuyến 2 node (không có vị trí trung gian) được trả về nguyên trạng, không tiến hóa: GA [L84](src/models/basic_ga.py#L84), HGS [L107](src/models/hybrid_genetic_search.py#L107).

### Luồng dữ liệu tổng thể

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

> ⚠️ Lookup vận hành được ước lượng từ **toàn bộ bảng tuyến đã nạp**, còn tối ưu chạy trên **919.366 tuyến hợp lệ**. Cần phân biệt hai phạm vi này khi đối chiếu EDA với kết quả mô hình.

---

## 🧬 Bản đồ dòng code GA và HGS

### Genetic Algorithm — [`src/models/basic_ga.py`](src/models/basic_ga.py)

| # | Bước | Dòng | Hàm |
|---|---|---|---|
| 1 | Khởi tạo quần thể hợp lệ, hạn chế node trùng | [L104](src/models/basic_ga.py#L104) | [`_initialize_population`](src/models/basic_ga.py#L224) → [`_random_valid_chromosome`](src/models/basic_ga.py#L233) |
| 2 | Đánh giá quần thể (có cache theo chromosome) | [L114–L129](src/models/basic_ga.py#L114) | [`evaluate_components`](src/models/basic_ga.py#L190) |
| 3 | Sắp theo fitness, cập nhật best toàn cục | [L131–L142](src/models/basic_ga.py#L131) | — |
| 4 | **Elitism** (giữ 2 cá thể tốt nhất) | [L146](src/models/basic_ga.py#L146) | — |
| 5 | **Tournament selection** (k = 3) | [L150](src/models/basic_ga.py#L150) | [`_tournament_selection`](src/models/basic_ga.py#L250) |
| 6 | **Uniform crossover** theo gene, p = 0,9 | [L153](src/models/basic_ga.py#L153) | [`_crossover`](src/models/basic_ga.py#L255) |
| 7 | **Mutation** replace / swap | [L158](src/models/basic_ga.py#L158) | [`_mutate`](src/models/basic_ga.py#L269) |
| 8 | **Repair**: đưa gene về `C_i`, tránh trùng khi còn lựa chọn | [L164](src/models/basic_ga.py#L164) | [`_repair`](src/models/basic_ga.py#L287) |
| 9 | Dừng sau `generations`, ghép hub và trả `GAResult` | [L173](src/models/basic_ga.py#L173) | [`build_full_route`](src/utils/route_utils.py#L15) |

### Adapted HGS — [`src/models/hybrid_genetic_search.py`](src/models/hybrid_genetic_search.py)

`HybridGeneticSearch` **kế thừa** `GeneticAlgorithm` ([L38](src/models/hybrid_genetic_search.py#L38)) nên dùng lại khởi tạo, crossover, mutation, repair và hàm fitness.

| # | Bước | Dòng | Hàm |
|---|---|---|---|
| 1 | Cache đánh giá cho toàn bộ lần chạy | [L132](src/models/hybrid_genetic_search.py#L132) | `evaluate_cached` |
| 2 | Chấm điểm với `search_fitness` (λ tìm kiếm) | [L159](src/models/hybrid_genetic_search.py#L159) | [`_score_population`](src/models/hybrid_genetic_search.py#L278) |
| 3 | Cập nhật best theo **fitness cố định (25, 75)** | [L165](src/models/hybrid_genetic_search.py#L165) | — |
| 4 | **Penalty thích nghi** mỗi 5 thế hệ | [L179–L198](src/models/hybrid_genetic_search.py#L179) | [`_updated_penalty`](src/models/hybrid_genetic_search.py#L468) |
| 5 | Xếp hạng fitness + diversity (**biased fitness**) | [L200](src/models/hybrid_genetic_search.py#L200) | [`_rank_by_fitness_and_diversity`](src/models/hybrid_genetic_search.py#L339) |
| 6 | Biased tournament | [L203](src/models/hybrid_genetic_search.py#L203) | [`_biased_tournament`](src/models/hybrid_genetic_search.py#L365) |
| 7 | Crossover → mutation → repair (dùng lại của GA) | [L205–L214](src/models/hybrid_genetic_search.py#L205) | — |
| 8 | **Local search** với xác suất 0,2 | [L215](src/models/hybrid_genetic_search.py#L215) | [`_local_search`](src/models/hybrid_genetic_search.py#L390) |
| 9 | Gộp cha mẹ + con, cập nhật best | [L227–L239](src/models/hybrid_genetic_search.py#L227) | — |
| 10 | **Survivor selection**: loại trùng, giữ theo biased fitness | [L240](src/models/hybrid_genetic_search.py#L240) | [`_select_survivors`](src/models/hybrid_genetic_search.py#L371) |
| 11 | Trả `HGSResult` kèm lịch sử diversity, λ và số lần đánh giá | [L253](src/models/hybrid_genetic_search.py#L253) | — |

<details>
<summary><b>Chi tiết local search và penalty thích nghi</b></summary>

**Local search** ([L390–L457](src/models/hybrid_genetic_search.py#L390)), lặp tối đa `local_search_passes = 2`:

- **Relocate/replace** ([L411](src/models/hybrid_genetic_search.py#L411)): duyệt vị trí theo thứ tự ngẫu nhiên, thử tối đa 6 ứng viên chưa dùng trong `C_i`.
- **Swap** ([L433](src/models/hybrid_genetic_search.py#L433)): chỉ đổi chỗ hai vị trí khi mỗi node thuộc `C_i` của vị trí mới.
- Dừng sớm nếu một pass không cải thiện ([L452](src/models/hybrid_genetic_search.py#L452)).

**Penalty thích nghi** ([L468](src/models/hybrid_genetic_search.py#L468)):

```text
feasible_rate < 0,45  →  λ_search × 1,10   (phạt nặng hơn)
feasible_rate > 0,55  →  λ_search × 0,90   (nới phạt)
λ_search ∈ [0,25 · λ_base ; 4 · λ_base]
```

Penalty thích nghi chỉ dẫn hướng tìm kiếm; nghiệm cuối vẫn được chấm bằng objective cố định `(25, 75)`.

</details>

---

## 🗂️ Danh mục hàm theo file

<details open>
<summary><b><code>src/data/</code>: đọc và chuẩn hóa dữ liệu</b></summary>

| Hàm | Vị trí | Vai trò |
|---|---|---|
| `parse_latlong` | [load_data.py:7](src/data/load_data.py#L7) | Chuỗi tọa độ → tuple |
| `parse_route` | [load_data.py:25](src/data/load_data.py#L25) | Chuỗi tuyến → list node |
| `load_locations` | [load_data.py:37](src/data/load_data.py#L37) | Đọc bảng node, kiểm cột bắt buộc |
| `load_routes` | [load_data.py:50](src/data/load_data.py#L50) | Đọc bảng tuyến |
| `build_location_dict` | [build_lookup.py:6](src/data/build_lookup.py#L6) | `node → (lat, lon)` |
| `build_region_lookup` | [build_lookup.py:15](src/data/build_lookup.py#L15) | `node → region` |

</details>

<details open>
<summary><b><code>src/utils/</code>: logic dùng chung</b></summary>

| Hàm | Vị trí | Vai trò |
|---|---|---|
| `add_route_validity_columns` | [route_filter.py:4](src/utils/route_filter.py#L4) | Gắn `route_len`, `valid_for_routing`, `invalid_reason` |
| `filter_valid_routes` | [route_filter.py:14](src/utils/route_filter.py#L14) | Lọc tuyến ≥ 2 node |
| `route_validity_summary` | [route_filter.py:19](src/utils/route_filter.py#L19) | Đếm tuyến theo trạng thái |
| `split_route` | [route_utils.py:1](src/utils/route_utils.py#L1) | → `(hub_start, intermediate, hub_end)` |
| `build_full_route` | [route_utils.py:15](src/utils/route_utils.py#L15) | Ghép hub + chromosome |
| `get_position_region_sequence` | [candidate_utils.py:1](src/utils/candidate_utils.py#L1) | Chuỗi region theo vị trí |
| `build_region_candidate_lookup` | [candidate_utils.py:9](src/utils/candidate_utils.py#L9) | Index node theo region |
| `build_position_candidate_map` | [candidate_utils.py:18](src/utils/candidate_utils.py#L18) | Tạo `C_1 … C_m` |
| `haversine` | [distance.py:6](src/utils/distance.py#L6) | Khoảng cách 2 điểm |
| `route_distance` | [distance.py:26](src/utils/distance.py#L26) | Tổng khoảng cách tuyến |
| `build_distance_matrix` | [distance.py:52](src/utils/distance.py#L52) | Ma trận Haversine vector hóa |
| `estimate_operational_lookups` | [operational_penalty.py:28](src/utils/operational_penalty.py#L28) | Capacity P95×1,10, waiting, edge time, fallback |
| `observed_route_time_sec` | [operational_penalty.py:118](src/utils/operational_penalty.py#L118) | Thời gian lịch sử của tuyến |
| `build_operational_context` | [operational_penalty.py:131](src/utils/operational_penalty.py#L131) | `order_amount`, `time_limit_sec` cho 1 tuyến |
| `FeasibilityResult` | [solution_feasibility.py:10](src/utils/solution_feasibility.py#L10) | Kết quả kiểm định (dataclass) |
| `check_solution_feasibility` | [solution_feasibility.py:22](src/utils/solution_feasibility.py#L22) | Validator độc lập |

</details>

<details open>
<summary><b><code>src/models/</code>: thuật toán</b></summary>

| Hàm / class | Vị trí | Vai trò |
|---|---|---|
| `GAResult` | [basic_ga.py:10](src/models/basic_ga.py#L10) | Kết quả GA |
| `GeneticAlgorithm.__init__` | [basic_ga.py:29](src/models/basic_ga.py#L29) | Tham số, lookup, λ, RNG riêng |
| `run` | [basic_ga.py:74](src/models/basic_ga.py#L74) | Vòng lặp tiến hóa |
| `evaluate_components` | [basic_ga.py:190](src/models/basic_ga.py#L190) | **Fitness** và các thành phần |
| `_tournament_selection` · `_crossover` · `_mutate` · `_repair` | [L250](src/models/basic_ga.py#L250) · [L255](src/models/basic_ga.py#L255) · [L269](src/models/basic_ga.py#L269) · [L287](src/models/basic_ga.py#L287) | Toán tử GA |
| `_capacity_penalty` · `_route_time_sec` · `_time_penalty` | [L303](src/models/basic_ga.py#L303) · [L323](src/models/basic_ga.py#L323) · [L355](src/models/basic_ga.py#L355) | Penalty vận hành |
| `HGSResult` | [hybrid_genetic_search.py:21](src/models/hybrid_genetic_search.py#L21) | Kết quả HGS + lịch sử diversity/λ |
| `HybridGeneticSearch.__init__` | [hybrid_genetic_search.py:41](src/models/hybrid_genetic_search.py#L41) | Tham số HGS mặc định |
| `run` | [hybrid_genetic_search.py:97](src/models/hybrid_genetic_search.py#L97) | Vòng lặp HGS |
| `_search_fitness` · `_score_population` | [L271](src/models/hybrid_genetic_search.py#L271) · [L278](src/models/hybrid_genetic_search.py#L278) | Fitness với λ tìm kiếm |
| `_hamming_distance` · `_diversity_contributions` · `_population_diversity` | [L302](src/models/hybrid_genetic_search.py#L302) · [L307](src/models/hybrid_genetic_search.py#L307) · [L335](src/models/hybrid_genetic_search.py#L335) | Đa dạng quần thể |
| `_rank_by_fitness_and_diversity` · `_biased_tournament` · `_select_survivors` | [L339](src/models/hybrid_genetic_search.py#L339) · [L365](src/models/hybrid_genetic_search.py#L365) · [L371](src/models/hybrid_genetic_search.py#L371) | Chọn lọc theo biased fitness |
| `_local_search` | [L390](src/models/hybrid_genetic_search.py#L390) | Replace + swap |
| `_feasible_rate` · `_updated_penalty` | [L460](src/models/hybrid_genetic_search.py#L460) · [L468](src/models/hybrid_genetic_search.py#L468) | Penalty thích nghi |

</details>

<details open>
<summary><b><code>src/core/</code>: runner theo từng tuyến</b></summary>

| Hàm | Vị trí | Vai trò |
|---|---|---|
| `historical_replay` | [baseline_runner.py:7](src/core/baseline_runner.py#L7) | Giữ nguyên tuyến |
| `nearest_neighbor_route` | [baseline_runner.py:58](src/core/baseline_runner.py#L58) | NN-Historical: reorder node có sẵn |
| `evaluate_baseline` | [baseline_runner.py:90](src/core/baseline_runner.py#L90) | Chạy Historical / NN-Historical cho mọi tuyến |
| `build_summary` · `save_results` | [L156](src/core/baseline_runner.py#L156) · [L244](src/core/baseline_runner.py#L244) | Tổng hợp và lưu |
| `candidate_nearest_neighbor_route` | [candidate_greedy_runner.py:16](src/core/candidate_greedy_runner.py#L16) | NN-Candidate trên cùng `C_i` |
| `evaluate_candidate_nearest_neighbor` | [candidate_greedy_runner.py:63](src/core/candidate_greedy_runner.py#L63) | Runner NN-Candidate |
| `derive_route_seed` | [basic_ga_runner.py:21](src/core/basic_ga_runner.py#L21) | Seed cấp tuyến BLAKE2s |
| `evaluate_ga` | [basic_ga_runner.py:27](src/core/basic_ga_runner.py#L27) | Runner GA |
| `evaluate_hgs` | [hgs_runner.py:21](src/core/hgs_runner.py#L21) | Runner HGS |

</details>

<details>
<summary><b><code>tests/</code>: kiểm thử</b></summary>

| Test | Vị trí | Kiểm tra |
|---|---|---|
| `CandidateNearestNeighborTests` | [test_candidate_greedy.py:10](tests/test_candidate_greedy.py#L10) | Giữ hub, dùng đúng `C_i`, tránh trùng, tuyến trực tiếp |
| `GeneticAlgorithmReproducibilityTests` | [test_ga_feasibility.py:15](tests/test_ga_feasibility.py#L15) | Cùng seed → cùng kết quả, không đổi RNG toàn cục, ma trận khoảng cách cho cùng kết quả |
| `FeasibilityTests` | [test_ga_feasibility.py:110](tests/test_ga_feasibility.py#L110) | Validator phát hiện vi phạm cấu trúc/vận hành |
| `HybridGeneticSearchTests` | [test_hybrid_genetic_search.py:9](tests/test_hybrid_genetic_search.py#L9) | Reproducibility, `C_i`, objective cố định, diversity thưởng allele hiếm |

</details>

<details>
<summary><b><code>demo/</code>: ứng dụng Streamlit</b></summary>

| Hàm / class | Vị trí | Vai trò |
|---|---|---|
| `compare_routes` | [model.py:176](demo/model.py#L176) | Chạy NN-Candidate, GA, HGS trên cùng tuyến |
| `TracedGA` · `TracedHGS` | [model.py:134](demo/model.py#L134) · [model.py:146](demo/model.py#L146) | Lớp con ghi lại từng bước để hiển thị |
| `noisy_operating_scenario` | [model.py:289](demo/model.py#L289) | Thêm nhiễu Gaussian vào lượng đơn/thời gian |
| `render_comparison` · `render_steps` | [app.py:103](demo/app.py#L103) · [app.py:262](demo/app.py#L262) | Giao diện so sánh và từng bước |

</details>

---

## 📐 Formulation: biểu diễn nghiệm và hàm mục tiêu

### Biểu diễn

```text
Tuyến lịch sử :  [hub_start, node_1, node_2, ..., node_m, hub_end]
Chromosome    :             [node_1, node_2, ..., node_m]
Ràng buộc     :  node_i ∈ C_i  (cùng region với vị trí i, khác 2 hub)
```

Số vị trí trung gian và chuỗi vùng được giữ nguyên. Hai hub được ghép lại sau khi giải.

### Hàm mục tiêu

```text
F(r) = D(r) + λ_C · P_C(r) + λ_T · P_T(r)        cấu hình chính: λ_C = 25, λ_T = 75
```

| Thành phần | Ý nghĩa | Công thức trong code |
|---|---|---|
| `D(r)` | Distance proxy Haversine (km) | [`route_distance`](src/utils/distance.py#L26) |
| `P_C(r)` | Mức vượt capacity proxy | Σ `max(0, order − Ĉ_v) / Ĉ_v`, với `Ĉ_v = 1,10 · P95(order qua v)` |
| `P_T(r)` | Mức vượt ngưỡng thời gian | `max(0, T(r) − T_limit) / T_limit`, với `T_limit = 1,10 · T_lịch sử` |

> 💡 **Capacity proxy** là tải tương đối từ lịch sử, **không** phải công suất thiết kế. Node không có lookup hợp lệ không đóng góp penalty, nên penalty bằng 0 không chứng minh node đủ công suất vật lý.
>
> 💡 **Time proxy** = waiting trung bình tại node + travel trung bình trên cạnh có hướng. Thiếu edge time → `km × trung vị giây/km`; thiếu waiting → trung vị waiting.
>
> Hai hệ số `1,10` là **biên dự phòng thực nghiệm**, không phải giá trị tối ưu suy ra từ EDA.

---

## ⚖️ Các phương pháp được so sánh

| Phương pháp | Không gian tìm kiếm | Vai trò |
|---|---|---|
| **Historical** | Giữ nguyên tuyến | Mốc improvement = 0 |
| **NN-Historical** | Chỉ reorder node trung gian có sẵn | Baseline heuristic đơn giản |
| **NN-Candidate** | Tham lam trên cùng `C_i` như GA | Baseline có không gian tìm kiếm gần GA |
| **GA distance-only** | Chọn node từ `C_i`, `λ = (0, 0)` | Ablation |
| **GA capacity-time** ⭐ | Chọn node từ `C_i`, `λ = (25, 75)` | **Mô hình chính** |
| **Adapted HGS** | Cùng biểu diễn và objective, thêm local search, diversity, penalty thích nghi | Đối chứng tiến hóa mở rộng |

- NN-Historical và GA **không cùng không gian tìm kiếm**: NN-Historical chỉ reorder, GA có thể thay node. NN-Historical là baseline vận hành, không phải đối chứng tương đương. NN-Candidate mới là đối chứng cùng không gian.
- Adapted HGS **không phải bản tái lập HGS-CVRP gốc**: cơ chế gán xe, trao đổi route và capacity của CVRP không tương thích với formulation chọn node theo vị trí.
- Trọng số diversity `0,3` là heuristic cố định, chưa được chứng minh tối ưu.

---

## 📁 Cấu trúc thư mục

```text
Thesis Official/
├── data/
│   ├── raw/                  # Hai CSV đầu vào đã mã hóa (không track)
│   └── processed/            # Kết quả, manifest, bảng phân tích, hình
├── src/
│   ├── data/                 # Đọc dữ liệu, lookup tọa độ/vùng
│   ├── utils/                # Distance, candidate, penalty, filter, validator
│   ├── models/               # GA và adapted HGS
│   ├── core/                 # Runner: tạo context → gọi model → validate → DataFrame
│   ├── analysis/             # EDA dạng module (legacy)
│   └── visualization/        # Style biểu đồ dùng chung
├── experiments/              # Entry point chạy và phân tích từng giai đoạn
├── notebooks/                # EDA và trực quan hóa kết quả
├── tests/                    # Unit test
├── demo/                     # App Streamlit so sánh NN-Candidate / GA / HGS
├── docs/                     # Code guide, methodology, style
├── slides/                   # HTML slide, code story, sơ đồ GA vs HGS
└── overleaf/                 # Nội dung LaTeX và references.bib
```

**Phân lớp trách nhiệm:** `data` (đọc) → `utils` (logic dùng chung) → `models` (thuật toán) → `core` (runner cho từng tuyến) → `experiments` (cấu hình, sampling, multiprocessing, checkpoint, manifest).

---

## 🛠️ Cài đặt và chạy thực nghiệm

### Môi trường

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py -m pip install -r requirements-eda.txt
```

Dữ liệu bắt buộc: `data/raw/df_raw_encoded.csv` (tuyến, lượng đơn, waiting, travel time) và `data/raw/df_location_encoded.csv` (node, tọa độ đã biến đổi, region). EDA ghi nhận **920.523 bản ghi** đầu vào, **919.366 tuyến hợp lệ**.

### Thứ tự chạy

| # | Giai đoạn | Lệnh |
|---|---|---|
| 0 | Unit test | `py -m unittest discover -s tests -p "test_*.py"` |
| 1 | EDA (lưu output vào notebook) | `py experiments/execute_eda_notebook.py` |
| 2 | Historical, NN-Historical | `py experiments/run_baseline.py` · `py experiments/run_nearest_neighbor.py` |
| 3 | NN-Candidate full | `py experiments/run_candidate_greedy_full.py` |
| 4 | Quick ablation 10% | `py experiments/run_ga_variants_10pct.py` |
| 5 | Tuning λ trên 10% | `run_ga_lambda_tuning_10pct.py` → `run_ga_lambda_local_tuning.py` → `run_ga_lambda_confirmation.py` → `analyze_ga_lambda_confirmation.py` |
| 6 | GA full 10 seed | xem bên dưới |
| 7 | HGS full 10 seed | xem bên dưới |

<details>
<summary><b>Chi tiết bước 4–5: ablation và tuning trên mẫu 10%</b></summary>

- Mẫu: 91.937 / 919.366 tuyến, seed lấy mẫu 42, **không phân tầng**; mọi cấu hình dùng cùng mẫu.
- Bốn biến thể ablation: `ga_distance_only (0,0)`, `ga_capacity_only`, `ga_time_only`, `ga_capacity_time`.
- Quick ablation dùng pop 20 / 10 thế hệ để kiểm tra logic, không dùng để kết luận kết quả full.
- Coarse grid `{50, 100, 200}` → local grid `{25, 50, 75}` + boundary → confirmation trên seed 42–46.

</details>

**GA full (bước 6):**

```powershell
$env:GA_SEEDS = "42,43,44,45,46,47,48,49,50,51"
$env:GA_VARIANTS = "ga_distance_only,ga_capacity_time_lc25_lt75,ga_capacity_time_lc50_lt50,ga_capacity_time_lc50_lt100"
$env:GA_MAX_WORKERS = "4"
py experiments/run_ga_multiseed_full.py

$env:GA_ANALYSIS_VARIANT = "ga_capacity_time_lc25_lt75"
py experiments/analyze_ga_multiseed_full.py
py experiments/analyze_ga_variant_comparison.py
py experiments/analyze_ga_subgroups_10seeds.py
py experiments/analyze_ga_failure_cases.py
```

Mỗi variant/seed có `complete.json`; run đã xong sẽ được bỏ qua khi chạy lại.

**HGS full (bước 7):**

```powershell
# Smoke test 1.000 tuyến (không chạm checkpoint full)
$env:HGS_MAX_ROUTES = "1000"; $env:HGS_SEEDS = "42"
py experiments/run_hgs_multiseed_full.py

# Full run + so sánh với GA (hoặc chạy gọn: experiments/run_hgs_deadline_pipeline.ps1)
Remove-Item Env:HGS_MAX_ROUTES -ErrorAction SilentlyContinue
$env:HGS_SEEDS = "42,43,44,45,46,47,48,49,50,51"
$env:HGS_MAX_WORKERS = "16"; $env:HGS_NUM_SHARDS = "64"
py experiments/run_hgs_multiseed_full.py
py experiments/analyze_hgs_vs_ga.py
```

Output: `data/processed/hgs_smoke/` (smoke), `data/processed/hgs_multiseed_full/` (full, checkpoint theo shard và seed).

### Danh mục script

| Giai đoạn | Script | Output / ý nghĩa |
|---|---|---|
| EDA | `execute_eda_notebook.py` | Notebook có output, figure/table, manifest |
| Historical | `run_baseline.py` | Tuyến lịch sử và summary |
| NN-Historical | `run_nearest_neighbor.py` | Reorder node hiện hữu |
| NN-Candidate | `run_candidate_greedy_full.py` | Greedy trên cùng `C_i` với GA |
| Quick ablation | `run_ga_variants_10pct.py` | Bật/tắt từng penalty |
| Tuning | `run_ga_lambda_tuning_10pct.py` · `run_ga_lambda_local_tuning.py` · `run_ga_lambda_confirmation.py` | Grid λ rộng → hẹp → xác nhận nhiều seed |
| Full GA | `run_ga_multiseed_full.py` | Variant × seed, marker, manifest |
| Full HGS | `run_hgs_multiseed_full.py` · `run_hgs_deadline_pipeline.ps1` | Shard checkpoint; pipeline chạy + phân tích |
| GA stability | `analyze_ga_multiseed_full.py` | Summary seed/route, audit validator |
| So sánh | `analyze_ga_variant_comparison.py` · `analyze_candidate_greedy_vs_ga.py` · `analyze_hgs_vs_ga.py` | Ghép cặp theo `row_id` và seed |
| Subgroup | `analyze_ga_subgroups_10seeds.py` | Theo số node, scope, distance, order, region |
| Failure cases | `analyze_ga_failure_cases.py` | Tuyến xấu đi, biến động, fallback |
| Độ nhạy nhiễu | `run_noise_sensitivity.py` | Ảnh hưởng nhiễu Gaussian lên các trường số |
| Ngưỡng thời gian | `run_time_tolerance_pilot.py` | So sánh `T_limit` theo tuyến và P95 chung |
| Khoảng cách đường bộ | `build_road_distance_matrix.ps1` | Ma trận OSRM để đối chiếu với Haversine |

`run_basic_ga.py` và `run_ga_full.py` là entry point sớm, dùng để đọc hoặc smoke test, **không** phải pipeline nhiều seed cuối cùng. `full_eda_report.ipynb` và `run_full_eda.py` là phiên bản EDA cũ; nguồn ưu tiên là `full_eda_analysis.ipynb`.

### Demo

```powershell
python -m pip install -r demo/requirements.txt
python -m streamlit run demo/app.py --server.address=127.0.0.1
```

Chi tiết chế độ nội bộ và deploy: [demo/README.md](demo/README.md).

---

## 🔬 Tái lập, metric và giới hạn

### Tái lập

- Seed lấy mẫu 10%: `42` · Seed thực nghiệm: `42–51`.
- Seed cấp tuyến = `BLAKE2s("experiment_seed:row_id")` → kết quả không phụ thuộc cách chia worker/shard.
- Full runner ghi cấu hình, seed, số worker, phiên bản môi trường và **marker hoàn tất**. CSV tồn tại chưa phải bằng chứng run đã hoàn tất nếu thiếu marker.

### Validator độc lập — [`check_solution_feasibility`](src/utils/solution_feasibility.py#L22)

| Kiểm tra | Mã vi phạm | Dòng |
|---|---|---|
| Hub đầu/cuối không đổi | `start_hub_changed` / `end_hub_changed` | [L52](src/utils/solution_feasibility.py#L52) |
| Số node không đổi | `route_length_changed` | [L56](src/utils/solution_feasibility.py#L56) |
| Mỗi node thuộc `C_i` | `node_outside_candidates_at_i` | [L66](src/utils/solution_feasibility.py#L66) |
| Node tồn tại trong lookup | `unknown_node` | [L70](src/utils/solution_feasibility.py#L70) |
| Không có node trung gian lặp | `duplicate_intermediate_node` | [L73](src/utils/solution_feasibility.py#L73) |
| Distance khớp khi tính lại | `distance_mismatch` | [L86](src/utils/solution_feasibility.py#L86) |
| Fitness khớp công thức | `fitness_mismatch` | [L102](src/utils/solution_feasibility.py#L102) |
| Vượt capacity / thời gian (soft) | `capacity_limit_exceeded` / `time_limit_exceeded` | [L107](src/utils/solution_feasibility.py#L107) |

**Structural feasibility** (cứng) và **operational feasibility** (mềm, proxy) được báo cáo riêng.

### Metric

```text
improvement_km  = original_distance_km − predicted_distance_km
improvement_pct = improvement_km / original_distance_km × 100     (để trống nếu khoảng cách gốc = 0)
```

| Metric | Ý nghĩa |
|---|---|
| `avg_route_improvement_pct` | Trung bình % cải thiện **từng tuyến** |
| `aggregate_distance_reduction_pct` | % giảm **tổng** khoảng cách toàn bộ tuyến |

Mỗi dòng kết quả gồm: `row_id`, `method`, `experiment_seed`, `route_seed`, `original_route`, `predicted_route`, khoảng cách gốc/dự đoán, `improvement_km/pct`, `best_fitness`, hai penalty, `runtime_sec`, `success`, `error_reason`, trạng thái feasibility và sai số tính lại. HGS ghi thêm `num_objective_evaluations`, λ tìm kiếm cuối và diversity cuối.

### ⚠️ Giới hạn cần nhớ

- Haversine là **distance proxy**, không phải khoảng cách đường bộ (OSRM chỉ dùng để đối chiếu).
- Capacity và time là **proxy lịch sử**, không phải công suất vật lý hay SLA đã xác nhận.
- Số vị trí trung gian và mẫu vùng được giữ nguyên; mô hình **chưa quyết định thêm/bớt node**.
- Candidate cùng vùng chưa tự động chứng minh node thay thế khả thi về nghiệp vụ.
- Mẫu 10% không phân tầng: so sánh cấu hình vẫn công bằng vì dùng cùng mẫu, nhưng nhóm hiếm có thể chưa đại diện tốt.
- HGS dùng thêm lượt đánh giá objective cho local search, nên **không phải so sánh cùng ngân sách tuyệt đối**.
- Kết quả HGS phản ánh cả gói local search + diversity + adaptive penalty, chưa cô lập đóng góp từng thành phần.

### Quy ước phát triển

- Không commit dữ liệu nhận diện doanh nghiệp hoặc CSV kết quả lớn.
- Mọi hình theo [`docs/chart_style_skills.md`](docs/chart_style_skills.md).
- Thêm experiment → lưu cấu hình và seed trong manifest.
- Thêm metric → cập nhật result row, summary, validator và README.
- Ưu tiên `run_ga_multiseed_full.py` và `run_hgs_multiseed_full.py`; đánh dấu rõ script legacy.
