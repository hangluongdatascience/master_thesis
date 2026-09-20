"""Full-data EDA computations and section-level plots for the thesis notebook.

No input is modified. Full-data statistics are separate from seeded plot samples.
Waiting-time mapping defaults to the current optimizer's positional convention;
the named FM/SOC/LM convention is also computed as an explicit mapping audit.
"""

import hashlib
import importlib.metadata
import json
import platform
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FuncFormatter
from IPython.display import Markdown, display
from matplotlib.colors import LinearSegmentedColormap

from src.data.load_data import load_locations, parse_route
from src.utils.distance import route_distance
from src.utils.operational_penalty import WAITING_TIME_COLUMNS, TRAVEL_TIME_COLUMNS
from src.visualization.chart_style import COLORS, apply_chart_style, bars, figure, save_and_show, vn_number

TIME_COLUMNS = WAITING_TIME_COLUMNS + TRAVEL_TIME_COLUMNS
REGION_LABELS = {"north": "Bắc", "middle": "Trung", "south": "Nam", "unknown": "Không rõ"}
SCOPE_LABELS = {"inter_region": "Liên vùng", "intra_north": "Nội vùng Bắc", "intra_middle": "Nội vùng Trung", "intra_south": "Nội vùng Nam", "unknown": "Không rõ"}


def node_type(node):
    return "SOC" if str(node).startswith("S") else "HUB" if str(node).startswith("H") else "UNKNOWN"


def sum_observed(frame):
    """Missing-only rows stay missing; partial rows remain observed partial sums."""
    return frame.sum(axis=1, skipna=True, min_count=1)


def waiting_column(position, length, convention):
    if convention == "pipeline":
        return WAITING_TIME_COLUMNS[position] if position < len(WAITING_TIME_COLUMNS) else None
    if convention != "named_slots":
        raise ValueError("waiting_mapping must be 'pipeline' or 'named_slots'")
    if position == 0:
        return WAITING_TIME_COLUMNS[0]
    if position == length - 1:
        return WAITING_TIME_COLUMNS[-1]
    return WAITING_TIME_COLUMNS[position] if position < 4 else None


