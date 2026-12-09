"""Streamlit interface for the thesis routing demo."""

import os
from pathlib import Path
from runpy import run_path
import sys

import streamlit as st

app_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(app_dir.parent))

from src.utils.distance import build_distance_matrix

# Load the model beside this entrypoint so a cached or unrelated demo package
# cannot shadow it when Streamlit reruns the script after a deploy.
model = run_path(str(app_dir / "model.py"))


st.set_page_config(page_title="Tối ưu tuyến logistics", layout="wide")
st.html("""
<style>
.block-container {max-width: 1520px; padding-top: 2.4rem}
[data-testid="stVerticalBlockBorderWrapper"] {background: #ffffff; border-radius: 16px}
.route-scroll, .comparison-scroll {overflow-x: auto}
.route-row {display: flex; align-items: center; gap: .45rem; min-width: max-content; margin: .6rem 0}
.route-name {width: 8rem; font-weight: 650}
.node-chip {padding: .3rem .65rem; border: 1px solid #ccdef1; border-radius: .55rem; background: #f6faff}
.node-chip.changed {background: #dbefff; border-color: #9fcbf1; font-weight: 700}
.route-arrow {color: #6383a4}
.algorithm-card {margin: .75rem 0; padding: .7rem; border: 1px solid #a9cce9;
  border-radius: .9rem; background: #fff; color: #163652; overflow-wrap: anywhere}
.card-heading {display: flex; gap: .45rem; align-items: center; font-weight: 750; margin-bottom: .45rem}
.step-number {display: inline-grid; place-items: center; min-width: 1.45rem; height: 1.45rem;
  border-radius: 50%; color: white; background: #2469a8}
.algorithm-card[data-algorithm="hgs"] .step-number {background: #19756c}
.card-label {font-size: .8rem; font-weight: 650; color: #416486; margin: .3rem 0}
.gene-row {display: flex; gap: .25rem; align-items: center; flex-wrap: wrap; margin: .3rem 0}
.gene {border-radius: .35rem; padding: .18rem .32rem; background: #e7f1fb; color: #17558c;
  font: 650 .77rem ui-monospace, monospace; white-space: nowrap}
.gene.second {background: #faeedb; color: #884d16}
.gene.shared {background: #e9edf4; color: #4d6077}
.gene.changed {background: #fce9e4; color: #9b352a}
.gene.selected {background: #d9f1ea; color: #146457}
.diagram-arrow {margin: .18rem 0; color: #5086b1; font-weight: 750}
.score {font-size: .76rem; color: #365574}
.card-note {margin: .43rem 0 0; font-size: .79rem; color: #3a5d7c}
.candidate-row {display: flex; justify-content: space-between; align-items: center; gap: .35rem;
  border-bottom: 1px solid #e5eff7; padding: .24rem 0}
.candidate-row:last-child {border: none}
.comparison {border-collapse: collapse; width: 100%; min-width: 560px; margin-top: 1rem}
.comparison th, .comparison td {padding: .68rem .55rem; border-bottom: 1px solid #dbe9f7; text-align: right}
.comparison th:first-child, .comparison td:first-child {text-align: left}
.comparison thead {background: #e3f0fd}
.comparison tbody tr:nth-child(even) {background: #f6faff}
</style>
""")

st.title("Tối ưu tuyến logistics")
internal = os.getenv("THESIS_DEMO_INTERNAL") == "1"


@st.cache_resource
def load_data(use_internal):
    if not use_internal:
        regions, index, haversine, roads, samples = model["load_public_sample"]()
        # The evaluators use the precomputed matrices for every leg.
        return dict.fromkeys(index), regions, index, haversine, roads, samples
    locations, regions = model["catalog"]()
    samples = model["sample_nodes"](regions)
    locations = {node: locations[node] for nodes in samples.values() for node in nodes}
    index, distances = build_distance_matrix(locations)
    return locations, regions, index, distances, model["road_distances"](index), samples


@st.cache_data
def load_distributions(regions, use_internal):
    return model["operating_distributions"](regions, use_internal)


