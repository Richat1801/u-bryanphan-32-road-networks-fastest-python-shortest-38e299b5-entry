# Packed-Heap Multi-Source Dijkstra

[![make.fun · u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/Richat1801/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5-entry/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/Richat1801/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5-entry/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Entry for the [32 Road Networks: Fastest Python Shortest Paths](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
bounty on make.fun: for each of up to 32 weighted directed maps
(N ≤ 5,000, M ≤ 25,000, 1–10 hubs, weights 0–10⁶), output the count of
nodes reachable from any hub and the sum of their shortest distances —
least CPU time wins, 0.75 s cap per test.

## Approach

One multi-source Dijkstra per map, tuned for CPython overhead:

- **Channel:** reads the single case in `/input/<id>.in`, writes
  `/output/<id>.out` (honouring `MAKEFUN_INPUT_DIR`/`MAKEFUN_OUTPUT_DIR`);
  stdin/stdout only as a fallback outside the grader.
- **Parse:** one bulk `list(map(int, data.split()))` over the whole input.
- **Build:** strided slices split the flat numbers into u/v/w columns in C
  and `zip` walks them — measured faster than per-road indexing on
  largest/dense/chain/grid/zero-weight/mixed synthetics alike.
  Adjacency is a list of lists of packed ints (`v << 20 | w`), so
  relaxing an edge is two shifts and a mask, no tuple unpacking.
  Self-loops are dropped while building; they can never improve a distance.
- **Search:** heap entries packed as one int (`distance << 13 | node`)
  through the C `_heapq` module directly, skipping the compile cost of
  the Python `heapq` wrapper on every run. Stale entries are skipped by
  comparing against the distance array; count and distance-sum accumulate
  as nodes settle, and the search stops once every node has settled.
- **Exactness:** plain Python integers throughout (sums pass 10¹³),
  zero-weight and parallel roads kept, unreachable nodes excluded,
  hubs counted at distance 0.

## Validation

- All 3 public examples byte-exact vs the kit's reference outputs
  (brief sample, 9-map edge cases, 20-map practice test).
- 63 random maps (zero/parallel/self-loop roads, M = 0, all-hubs,
  unreachable parts, weights to 10⁶) match a Bellman-Ford reference.
- Timing on this box (Python 3.12, interpreter start included): two
  largest-size maps (5,000 nodes / 25,000 roads / 10 hubs each) ≈ 0.095 s
  wall; an 80,000-road mix ≈ 0.12 s — well inside the 0.75 s cap.
