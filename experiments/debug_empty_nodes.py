import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.data.load_data import load_routes


def main():
    route_df = load_routes("data/raw/df_raw_encoded.csv")

    bad_count = 0

    for idx, row in route_df.iterrows():
        route = row["route"]

        bad_nodes = [node for node in route if not isinstance(node, str) or node.strip() == ""]

        if bad_nodes:
            print(f"Bad row: {idx}")
            print("Route:", route)
            print("Bad nodes:", bad_nodes)
            bad_count += 1

            if bad_count >= 5:
                break

    print("\nDone")


if __name__ == "__main__":
    main()