locations, regions, node_index, distances, roads, samples = load_data(internal)
distributions = load_distributions(regions, internal)
st.caption("Kiểm chứng nội bộ · Mã node ẩn danh" if internal else "Demo · Mã node ẩn danh, quãng đường OSRM và kịch bản vận hành giả lập")

scope_labels = {
    "inter": "Cross-region · Liên vùng",
    "north": "Intra-region · Bắc",
    "middle": "Intra-region · Trung",
    "south": "Intra-region · Nam",
}
region_labels = {"north": "Bắc", "middle": "Trung", "south": "Nam"}


def choose_weights(capacity, time):
    st.session_state.capacity_weight = float(capacity)
    st.session_state.time_weight = float(time)


def format_number(number):
    return f"{number:,.2f}".translate(str.maketrans(",.", ".,"))


def render_comparison(results, original):
    route_rows = []
    for name, result in results.items():
        chips = []
        for before, node in zip(original, result["route"]):
            style = " changed" if node != before else ""
            chips.append(f'<span class="node-chip{style}">{node}</span>')
        arrows = '<span class="route-arrow" aria-hidden="true">→</span>'.join(chips)
        route_rows.append(f'<div class="route-row"><span class="route-name">{name}</span>{arrows}</div>')
    st.html('<div class="route-scroll">' + "".join(route_rows) + "</div>")

    labels = {
        "distance": "Haversine (đv. quy ước)",
        "road_km": "Quãng đường OSRM (km)",
        "travel_hours": "Thời gian tuyến ước tính (giờ)",
        "runtime_ms": "Thời gian chạy thuật toán (ms)",
        "capacity_penalty": "Phạt sức chứa",
        "time_penalty": "Phạt thời gian",
        "fitness": "Fitness chung (25,75)",
        "improvement": "Giảm theo Haversine (%)",
        "road_improvement": "Giảm theo OSRM (%)",
        "road_ratio": "OSRM / Haversine (km/đv. quy ước)",
        "alignment_gap": "Chênh lệch mức giảm (điểm %)",
        "status": "Đạt cả hai proxy",
    }
    heading = "<th>Chỉ số</th>" + "".join(f"<th>{name}</th>" for name in results)
    rows = []
    for key, label in labels.items():
        values = (result[key] for result in results.values())
        cells = "".join(
            f"<td>{format_number(value) if isinstance(value, (float, int)) else value}</td>"
            for value in values
        )
        rows.append(f"<tr><th scope='row'>{label}</th>{cells}</tr>")
    st.html(
        '<div class="comparison-scroll"><table class="comparison">'
        f"<thead><tr>{heading}</tr></thead><tbody>{''.join(rows)}</tbody></table></div>"
    )


def gene_row(nodes, tones=(), label=""):
    tiles = "".join(
        f'<span class="gene {tones[i] if i < len(tones) else ""}">{node}</span>'
        for i, node in enumerate(nodes)
    )
    prefix = f'<span class="score">{label}</span>' if label else ""
    return f'<div class="gene-row">{prefix}{tiles}</div>'


def algorithm_card(algorithm, number, title, diagram, note):
    st.html(
        f'<section class="algorithm-card" data-algorithm="{algorithm}">'
        f'<div class="card-heading"><span class="step-number">{number}</span>{title}</div>'
        f'{diagram}<p class="card-note">{note}</p></section>'
    )


def diagram_label(text):
    return f'<div class="card-label">{text}</div>'


DOWN = '<div class="diagram-arrow" aria-hidden="true">↓</div>'


