"""32 Road Networks: fastest multi-source Dijkstra in pure Python.

Reads the single case file from $MAKEFUN_INPUT_DIR (fallback /input),
writes answers to $MAKEFUN_OUTPUT_DIR/<id>.out (fallback /output).
Falls back to stdin/stdout only when no input directory exists, so the
listing's sample check also works outside the grader.

Speed choices, all stdlib:
- one bulk parse: list(map(int, data.split())) runs in C;
- adjacency as a list of lists of packed ints (v << 20 | w, w < 2**20),
  so relaxing an edge is two shifts and a mask, no tuple unpacking;
- heap entries packed as one int (distance << 13 | node, node < 8192),
  pushed/popped through the C _heapq module directly, skipping the
  compile cost of the Python heapq wrapper on every run;
- self-loops are dropped while building (they can never improve a
  distance), count and distance-sum accumulate as nodes settle, and
  the search stops as soon as every node has settled.
"""

import os
import sys
from _heapq import heapify, heappop, heappush

INF = 1 << 62


def solve(nums):
    out = []
    append = out.append
    push = heappush
    pop = heappop
    i = 1
    for _ in range(nums[0]):
        n = nums[i]
        m = nums[i + 1]
        s = nums[i + 2]
        i += 3
        hubs = nums[i:i + s]
        i += s
        if m == 0:
            append(f"{s} 0")
            continue
        adj = [[] for _ in range(n)]
        # Strided slices split the flat numbers into u/v/w columns in C;
        # zipping those beats indexing nums[i], nums[i+1], nums[i+2] per
        # road (measured faster on largest/dense/chain/grid/zero/mixed
        # synthetics alike).
        end = i + 3 * m
        for u, v, w in zip(nums[i:end:3], nums[i + 1:end:3], nums[i + 2:end:3]):
            if u != v:
                adj[u].append((v << 20) | w)
        i = end
        dist = [INF] * n
        for h in hubs:
            dist[h] = 0
        heap = hubs
        heapify(heap)
        count = 0
        total = 0
        while heap:
            e = pop(heap)
            u = e & 8191
            d = e >> 13
            if d != dist[u]:
                continue
            count += 1
            total += d
            if count == n:
                break
            for edge in adj[u]:
                v = edge >> 20
                nd = d + (edge & 1048575)
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd << 13) | v)
        append(f"{count} {total}")
    return "\n".join(out) + "\n"


def main():
    indir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        name = os.listdir(indir)[0]
        with open(os.path.join(indir, name), "rb") as f:
            data = f.read()
    except (OSError, IndexError):
        sys.stdout.write(solve(list(map(int, sys.stdin.buffer.read().split()))))
        return
    result = solve(list(map(int, data.split())))
    stem = name[:-3] if name.endswith(".in") else name
    with open(os.path.join(outdir, stem + ".out"), "w") as f:
        f.write(result)


if __name__ == "__main__":
    main()
