import pandas as pd


def add_route_validity_columns(route_df: pd.DataFrame) -> pd.DataFrame:
    df = route_df.copy()
    df["route_len"] = df["route"].apply(len)
    df["valid_for_routing"] = df["route_len"] >= 2
    df["invalid_reason"] = None
    df.loc[df["route_len"] == 0, "invalid_reason"] = "empty_route"
    df.loc[df["route_len"] == 1, "invalid_reason"] = "single_node_route"
    return df


def filter_valid_routes(route_df: pd.DataFrame) -> pd.DataFrame:
    df = add_route_validity_columns(route_df)
    return df[df["valid_for_routing"]].copy()


def route_validity_summary(route_df: pd.DataFrame) -> pd.DataFrame:
    df = add_route_validity_columns(route_df)
    return (
        df["invalid_reason"]
        .fillna("valid")
        .value_counts()
        .rename_axis("route_status")
        .reset_index(name="num_routes")
    )