def render_events(search, stages, key):
    events, tournaments, details, history, weights = search
    selection = stages[0]
    stages = [
        stage for stage in stages
        if stage in events or (stage == selection and tournaments) or (stage == "Dừng" and history)
    ]
    for number, stage in enumerate(stages, 1):
        if stage == selection:
            diagram = ""
            for i, (competitors, winner) in enumerate(tournaments, 1):
                diagram += diagram_label(f"Lượt {i} → cha mẹ P{i}")
                for entry in competitors:
                    if key == "ga":
                        nodes, metrics = entry
                        d, pc, pt = (metrics[k] for k in ("distance", "capacity_penalty", "time_penalty"))
                        formula = (
                            f'{format_number(d)} + {weights[0]:g}×{format_number(pc)} '
                            f'+ {weights[1]:g}×{format_number(pt)} = {format_number(metrics["fitness"])}'
                        )
                    else:
                        nodes = entry["chromosome"]
                        formula = (
                            f'{format_number(entry["fitness_rank_normalized"])} + '
                            f'0,30×{format_number(entry["diversity_rank_normalized"])} '
                            f'= {format_number(entry["biased_fitness"])}'
                        )
                    diagram += gene_row(nodes) + diagram_label(formula)
                diagram += DOWN + gene_row(winner, ["selected"] * len(winner), label=f"P{i}")
            note = (
                "Chọn điểm thấp nhất. Điểm GA = Haversine + λC×PC + λT×PT."
                if key == "ga"
                else "Chọn điểm xếp hạng thấp nhất. Điểm = hạng fitness chuẩn hóa + 0,30×hạng đa dạng chuẩn hóa."
            )
            algorithm_card(key, number, stage, diagram, note + " Các phép tính hiển thị số đã làm tròn.")
            continue
        if stage == "Dừng":
            algorithm_card(
                key, number, "Dừng sau số thế hệ cố định",
                diagram_label(f"{len(history)} thế hệ · Fitness tốt nhất {format_number(history[-1])}"),
                "GA trả về cá thể tốt nhất đã ghi nhận.",
            )
            continue
        before, after = events[stage]
        if stage == "Lai ghép":
            first, second = before
            diagram = diagram_label("Cha mẹ P₁") + gene_row(first)
            diagram += diagram_label("Cha mẹ P₂") + gene_row(second, ["second"] * len(second)) + DOWN
            draws = details[stage]
            diagram += "".join(diagram_label(
                f"Gen {j}: u = {u:.5f} → con 1 lấy P{1 if u < 0.5 else 2}"
            ) for j, u in enumerate(draws, 1))
            for i, child in enumerate(after, 1):
                tones = ["second" if (u < 0.5) == (i == 2) else "" for u in draws]
                diagram += gene_row(child, tones, label=f"Con {i}")
            note = "P1 và P2 là hai cá thể thắng ở trên. Với u < 0,5, con 1 lấy P1. Con 2 lấy gen của cha mẹ còn lại."
        elif before:
            previous, current = before[0], after[0]
            tones = ["changed" if a != b else "" for a, b in zip(previous, current)]
            diagram = diagram_label("Trước") + gene_row(previous, tones) + DOWN
            diagram += diagram_label("Sau") + gene_row(current, ["selected" if tone else "" for tone in tones])
            note = {
                "Đột biến": "Thử thay hoặc hoán đổi gen.",
                "Sửa tính hợp lệ": "Kiểm tra tập ứng viên của từng vị trí và node trùng.",
                "Tìm kiếm cục bộ": "Thử các nghiệm lân cận để cải thiện điểm tìm kiếm.",
            }[stage]
            if stage == "Đột biến":
                operation = "hoán đổi hai vị trí" if details[stage] == "swap" else "thay ngẫu nhiên một gen từ tập ứng viên"
                note = f"Nhánh đột biến được rút: {operation}."
            elif stage == "Sửa tính hợp lệ":
                violations = details[stage]
                note = ". ".join(violations) + "." if violations else "Mỗi gen đều thuộc tập ứng viên của vị trí đó và không trùng node."
            elif stage == "Tìm kiếm cục bộ":
                lc, lt, old, new = details[stage]
                note = (
                    f"Điểm tìm kiếm = D + {format_number(lc)}×PC + {format_number(lt)}×PT. "
                    f"Trước {format_number(old)} → sau {format_number(new)}. Chỉ nhận nghiệm lân cận khi điểm giảm."
                )
            if previous == current:
                note += " Trong ví dụ này, chuỗi node giữ nguyên."
        else:
            diagram = "".join(gene_row(chain, ["selected"] * len(chain)) for chain in after)
            if stage == "Giữ tinh hoa":
                diagram = "".join(
                    gene_row(chain, ["selected"] * len(chain), label=f"F = {format_number(score)}")
                    for chain, score in zip(after, details[stage])
                )
                note = "Sao chép các cá thể có fitness thấp nhất sang thế hệ kế tiếp."
            else:
                diagram += diagram_label(f"Điểm tìm kiếm: {format_number(details[stage])}")
                note = "Loại nghiệm trùng, rồi giữ cá thể theo hạng tổng hợp fitness và độ đa dạng."
        title = "Lai ghép đồng đều" if stage == "Lai ghép" else stage
        algorithm_card(key, number, title, diagram, note)


