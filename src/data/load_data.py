import ast
import re

import pandas as pd


def parse_latlong(value: str) -> tuple:
    if pd.isna(value):
        raise ValueError("latlong is NaN")

    text = str(value).strip()

    # Handle strings like:
    # "(np.float64(3.92), np.float64(11.08))"
    text = re.sub(r"np\.float64\(([^)]+)\)", r"\1", text)

    result = ast.literal_eval(text)

    if not isinstance(result, tuple) or len(result) != 2:
        raise ValueError(f"Invalid latlong format: {value}")

    return result


def parse_route(value: str) -> list:
    if pd.isna(value):
        raise ValueError("route is NaN")

    result = ast.literal_eval(value)

    if not isinstance(result, list):
        raise ValueError(f"Invalid route format: {value}")

    return [str(node).strip() for node in result if str(node).strip() != ""]


def load_locations(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)

    required_cols = ["logistic_node", "latlong"]
    for col in required_cols:
        if col not in df.columns:
            raise ValueError(f"Missing column in locations file: {col}")

    df["latlong"] = df["latlong"].apply(parse_latlong)

    return df


def load_routes(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)

    if "route" not in df.columns:
        raise ValueError("Missing column in routes file: route")

    df["route"] = df["route"].apply(parse_route)

    return df