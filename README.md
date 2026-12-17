# 32 Road Networks: Fastest Python Shortest Paths

[![make.fun · u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/firehorse20/32-road-networks-fastest-python/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/firehorse20/32-road-networks-fastest-python/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Entry for make.fun competition `u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5`.
`main.py` reads the single test file from `$MAKEFUN_INPUT_DIR` (fallback `/input`),
runs a multi-source Dijkstra per map, and writes `<reachable_count> <sum_of_distances>`
per map to `$MAKEFUN_OUTPUT_DIR` (fallback `/output`).

## Approach

Speed is the score, so the program is built around the cheapest Python-level
operations, measured component by component:

- **Parsing** dominates (up to ~240k integers per test), so the input is read
  once and parsed with `list(map(int, parts))`, where `parts` comes from
  replacing LF with space and splitting on a single space (faster than
  whitespace splitting), with a fallback to `data.split()` if the layout
  ever deviates.
- **Graph build** iterates the flat integer list three at a time with
  `zip(it, it, it)` and stores each road as one packed integer
  `(v << 20) | w` in per-node adjacency lists, tracking the maximum road
  length on the same pass.
- **Shortest paths**, chosen per map by shape:
  - dense small maps (`4*M > 5*N*N`): parallel roads are collapsed to the
    minimum per ordered pair in a matrix, then a dense Dijkstra settles
    nodes with C-speed `min`/`index` scans;
  - all-zero road lengths: plain DFS reachability (every reachable distance
    is 0);
  - maximum road length at most 2048: Dijkstra over distance buckets — a
    heap of distinct distances, each holding the nodes known at that
    distance — which beats a per-node heap when many pushes share a
    distance (small weights, grids, chains, zero-length roads);
  - otherwise: binary-heap Dijkstra over the C `_heapq` module with heap
    entries packed as single integers `(distance << 13) | node`, stale
    entries skipped, and an early exit once every node is settled.
- Trivial maps skip the work entirely: no roads answers `S 0`, every node a
  hub answers `N 0`.
- Imports are only `os` and the C `_heapq` module, so no Python standard
  library module is recompiled per run in the sandbox.

Rejected after benchmarking: radix heap (Python-level bucket work loses to
the C heap), CSR flat arrays (slower build and relax loops), parallel-edge
collapse outside the matrix path (build cost exceeds the Dijkstra saving),
Dial buckets (dominated by distance buckets), sort-based graph build, and
`eval`/float parsing.

## Verification

- All three public examples (`ex1-brief`, `ex2-edges`, `p1-practice`) match
  the reference outputs exactly.
- Fuzzed against an independent brute-force Dijkstra on 512 random maps
  covering N=1, M=0, all-hubs, self-loops only, zero weights, parallel
  edges, dense small maps, disconnected parts, long weights (>2^32
  distances), S=10, chains, and T=32 files: no mismatches, and repeated
  runs write identical bytes.
- Benchmarked on generated tests mimicking the hidden kinds (chains,
  dense, grids, largest map, zero-length, long roads, sparse); every test
  finishes far inside the 0.75s cap.