class FullEDA:
    def __init__(self, root, seed=42, scatter_sample=50000, waiting_mapping="pipeline"):
        if waiting_mapping not in ("pipeline", "named_slots"):
            raise ValueError("Unknown waiting-time mapping")
        self.root = Path(root).resolve()
        self.output = self.root / "data/processed/eda_full_notebook"
        self.figures = self.output / "figures"
        self.tables_dir = self.output / "tables"
        self.seed = seed
        self.scatter_sample = scatter_sample
        self.waiting_mapping = waiting_mapping
        self.tables = {}
        self.assets = []
        apply_chart_style()

    def table(self, name, table, show=True, limit=25):
        self.tables_dir.mkdir(parents=True, exist_ok=True)
        self.tables[name] = table.copy()
        table.to_csv(self.tables_dir / f"{name}.csv", index=False, encoding="utf-8-sig")
        if show:
            try:
                formatters = {c: (lambda x: vn_number(x, 0)) if pd.api.types.is_integer_dtype(table[c])
                              else (lambda x: vn_number(x, 2))
                              for c in table.select_dtypes(include="number").columns}
                styled = table.head(limit).style.set_table_styles([
                    {"selector": "th", "props": [("background-color", COLORS["primary"]), ("color", "white"), ("text-align", "left")]},
                    {"selector": "td", "props": [("padding", "6px 10px"), ("border-bottom", "1px solid " + COLORS["grid"])]},
                ]).format(formatters, na_rep="—")
                display(styled)
            except ImportError:
                display(table.head(limit))
        return table

    def chart(self, fig, name, note=""):
        save_and_show(fig, self.figures, name, note)
        self.assets.append({"name": name, "formats": ["png", "svg"], "dpi": 300, "note": note})

    def load(self):
        self.routes_path = self.root / "data/raw/df_raw_encoded.csv"
        self.locations_path = self.root / "data/raw/df_location_encoded.csv"
        for path in (self.routes_path, self.locations_path):
            if not path.exists():
                raise FileNotFoundError(f"Missing input: {path}")
        raw = pd.read_csv(self.routes_path)
        required = {"route", "order_amount", *TIME_COLUMNS}
        if missing := required.difference(raw.columns):
            raise ValueError(f"Missing route fields: {sorted(missing)}")
        self.locations = load_locations(str(self.locations_path))
        if self.locations["logistic_node"].duplicated().any():
            raise ValueError("Duplicate node identifiers; resolve lookup ambiguity before EDA")
        self.locations["node_type"] = self.locations["logistic_node"].map(node_type)
        if self.locations["region"].isna().any():
            raise ValueError("Missing regions in node lookup")
        self.location_lookup = dict(zip(self.locations.logistic_node, self.locations.latlong))
        self.region_lookup = dict(zip(self.locations.logistic_node, self.locations.region))
        parsed, errors = {}, {}
        for value in raw["route"].dropna().unique():
            try:
                parsed[value] = tuple(parse_route(value))
            except (ValueError, SyntaxError, TypeError) as exc:
                errors[value] = str(exc)
        self.raw_duplicate_count = int(raw.duplicated().sum())
        df = raw.copy()
        df["row_id"] = np.arange(len(df))
        df["parse_error"] = df["route"].isna() | df["route"].isin(errors)
        df["route"] = df["route"].map(parsed).map(lambda x: x if isinstance(x, tuple) else ())
        features = {}
        known_nodes = set(self.location_lookup)
        for route in set(df["route"]):
            regions = [self.region_lookup.get(n, "unknown") for n in route]
            missing_nodes = set(route) - known_nodes
            scope = "unknown" if not regions or "unknown" in regions else (
                "intra_" + regions[0] if len(set(regions)) == 1 else "inter_region")
            features[route] = {
                "route_len": len(route), "intermediate_count": max(len(route) - 2, 0),
                "soc_count": sum(node_type(n) == "SOC" for n in route),
                "missing_lookup": bool(missing_nodes), "duplicate_node": len(set(route)) < len(route),
                "same_endpoints": len(route) >= 2 and route[0] == route[-1], "route_scope": scope,
                "start_region": regions[0] if regions else "unknown", "end_region": regions[-1] if regions else "unknown",
                "geo_distance_km": route_distance(list(route), self.location_lookup) if len(route) >= 2 and not missing_nodes else np.nan,
            }
        for col in next(iter(features.values())):
            df[col] = df["route"].map(lambda route: features[route][col])
        df["valid_for_routing"] = (df.route_len >= 2) & ~df.parse_error & ~df.missing_lookup
        self.numeric_audit = []
        for col in ["order_amount", *TIME_COLUMNS]:
            numeric = pd.to_numeric(df[col], errors="coerce")
            bad = ~np.isfinite(numeric) | (numeric < 0)
            self.numeric_audit.append({"field": col, "missing": int(numeric.isna().sum()),
                "non_numeric": int((df[col].notna() & numeric.isna()).sum()),
                "negative": int((numeric < 0).sum()), "infinite": int(np.isinf(numeric).sum())})
            df[col] = numeric.mask(bad)
        df["total_processing_time"] = sum_observed(df[WAITING_TIME_COLUMNS])
        df["total_travel_time"] = sum_observed(df[TRAVEL_TIME_COLUMNS])
        df["total_time"] = sum_observed(df[TIME_COLUMNS])
        df["total_time_day"] = df.total_time / 86400
        df["processing_hours"] = df.total_processing_time / 3600
        df["travel_hours"] = df.total_travel_time / 3600
        df["observed_time_fields"] = df[TIME_COLUMNS].notna().sum(axis=1)
        self.df = df
        self.valid = df.loc[df.valid_for_routing].copy()
        self.parse_errors = errors
        summary = pd.DataFrame([{"input": "Bản ghi tuyến", "rows": len(df), "columns": len(raw.columns)},
                                {"input": "Tuyến đủ điều kiện EDA khoảng cách", "rows": len(self.valid), "columns": len(raw.columns)},
                                {"input": "Node tham chiếu", "rows": len(self.locations), "columns": 3}])
        self.table("data_scope", summary)
        display(Markdown(f"Tính thống kê trên **toàn bộ {vn_number(len(df))} bản ghi**; lấy mẫu chỉ khi vẽ scatter. Không xóa tuyến lặp, không cắt ngọn dữ liệu."))
        return summary

    def quality(self):
        df = self.df
        checks = {"Tuyến rỗng (parse thành công)": ((df.route_len == 0) & ~df.parse_error).sum(),
            "Tuyến một node": ((df.route_len == 1) & ~df.parse_error).sum(),
            "Lỗi parse tuyến": df.parse_error.sum(), "Tuyến thiếu lookup node": df.missing_lookup.sum(),
            "Tuyến chứa node lặp": df.duplicate_node.sum(), "Tuyến có hai đầu mút trùng": df.same_endpoints.sum(),
            "Bản ghi trùng toàn bộ cột gốc": self.raw_duplicate_count,
            "Chuỗi tuyến lặp (không đồng nghĩa bản ghi lỗi)": df.route.duplicated().sum(),
            "Tuyến không có bất kỳ trường thời gian quan sát": (df.observed_time_fields == 0).sum()}
        self.table("quality_checks", pd.DataFrame([{"check": k, "count": int(v), "pct_records": float(v) / len(df) * 100} for k, v in checks.items()]))
        self.table("numeric_audit", pd.DataFrame(self.numeric_audit))
        status = np.select([df.parse_error, df.missing_lookup, df.route_len == 0, df.route_len == 1],
                           ["Lỗi parse", "Thiếu lookup", "Tuyến rỗng", "Một node"], default="Hợp lệ")
        status_table = pd.Series(status).value_counts().rename_axis("status").reset_index(name="routes")
        self.table("route_validity", status_table)
        missing = df[TIME_COLUMNS].isna().mean().mul(100).sort_values(ascending=False)
        self.table("missing_values", missing.rename_axis("field").reset_index(name="missing_pct"))
        fig, ax = figure("Mức thiếu thời gian khác nhau giữa các vị trí trong tuyến")
        bars(ax[0], missing.index.str.replace("avg_", "", regex=False), missing, horizontal=True, decimals=2)
        ax[0].set_xlabel("Tỷ lệ thiếu (%)")
        self.chart(fig, "missing_time_fields", "Phần thiếu có thể gồm thiếu cấu trúc và thiếu quan sát; không mặc định điền bằng 0.")
        heat = df.groupby("route_len")[TIME_COLUMNS].agg(lambda x: x.isna().mean() * 100)
        self.table("missing_by_route_length", heat.reset_index())
        self.heatmap(heat, "Mức thiếu cần được đọc cùng số node của tuyến", "missing_by_route_length", "%", decimals=1)

    def heatmap(self, data, title, name, unit="", decimals=0, signed=False):
        fig, ax = figure(title)
        ax = ax[0]
        cmap = LinearSegmentedColormap.from_list("thesis_blue", ["#FFFFFF", COLORS["pale_blue"], COLORS["primary"]])
        if signed:
            cmap = LinearSegmentedColormap.from_list("thesis_signed", [COLORS["danger"], "#FFFFFF", COLORS["primary"]])
        image = ax.imshow(data.to_numpy(dtype=float), cmap=cmap, aspect="auto", vmin=-1 if signed else 0, vmax=1 if signed else None)
        ax.grid(False)
        ax.set_xticks(range(len(data.columns)), data.columns, rotation=35, ha="right", fontsize=9)
        ax.set_yticks(range(len(data.index)), data.index)
        for i in range(len(data.index)):
            for j in range(len(data.columns)):
                value = data.iloc[i, j]
                rgba = image.cmap(image.norm(value)) if pd.notna(value) else (1, 1, 1, 1)
                color = "white" if sum(rgba[:3]) < 1.5 else COLORS["text"]
                ax.text(j, i, vn_number(value, decimals), ha="center", va="center", fontsize=9, color=color)
        colorbar = fig.colorbar(image, ax=ax, shrink=0.8, label=unit,
                              format=FuncFormatter(lambda x, _: vn_number(x, 2 if signed else 0)))
        self.chart(fig, name, "Thống kê trên toàn bộ dữ liệu thuộc phạm vi phân tích.")

    def network(self):
        df = self.df
        lengths = df.route_len.value_counts().sort_index()
        intermediate = self.valid.intermediate_count.value_counts().sort_index()
        self.table("route_length_distribution", lengths.rename_axis("nodes").reset_index(name="routes"))
        self.table("intermediate_count_distribution", intermediate.rename_axis("intermediate_nodes").reset_index(name="routes"))
        fig, axes = figure("Cấu trúc tuyến xác định số vị trí mà mô hình có thể can thiệp", 2)
        bars(axes[0], lengths.index.astype(str), lengths)
        axes[0].set(xlabel="Số node (toàn bộ bản ghi)", ylabel="Số bản ghi tuyến")
        bars(axes[1], intermediate.index.astype(str), intermediate)
        axes[1].set(xlabel="Số node trung gian (tuyến hợp lệ)", ylabel="Số tuyến")
        self.chart(fig, "route_structure")
        scopes = self.valid.route_scope.value_counts()
        nodes = self.locations.region.value_counts().reindex(["north", "middle", "south"]).dropna()
        self.table("route_scope_distribution", scopes.rename_axis("scope").reset_index(name="routes"))
        self.table("region_node_distribution", nodes.rename_axis("region").reset_index(name="nodes"))
        fig, axes = figure("Phạm vi tuyến và phân bố cơ sở cần được phân biệt khi mô tả mạng", 2)
        bars(axes[0], [SCOPE_LABELS.get(x, x) for x in scopes.index], scopes, horizontal=True)
        axes[0].set_xlabel("Số tuyến hợp lệ")
        bars(axes[1], [REGION_LABELS.get(x, x) for x in nodes.index], nodes)
        axes[1].set_ylabel("Số node tham chiếu")
        self.chart(fig, "scope_and_region_nodes")
        od = pd.crosstab(self.valid.start_region, self.valid.end_region)
        self.table("region_od_matrix", od.reset_index())
        self.heatmap(od.rename(index=REGION_LABELS, columns=REGION_LABELS), "Ma trận vùng đầu–cuối mô tả hướng luân chuyển của tuyến", "region_od_matrix", "Số tuyến")
        edge_counts = Counter()
        for route, count in self.valid.route.value_counts().items():
            for edge in zip(route, route[1:]):
                edge_counts[edge] += int(count)
        edges = pd.DataFrame([{"from_node": a, "to_node": b, "frequency": count,
            "from_region": self.region_lookup.get(a, "unknown"),
            "to_region": self.region_lookup.get(b, "unknown")} for (a, b), count in edge_counts.items()])
        edges = edges.sort_values("frequency", ascending=False)
        self.table("directed_edge_frequency", edges)
        candidate_rows = []
        region_sizes = self.locations.region.value_counts().to_dict()
        for route, count in self.valid.route.value_counts().items():
            for node in route[1:-1]:
                region = self.region_lookup[node]
                excluded = len({end for end in (route[0], route[-1]) if self.region_lookup[end] == region})
                candidate_rows.append({"region": region, "candidate_size": region_sizes[region] - excluded,
                                       "position_occurrences": int(count)})
        if candidate_rows:
            candidate_summary = pd.DataFrame(candidate_rows).groupby(["region", "candidate_size"]).position_occurrences.sum().reset_index()
            self.table("candidate_set_size_distribution", candidate_summary)
        fig, axes = figure("Tọa độ đã biến đổi chỉ dùng để so sánh nội bộ, không phải bản đồ thực")
        ax = axes[0]
        for region, color in zip(["north", "middle", "south"], [COLORS["primary"], COLORS["secondary"], COLORS["light_blue"]]):
            group = self.locations.loc[self.locations.region == region]
            coords = np.array(group.latlong.tolist())
            ax.scatter(coords[:, 1], coords[:, 0], s=14, color=color, label=REGION_LABELS[region], alpha=0.75)
        ax.set(xlabel="Kinh độ đã biến đổi (độ)", ylabel="Vĩ độ đã biến đổi (độ)")
        ax.legend(frameon=False)
        self.chart(fig, "encoded_coordinate_layout", "Không chồng tọa độ biến đổi lên bản đồ địa lý thật.")

    def distribution(self, column, title, name, label, all_records=False):
        values = (self.df if all_records else self.valid)[column].dropna()
        desc = values.describe(percentiles=[.01, .05, .25, .5, .75, .95, .99]).rename_axis("statistic").reset_index(name=column)
        self.table(name + "_describe", desc)
        fig, axes = figure(title, 2)
        axes[0].hist(values, bins=60, color=COLORS["secondary"])
        axes[0].set(xlabel=label, ylabel="Số bản ghi", title="Toàn miền giá trị — không cắt ngọn")
        positive = values[values > 0]
        if not positive.empty:
            lo, hi = positive.min(), positive.max()
            bins = np.geomspace(lo, hi, 60) if hi > lo else 10
            axes[1].hist(positive, bins=bins, color=COLORS["primary"])
            axes[1].set_xscale("log")
        axes[1].set(xlabel=label + " — trục log", ylabel="Số bản ghi", title="Phân bố giá trị dương")
        self.chart(fig, name, f"Số quan sát: {vn_number(len(values))}; panel log chỉ loại giá trị ≤ 0 ({vn_number((values <= 0).sum())} bản ghi).")

    def time_and_groups(self):
        v = self.valid
        component = pd.DataFrame({"component": ["Chờ/xử lý tại node", "Di chuyển"],
            "mean_hours": [v.processing_hours.mean(), v.travel_hours.mean()],
            "median_hours": [v.processing_hours.median(), v.travel_hours.median()],
            "observed_rows": [v.processing_hours.count(), v.travel_hours.count()]})
        self.table("processing_vs_travel", component)
        fig, axes = figure("Cần xét cả thời gian tại node và thời gian trên chặng")
        bars(axes[0], component.component, component.mean_hours, decimals=2)
        axes[0].set_ylabel("Thời gian quan sát trung bình (giờ)")
        self.chart(fig, "processing_vs_travel", "Tổng thành phần có quan sát; thiếu dữ liệu không đồng nghĩa thời gian bằng 0. Không suy ra quan hệ nhân quả.")
        for group, label in [("route_len", "Số node"), ("soc_count", "Số SOC"), ("route_scope", "Phạm vi tuyến")]:
            summary = v.groupby(group).agg(routes=("row_id", "size"), distance_mean_km=("geo_distance_km", "mean"),
                distance_median_km=("geo_distance_km", "median"), time_mean_days=("total_time_day", "mean"),
                time_median_days=("total_time_day", "median"), order_mean=("order_amount", "mean"),
                time_observed_rows=("total_time_day", "count")).reset_index()
            self.table("time_distance_by_" + group, summary)
            fig, axes = figure("So sánh khoảng cách và thời gian trên cùng nhóm tuyến", 2)
            labels = [SCOPE_LABELS.get(x, x) if group == "route_scope" else str(x) for x in summary[group]]
            bars(axes[0], labels, summary.distance_mean_km, decimals=1)
            bars(axes[1], labels, summary.time_mean_days, decimals=2)
            axes[0].set(xlabel=label, ylabel="Khoảng cách Haversine trung bình (km)")
            axes[1].set(xlabel=label, ylabel="Tổng thời gian quan sát trung bình (ngày)")
            if group == "route_scope":
                for ax in axes:
                    ax.tick_params(axis="x", labelrotation=25)
            self.chart(fig, "distance_time_by_" + group, "Hai panel có thang đo riêng; không dùng trục tung kép. Khoảng cách và thời gian đều là proxy.")

    def build_node_tables(self):
        v = self.valid
        pieces = []
        for pos in range(int(v.route_len.max())):
            part = v.loc[v.route_len > pos]
            named_values = np.full(len(part), np.nan)
            for length in part.route_len.unique():
                mask = part.route_len.to_numpy() == length
                col = waiting_column(pos, int(length), "named_slots")
                if col is not None:
                    named_values[mask] = part.loc[mask, col]
            pipeline_col = waiting_column(pos, int(v.route_len.max()), "pipeline")
            pieces.append(pd.DataFrame({
                "node": pd.Categorical(part.route.map(lambda r: r[pos]), categories=self.locations.logistic_node),
                "position": np.full(len(part), pos, dtype=np.int8),
                "relative_position": (pos / (part.route_len.to_numpy() - 1)).astype("float32"),
                "order_amount": part.order_amount.to_numpy(),
                "waiting_pipeline": part[pipeline_col].to_numpy() if pipeline_col else np.nan,
                "waiting_named_slots": named_values,
            }))
        occurrences = pd.concat(pieces, ignore_index=True)
        occurrences["waiting_sec"] = occurrences["waiting_" + self.waiting_mapping]
        summary = occurrences.groupby("node", observed=True).agg(frequency=("position", "size"),
            order_sum_proxy=("order_amount", "sum"), order_mean=("order_amount", "mean"),
            waiting_observations=("waiting_sec", "count"), waiting_mean_sec=("waiting_sec", "mean"),
            waiting_median_sec=("waiting_sec", "median"), relative_position_mean=("relative_position", "mean"))
        summary["capacity_p95_proxy"] = occurrences.groupby("node", observed=True).order_amount.quantile(.95) * 1.10
        summary = summary.reset_index()
        summary["node_type"] = summary.node.map(node_type).astype(str)
        summary["region"] = summary.node.map(self.region_lookup).astype(str)
        summary["waiting_mean_hours"] = summary.waiting_mean_sec / 3600
        summary["waiting_observed_pct"] = summary.waiting_observations / summary.frequency * 100
        summary = summary.sort_values("frequency", ascending=False)
        self.nodes = summary
        self.table("node_operational_summary", summary)
        self.table("top_nodes", summary.head(20))
        audits = []
        for convention in ("pipeline", "named_slots"):
            grouped = occurrences.assign(node_type=occurrences.node.map(node_type).astype(str)).groupby("node_type")["waiting_" + convention].agg(["count", "mean", "median"]).reset_index()
            grouped["mapping"] = convention
            audits.append(grouped)
        self.table("waiting_mapping_audit", pd.concat(audits, ignore_index=True))
        self.position_groups = [occurrences.loc[occurrences.node.map(node_type) == kind, "relative_position"].to_numpy() for kind in ["HUB", "SOC"]]
        self.table("node_position_summary", pd.DataFrame([
            {"node_type": kind, "count": len(values), "mean": np.mean(values), "median": np.median(values)}
            for kind, values in zip(["HUB", "SOC"], self.position_groups)]))
        type_summary = occurrences.assign(node_type=occurrences.node.map(node_type).astype(str)).groupby("node_type").agg(
            frequency=("position", "size"), waiting_observations=("waiting_sec", "count"), waiting_mean_sec=("waiting_sec", "mean")).reset_index()
        self.type_summary = type_summary
        self.table("node_type_summary", type_summary)
        del occurrences, pieces
        display(Markdown(f"**Ánh xạ dùng cho biểu đồ node: `{self.waiting_mapping}`.** Bảng `waiting_mapping_audit` so sánh với cách hiểu theo tên cột FM/SOC/LM. Capacity = phân vị 95% × 1,10, tính trong tập tuyến hợp lệ; không phải công suất thiết kế."))

    def node_plots(self):
        top = self.nodes.head(20)
        fig, axes = figure("Tần suất xuất hiện giúp nhận diện cơ sở cần phân tích sâu hơn")
        bars(axes[0], top.node.astype(str), top.frequency, horizontal=True)
        axes[0].set_xlabel("Số lượt xuất hiện trong tuyến hợp lệ")
        self.chart(fig, "top_20_nodes", "Một node có thể xuất hiện nhiều lần; tần suất cao chưa chứng minh là nguyên nhân bottleneck.")
        types = self.type_summary
        fig, axes = figure("Vai trò của SOC và HUB được xem xét theo tần suất và thời gian", 2)
        bars(axes[0], types.node_type, types.frequency)
        axes[0].set_ylabel("Lượt xuất hiện")
        bars(axes[1], types.node_type, types.waiting_mean_sec / 3600, decimals=2)
        axes[1].set_ylabel("Thời gian chờ quan sát trung bình (giờ)")
        self.chart(fig, "soc_hub_frequency_waiting", f"Ánh xạ: {self.waiting_mapping}. Số quan sát và hai cách ánh xạ được lưu ở bảng kiểm tra.")
        fig, axes = figure("Vị trí tương đối mô tả vai trò của node trong tuyến")
        axes[0].boxplot(self.position_groups, tick_labels=["HUB", "SOC"], patch_artist=True,
            boxprops={"facecolor": COLORS["pale_blue"], "edgecolor": COLORS["primary"]},
            medianprops={"color": COLORS["primary"], "linewidth": 2}, showfliers=False)
        axes[0].set_ylabel("Vị trí tương đối (0: đầu; 1: cuối)")
        self.chart(fig, "node_relative_position", "Tính trên toàn bộ lượt xuất hiện; vị trí không áp đặt ràng buộc nghiệp vụ.")
        eligible = self.nodes.loc[(self.nodes.waiting_observations >= 30) & self.nodes.waiting_mean_hours.notna()]
        fig, axes = figure("Sàng lọc bottleneck tiềm năng cần xét cả mức tải và thời gian chờ")
        ax = axes[0]
        ax.scatter(eligible.frequency, eligible.waiting_mean_hours, s=25, alpha=.7, color=COLORS["secondary"])
        for row in eligible.head(5).itertuples():
            ax.annotate(str(row.node), (row.frequency, row.waiting_mean_hours), xytext=(5, 5), textcoords="offset points", fontsize=9)
        ax.set(xlabel="Lượt xuất hiện trong tuyến hợp lệ", ylabel="Thời gian chờ trung bình (giờ)")
        self.chart(fig, "bottleneck_screening", f"Chỉ node có ≥ 30 quan sát chờ; ánh xạ {self.waiting_mapping}. Đây là sàng lọc, không phải kết luận nhân quả.")
        fig, axes = figure("Capacity proxy phản ánh phân bố lượng đơn lịch sử tại node")
        axes[0].hist(self.nodes.capacity_p95_proxy.dropna(), bins=40, color=COLORS["primary"])
        axes[0].set(xlabel="Capacity proxy = P95 lượng đơn × 1,10 (đơn/bản ghi)", ylabel="Số node")
        self.chart(fig, "capacity_proxy_distribution", "Không cộng capacity này như công suất đồng thời toàn mạng; giá trị dùng cho phân tích proxy.")

    def relationships(self):
        cols = ["route_len", "soc_count", "geo_distance_km", "order_amount", "processing_hours", "travel_hours", "total_time_day"]
        corr = self.valid[cols].corr(method="spearman")
        counts = self.valid[cols].notna().astype("int64").T.dot(self.valid[cols].notna().astype("int64"))
        self.table("spearman_correlation", corr.reset_index(names="variable"))
        self.table("correlation_pairwise_n", counts.reset_index(names="variable"))
        self.heatmap(corr, "Tương quan mô tả không thay thế kiểm định quan hệ nhân quả", "spearman_correlation", "Spearman ρ", 2, signed=True)
        pairs = [("geo_distance_km", "travel_hours"), ("order_amount", "processing_hours")]
        stratified = []
        for length, group in self.valid.groupby("route_len"):
            for x, y in pairs:
                complete = group[[x, y]].dropna()
                stratified.append({"route_len": length, "x": x, "y": y, "pairwise_n": len(complete), "spearman": complete[x].corr(complete[y], method="spearman")})
        self.table("correlation_by_route_length", pd.DataFrame(stratified))
        sample = self.valid.sample(n=min(self.scatter_sample, len(self.valid)), random_state=self.seed)
        self.table("scatter_sample_row_ids", sample[["row_id"]], show=False)
        fig, axes = figure("Quan hệ giữa khoảng cách, lượng đơn và thời gian có thể khác theo nhóm", 2)
        labels = {"geo_distance_km": "Khoảng cách Haversine (km)", "travel_hours": "Thời gian di chuyển quan sát (giờ)",
                  "order_amount": "Lượng đơn (đơn/bản ghi)", "processing_hours": "Thời gian chờ/xử lý quan sát (giờ)"}
        for ax, (x, y) in zip(axes, pairs):
            ax.scatter(sample[x], sample[y], s=5, alpha=.15, color=COLORS["secondary"], rasterized=True)
            ax.set(xlabel=labels[x], ylabel=labels[y])
        self.chart(fig, "distance_orders_time_relationships", f"Scatter lấy mẫu {vn_number(len(sample))} tuyến, seed={self.seed}; bảng tương quan dùng toàn bộ cặp có quan sát.")

    def outliers(self):
        rows = []
        for col in ["geo_distance_km", "order_amount", "total_time_day"]:
            s = self.valid[col].dropna()
            q1, q3 = s.quantile([.25, .75])
            low, high = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
            flagged = (s < low) | (s > high)
            rows.append({"variable": col, "lower_iqr_fence": low, "upper_iqr_fence": high,
                         "flagged_rows": int(flagged.sum()), "flagged_pct": flagged.mean() * 100})
            self.table("largest_" + col, self.valid.nlargest(20, col)[["row_id", "route", "route_len", "route_scope", "geo_distance_km", "order_amount", "total_time_day"]])
        self.table("iqr_outlier_audit", pd.DataFrame(rows))
        display(Markdown("Quy tắc IQR chỉ đánh dấu để kiểm tra; **không tự xóa hoặc winsorize**. Tổng thời gian một phần và tọa độ biến đổi có thể ảnh hưởng cách đọc cực trị."))

    def nearest_neighbor(self):
        path = self.root / "data/processed/nearest_neighbor_results.csv"
        if not path.exists():
            display(Markdown("**Chưa có kết quả NN.** Chạy `experiments/run_nearest_neighbor.py` nếu cần; EDA không tự chạy tối ưu hóa."))
            return
        columns = ["row_id", "success", "original_distance_km", "predicted_distance_km", "improvement_km", "improvement_pct"]
        results = pd.read_csv(path, usecols=columns)
        if results.row_id.duplicated().any():
            raise ValueError("NN row_id is not unique; do not aggregate a many-to-many join")
        nn = results.merge(self.valid[["row_id", "route_len", "route_scope", "geo_distance_km"]], on="row_id", validate="one_to_one")
        successful = nn.success.astype(str).str.lower().isin(["true", "1"])
        display(Markdown(f"Ghép theo row_id: {vn_number(len(nn))} tuyến; {vn_number((~successful).sum())} kết quả không thành công; {vn_number(len(self.valid) - len(nn))} tuyến hợp lệ thiếu kết quả."))
        nn = nn.loc[successful].copy()
        if nn.empty:
            display(Markdown("Không có kết quả NN thành công để phân tích."))
            return
        if not np.allclose(nn.original_distance_km, nn.geo_distance_km, atol=1e-6, rtol=1e-8):
            raise ValueError("NN distances do not match current inputs; regenerate NN before comparison")
        nn["improvement_km"] = nn.original_distance_km - nn.predicted_distance_km
        nn["improvement_pct"] = np.divide(nn.improvement_km * 100, nn.original_distance_km,
            out=np.zeros(len(nn)), where=nn.original_distance_km.to_numpy() != 0)
        summary = pd.DataFrame([{"routes": len(nn), "avg_original_km": nn.original_distance_km.mean(),
            "avg_predicted_km": nn.predicted_distance_km.mean(), "avg_improvement_km": nn.improvement_km.mean(),
            "avg_route_improvement_pct": nn.improvement_pct.mean(),
            "aggregate_distance_reduction_pct": nn.improvement_km.sum() / nn.original_distance_km.sum() * 100,
            "improved_routes_pct": (nn.improvement_km > 0).mean() * 100, "worse_routes_pct": (nn.improvement_km < 0).mean() * 100}])
        self.table("nn_optimization_gap_summary", summary)
        by = nn.groupby("route_len").agg(routes=("row_id", "size"), improvement_pct=("improvement_pct", "mean"),
             improved_routes_pct=("improvement_km", lambda x: (x > 0).mean() * 100)).reset_index()
        self.table("nn_gap_by_route_length", by)
        self.table("nn_gap_by_scope", nn.groupby("route_scope").agg(routes=("row_id", "size"), avg_improvement_pct=("improvement_pct", "mean")).reset_index())
        fig, axes = figure("Nearest Neighbor cho thấy tiềm năng của việc chỉ sắp xếp node hiện hữu", 2)
        axes[0].hist(nn.improvement_pct, bins=80, color=COLORS["light_blue"])
        axes[0].set(xlabel="Cải thiện khoảng cách (%)", ylabel="Số tuyến")
        bars(axes[1], by.route_len.astype(str), by.improvement_pct, color=COLORS["light_blue"], decimals=2)
        axes[1].set(xlabel="Số node", ylabel="Cải thiện trung bình mỗi tuyến (%)")
        self.chart(fig, "nn_initial_gap", "NN giữ cố định hai đầu mút, không thay node. Gap heuristic không phải optimality gap có chứng minh.")

    def finish(self):
        def fingerprint(path):
            digest = hashlib.sha256()
            with path.open("rb") as handle:
                for block in iter(lambda: handle.read(1024 * 1024), b""):
                    digest.update(block)
            return {"path": str(path.relative_to(self.root)), "bytes": path.stat().st_size, "sha256": digest.hexdigest()}
        style_path = self.root / "docs/chart_style_skills.md"
        nn_path = self.root / "data/processed/nearest_neighbor_results.csv"
        input_paths = [self.routes_path, self.locations_path, style_path]
        if "nn_optimization_gap_summary" in self.tables:
            input_paths.append(nn_path)
        metadata = {"generated_at_utc": datetime.now(timezone.utc).isoformat(), "python": sys.version,
            "platform": platform.platform(), "seed": self.seed, "scatter_sample": self.scatter_sample,
            "waiting_mapping": self.waiting_mapping, "total_rows": len(self.df), "valid_rows": len(self.valid),
            "inputs": [fingerprint(p) for p in input_paths],
            "packages": {p: importlib.metadata.version(p) for p in ["pandas", "numpy", "matplotlib", "ipykernel", "nbclient", "nbformat"]},
            "tables": list(self.tables), "figures": self.assets,
            "metric_notes": {"distance": "Haversine on transformed coordinates; not road distance",
                "time": "Observed nonnegative finite values summed with min_count=1; partial sums retained",
                "capacity": "P95 order_amount per node occurrence in valid routes times 1.10",
                "correlation": "Full-data pairwise Spearman; descriptive, not causal"}}
        self.output.mkdir(parents=True, exist_ok=True)
        (self.output / "run_manifest.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
        display(Markdown(f"Đã xuất **{len(self.tables)} bảng CSV** và **{len(self.assets)} hình (PNG 300 DPI + SVG)** vào `{self.output.relative_to(self.root)}`. Manifest lưu seed, phiên bản, hash dữ liệu và quy ước metric."))
        return metadata
