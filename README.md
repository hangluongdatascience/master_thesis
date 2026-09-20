# Thesis Official

Route optimization experiments for thesis work.

## Current Methods

- Historical baseline: replays the original route unchanged.
- Nearest Neighbor: greedily reorders intermediate nodes while keeping the original start hub and end hub fixed.
- Genetic Algorithm: selects/replaces intermediate nodes from candidates in the same region as each original intermediate position, while keeping the original start hub and end hub fixed.

The current GA formulation is node replacement by region, not only route reordering over the original intermediate nodes.

## Data

Expected input files:

- `data/raw/df_location_encoded.csv`
- `data/raw/df_raw_encoded.csv`

Generated result files:

- `data/processed/historical_results.csv`
- `data/processed/historical_summary.csv`
- `data/processed/nearest_neighbor_results.csv`
- `data/processed/nearest_neighbor_summary.csv`
- `data/processed/ga_results.csv`
- `data/processed/ga_summary.csv`

Large raw and processed data files are ignored by Git.

## Full EDA notebook

Open `notebooks/full_eda_analysis.ipynb` and select the `route_optimize` Python
kernel, then **Run All** and save. This notebook recomputes statistics directly
from both raw CSVs and displays tables and plots inline. All parsing, distance,
EDA calculations and chart-style helpers are defined inside the notebook;
it does not import any project modules or require the `src` directory.
Each of the 23 figures has its own editable code cell with explicit plotting
commands and `figsize`. After running the data-preparation cells once, edit
and rerun an individual figure cell without rerunning the entire analysis.
The analysis is organized around eight explicit EDA questions. Every figure
is labelled with its question ID; each section ends with a data-computed answer,
evidence references and interpretation limits. Multi-field surveys use grids:
nine timing fields, three key distributions, grouped operational metrics and
four scatter relationships. The final `tables/eda_question_answers.csv`
collects all eight answers for thesis drafting.
The older
`full_eda_report.ipynb` is retained as the legacy report viewer.

```powershell
.\route_optimize\Scripts\python.exe -m pip install -r requirements-eda.txt
.\route_optimize\Scripts\python.exe experiments/execute_eda_notebook.py
```

The execution command saves all cell outputs in the notebook. Publication
assets are exported to `data/processed/eda_full_notebook/`: CSV tables, PNG
figures at 300 DPI, SVG figures, and a run manifest with input/style SHA-256,
package versions and seed. Figures follow `docs/chart_style_skills.md` using
the palette and style helpers embedded in the notebook. The pastel fill/stroke
palette keeps North blue, Central orange and South green consistent across
regional figures, with purple for extra categories. Bars, histograms and scatter
have matching strokes for contrast. Fonts prefer Helvetica, Arial, Aptos, then
DejaVu Sans; base text is 14 pt, titles 20 pt and axis labels 15 pt.
Full-data statistics are not sampled;
only scatter plots use a reproducible sample (50,000 rows, seed 42).

`WAITING_MAPPING` defaults to the optimizer's positional convention. The
notebook also audits the named FM/SOC/LM convention, since short routes can
otherwise attach the wrong waiting-time column to the final hub. The EDA
does not change the optimizer or silently treat missing time as zero.
After rerunning selected figures, rerun the last notebook cell to refresh the
manifest. Figure assets are tracked by filename, so repeated edits do not
inflate the figure count.

## Setup

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
```

## Run Experiments

```powershell
py experiments/run_baseline.py
py experiments/run_nearest_neighbor.py
py experiments/run_basic_ga.py
py experiments/run_ga_variants_10pct.py
```

`run_ga_variants_10pct.py` runs a quick 10% sample comparison with four GA variants:

- `ga_distance_only`: no operational penalty
- `ga_capacity_only`: capacity penalty only
- `ga_time_only`: time penalty only
- `ga_capacity_time`: both capacity and time penalties

The quick-run defaults are `GA_POPULATION_SIZE=20` and `GA_GENERATIONS=10`. Override them with environment variables when tuning.

## Metrics

All methods should report `improvement_pct` as percent:

```text
improvement_pct = (original_distance_km - predicted_distance_km) / original_distance_km * 100
```

Summaries report:

- `num_total_routes`
- `num_success_routes`
- `num_failed_routes`
- `num_improved_routes`
- `improved_route_pct`
- average distance and improvement metrics over successful routes only
- max/min improvement
- average runtime per successful route

Result rows include:

- `runtime_sec`
- `success`
- `error_reason`
- `best_fitness`
- `capacity_penalty`
- `time_penalty`