def render_steps(nn_steps, ga_search, hgs_search):
    st.subheader("Từng bước thuật toán")
    st.caption("Các thẻ lấy ví dụ từ lần chạy hiện tại. Thao tác GA và HGS có thể thuộc các thế hệ khác nhau.")
    nn_column, ga_column, hgs_column = st.columns(3, gap="small")
    with nn_column:
        st.markdown("#### NN")
        for number, origin, chosen, candidate_count, nearby in nn_steps:
            rows = "".join(
                f'<div class="candidate-row"><span class="gene {"selected" if node == chosen else ""}">{node}</span>'
                f'<span class="score">{format_number(value)}</span></div>'
                for node, value in nearby
            )
            diagram = diagram_label("Node hiện tại") + gene_row([origin]) + DOWN
            diagram += diagram_label("Ứng viên gần nhất · Haversine") + rows + DOWN
            diagram += diagram_label("Node được chọn") + gene_row([chosen], ["selected"])
            chosen_distance = next(distance for node, distance in nearby if node == chosen)
            algorithm_card(
                "nn", number, "Chọn node gần nhất", diagram,
                f"Tính Haversine từ {origin} đến {candidate_count} ứng viên hợp lệ. "
                f"Chọn {chosen} vì có khoảng cách nhỏ nhất là {format_number(chosen_distance)}.",
            )
    with ga_column:
        st.markdown("#### GA")
        render_events(
            ga_search,
            ["Chọn lọc giao đấu", "Lai ghép", "Đột biến", "Sửa tính hợp lệ", "Giữ tinh hoa", "Dừng"],
            "ga",
        )
    with hgs_column:
        st.markdown("#### HGS")
        render_events(
            hgs_search,
            ["Chọn lọc theo hạng", "Lai ghép", "Đột biến", "Sửa tính hợp lệ",
             "Tìm kiếm cục bộ", "Chọn cá thể sống sót"],
            "hgs",
        )


