# GA Variants Methodology Draft

## Problem Setting

Each route is represented as:

```text
Hub_start -> intermediate logistics nodes -> Hub_end
```

The start hub and end hub are kept fixed. The Genetic Algorithm searches for alternative intermediate nodes. Candidate nodes for each intermediate position are restricted to the same region as the original node at that position.

## Chromosome Representation

A chromosome is a list of intermediate logistics nodes:

```text
[node_1, node_2, ..., node_k]
```

The full route is reconstructed as:

```text
[hub_start] + chromosome + [hub_end]
```

## Candidate Constraint

For each gene position, the candidate set contains logistics nodes in the same region as the corresponding original intermediate node. The start and end hubs are excluded from candidate sets.

This keeps the generated route structurally close to the original route design while allowing node replacement within the same regional operating context.

## Fitness Function

The constrained GA objective follows the thesis proposal:

```text
fitness = distance + lambda_capacity * penalty_capacity + lambda_time * penalty_time
```

Where:

- `distance`: total geographic distance of the route, computed with Haversine distance.
- `penalty_capacity`: normalized overload penalty based on historical `order_amount` and estimated node capacity.
- `penalty_time`: normalized overtime penalty based on estimated route time and historical route time threshold.

## Operational Penalty Estimation

Because the dataset does not include an explicit operational capacity table, capacity and time constraints are estimated from historical data.

Capacity proxy:

- For each node, historical `order_amount` values are collected from routes passing through that node.
- Node capacity is estimated from the high quantile of historical load with a multiplier.
- A candidate route receives capacity penalty if its `order_amount` exceeds estimated capacity at selected nodes.

Time proxy:

- Edge travel time is estimated from observed travel-time columns.
- Node waiting/processing time is estimated from observed waiting-time columns.
- Missing edge time is approximated using geographic distance and median seconds-per-km from observed edges.
- A route receives time penalty when estimated route time exceeds the historical route time limit.

## GA Variants

Four variants are used for ablation and comparison:

| Variant | lambda_capacity | lambda_time | Purpose |
|---|---:|---:|---|
| `ga_distance_only` | 0 | 0 | Unconstrained GA baseline; optimizes only distance. |
| `ga_capacity_only` | > 0 | 0 | Tests impact of capacity penalty only. |
| `ga_time_only` | 0 | > 0 | Tests impact of time penalty only. |
| `ga_capacity_time` | > 0 | > 0 | Full constrained model aligned with the thesis formulation. |

## Current Quick Experiment

The current quick experiment uses:

- Sample: 10% valid routes.
- Valid route definition: route has at least 2 logistics nodes.
- Population size: 20.
- Generations: 10.
- Crossover rate: 0.9.
- Mutation rate: 0.1.
- Elitism size: 2.
- Tournament size: 3.
- Random seed: 42.

The quick experiment is used to verify implementation correctness and compare broad behavior before running full-data experiments.

## Interpretation

The unconstrained GA is expected to achieve the highest distance improvement because it only optimizes geographic distance. Constrained variants may produce slightly lower distance improvement, but they better reflect operational feasibility by balancing route distance with capacity and time penalties.
