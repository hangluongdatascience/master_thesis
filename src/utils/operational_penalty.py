from __future__ import annotations

import pandas as pd

from src.utils.distance import route_distance


WAITING_TIME_COLUMNS = [
    "avg_waiting_time_fm",
    "avg_waiting_time_soc1",
    "avg_waiting_time_soc2",
    "avg_waiting_time_soc3",
    "avg_waiting_time_lm",
]

TRAVEL_TIME_COLUMNS = [
    "avg_travel_time_fm_to_soc1",
    "avg_travel_time_soc1_to_soc2",
    "avg_travel_time_soc2_to_soc3",
    "avg_travel_time_soc3_to_lm",
]


def _valid_number(value) -> bool:
    return value is not None and not pd.isna(value)


def estimate_operational_lookups(
    route_df: pd.DataFrame,
    location_dict: dict,
    capacity_quantile: float = 0.95,
    capacity_multiplier: float = 1.10,
) -> dict:
    """
    Estimate operational proxy lookups from historical route rows.

    Capacity is approximated from historical order volume passing through each node.
    Travel time and waiting time are averaged from observed route positions.
    """

    node_orders = {}
    node_waiting_times = {}
    edge_travel_times = {}
    observed_sec_per_km = []

    for _, row in route_df.iterrows():
        route = row["route"]
        if not isinstance(route, list) or len(route) == 0:
            continue

        order_amount = row.get("order_amount")
        if _valid_number(order_amount):
            for node in route:
                node_orders.setdefault(node, []).append(float(order_amount))

        for pos, node in enumerate(route):
            wait_col = WAITING_TIME_COLUMNS[pos] if pos < len(WAITING_TIME_COLUMNS) else None
            if wait_col is not None and wait_col in route_df.columns:
                waiting_time = row.get(wait_col)
                if _valid_number(waiting_time):
                    node_waiting_times.setdefault(node, []).append(float(waiting_time))

        for edge_pos in range(min(len(route) - 1, len(TRAVEL_TIME_COLUMNS))):
            travel_col = TRAVEL_TIME_COLUMNS[edge_pos]
            if travel_col not in route_df.columns:
                continue

            travel_time = row.get(travel_col)
            if not _valid_number(travel_time):
                continue

            edge = (route[edge_pos], route[edge_pos + 1])
            travel_time = float(travel_time)
            edge_travel_times.setdefault(edge, []).append(travel_time)

            try:
                distance_km = route_distance(list(edge), location_dict)
            except Exception:
                distance_km = 0.0

            if distance_km > 0:
                observed_sec_per_km.append(travel_time / distance_km)

    capacity_lookup = {}
    for node, values in node_orders.items():
        series = pd.Series(values)
        capacity_lookup[node] = float(series.quantile(capacity_quantile) * capacity_multiplier)

    node_waiting_lookup = {
        node: float(pd.Series(values).mean())
        for node, values in node_waiting_times.items()
    }
    edge_time_lookup = {
        edge: float(pd.Series(values).mean())
        for edge, values in edge_travel_times.items()
    }

    default_sec_per_km = (
        float(pd.Series(observed_sec_per_km).median())
        if observed_sec_per_km
        else 180.0
    )
    default_waiting_sec = (
        float(pd.Series(node_waiting_lookup.values()).median())
        if node_waiting_lookup
        else 0.0
    )

    return {
        "capacity_lookup": capacity_lookup,
        "node_waiting_lookup": node_waiting_lookup,
        "edge_time_lookup": edge_time_lookup,
        "default_sec_per_km": default_sec_per_km,
        "default_waiting_sec": default_waiting_sec,
    }


def observed_route_time_sec(row: pd.Series) -> float | None:
    total = 0.0
    found = False

    for col in WAITING_TIME_COLUMNS + TRAVEL_TIME_COLUMNS:
        value = row.get(col)
        if _valid_number(value):
            total += float(value)
            found = True

    return total if found else None


def build_operational_context(row: pd.Series, time_limit_multiplier: float = 1.10) -> dict:
    observed_time_sec = observed_route_time_sec(row)
    time_limit_sec = (
        observed_time_sec * time_limit_multiplier
        if observed_time_sec is not None
        else None
    )

    order_amount = row.get("order_amount")
    if not _valid_number(order_amount):
        order_amount = None

    return {
        "order_amount": float(order_amount) if order_amount is not None else None,
        "observed_time_sec": observed_time_sec,
        "time_limit_sec": time_limit_sec,
    }