setup, output = st.columns([1, 2.6], gap="large")
with setup, st.container(border=True):
    st.subheader("Thiết lập tuyến")
    scope = st.selectbox("Phạm vi tuyến", list(scope_labels), format_func=scope_labels.get)
    count = st.segmented_control("Số node", [2, 3, 4, 5], default=5, required=True)
    choices = [node for nodes in samples.values() for node in nodes] if scope == "inter" else samples[scope]
    soc_count = sum(node.startswith("S") for node in choices)
    st.caption(f"Mẫu 10% · {len(choices) - soc_count} hub + {soc_count} SOC")
    if scope == "inter":
        suggested = [samples["north"][0], *samples["north"][1:count - 1], samples["south"][0]]
        scope_soc = samples["middle"][-1]
    else:
        suggested = choices[:count]
        scope_soc = choices[-1]
    if count >= 3 and scope_soc.startswith("S"):
        suggested[1] = scope_soc
    route = []
    for position in range(count):
        label = "Điểm đầu" if position == 0 else "Điểm cuối" if position == count - 1 else f"Node giữa {position}"
        route.append(st.selectbox(
            label, choices, index=choices.index(suggested[position]),
            format_func=lambda node: f"{node} · {'SOC' if node.startswith('S') else 'Hub'} · {region_labels[regions[node]]}",
            key=f"node_{scope}_{count}_{position}",
        ))

    st.subheader("Cấu hình GA")
    if "capacity_weight" not in st.session_state:
        choose_weights(25, 75)
    for column, (capacity, time) in zip(st.columns(3), [(0, 0), (25, 75), (50, 100)]):
        column.button(
            f"({capacity}, {time})", on_click=choose_weights, args=(capacity, time), width="stretch"
        )
    weights = st.columns(2)
    capacity_weight = weights[0].number_input("λC", min_value=0.0, step=5.0, key="capacity_weight")
    time_weight = weights[1].number_input("λT", min_value=0.0, step=5.0, key="time_weight")
    with st.expander("Kịch bản vận hành", expanded=True):
        demand_curve, time_curve = distributions[(scope, count)]
        demand_noise = st.slider(
            "Mức nhiễu lượng đơn (σ)", 0, 30, 5, 1, format="%d%%", key="demand_noise"
        )
        time_noise = st.slider(
            "Mức nhiễu thời gian (σ)", 0, 30, 8, 1, format="%d%%", key="time_noise"
        )
        demand, hours = model["noisy_operating_scenario"](
            demand_curve[50], time_curve[50], demand_noise, time_noise
        )
        st.caption(f"Kịch bản dùng để chạy · {demand:,} đơn · giới hạn {format_number(hours)} giờ")
        source = "dữ liệu mã hóa" if internal else "dữ liệu giả lập"
        st.caption(
            f"Mốc P50 của nhóm tuyến từ {source}. "
            "Nhiễu Gaussian được áp dụng thêm cho kịch bản demo, với cùng một mẫu nhiễu cho cả ba thuật toán."
        )

    issue = None
    if len(set(route)) != count:
        issue = "Hãy chọn các node khác nhau."
    elif scope == "inter" and len({regions[node] for node in route}) < 2:
        issue = "Tuyến liên vùng cần đi qua ít nhất hai vùng."
    if issue:
        st.warning(issue)
    run = st.button("Tối ưu", type="primary", width="stretch", disabled=bool(issue))

configuration = ("diagram-v6", tuple(route), capacity_weight, time_weight, demand, hours)
with output, st.container(border=True):
    if run:
        with st.spinner("Đang chạy NN, GA và HGS…"):
            st.session_state.comparison = (
                configuration, model["compare_routes"](
                    route, capacity_weight, time_weight, demand, hours,
                    locations, regions, node_index, distances, roads, samples,
                )
            )
    saved = st.session_state.get("comparison")
    if saved and saved[0] == configuration:
        results, nn_steps, (ga_search, hgs_search) = saved[1]
        if count > 2:
            render_steps(nn_steps, ga_search, hgs_search)
        st.subheader("Kết quả so sánh")
        render_comparison(results, route)
        st.caption("Để đối chiếu hai thước đo, xem mức giảm so với tuyến ban đầu và chênh lệch OSRM − Haversine. Tỷ số km/đv. quy ước chỉ mô tả tuyến đang xem.")
        st.caption("Thời gian tuyến ước tính gồm chờ và di chuyển theo mô hình. Thời gian chạy là thời gian xử lý của thuật toán trong demo.")
        if count == 2:
            st.info("Tuyến trực tiếp có hai đầu cố định, nên cả ba thuật toán trả về cùng tuyến.")
        st.caption("Hai đầu tuyến được giữ cố định. Node tô xanh là node đã thay so với tuyến ban đầu.")
        st.caption("λ nhập ở bên trái dùng khi tìm kiếm bằng GA. HGS dùng cấu hình (25,75). Fitness hiển thị được chấm chung ở (25,75).")
    elif saved:
        st.subheader("Kết quả so sánh")
        st.info("Thiết lập đã thay đổi. Bấm Tối ưu để cập nhật kết quả.")
    else:
        st.subheader("Kết quả so sánh")
        st.info("Chọn tuyến và bấm Tối ưu để xem NN, GA và HGS cạnh nhau.")
