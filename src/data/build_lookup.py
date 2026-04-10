from __future__ import annotations

import pandas as pd


def build_location_dict(loc_df: pd.DataFrame) -> dict:
    required_cols = ["logistic_node", "latlong"]
    missing = set(required_cols) - set(loc_df.columns)
    if missing:
        raise ValueError(f"Missing columns in locations dataframe: {missing}")

    return dict(zip(loc_df["logistic_node"], loc_df["latlong"]))


def build_region_lookup(loc_df: pd.DataFrame) -> dict:
    required_cols = ["logistic_node", "region"]
    missing = set(required_cols) - set(loc_df.columns)
    if missing:
        raise ValueError(f"Missing columns in locations dataframe: {missing}")

    return dict(zip(loc_df["logistic_node"], loc_df["region"]))