# u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142

![make.fun](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)
![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/mbahjito087-stack/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/rank.svg)
![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/mbahjito087-stack/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/reward.svg)

Entry for the make.fun bounty **64-Maze Blitz: Fastest Python Solver Wins**:
[bounty](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme) ·
[leaderboard](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme)

## What it does

`main.py` reads a batch of up to 64 grid mazes (each up to 120×120) and
writes, per maze, the minimum number of 4-directional steps from `S` to
`E`, or `-1` when the exit is unreachable. It supports both interfaces:
batch files (`/input/<id>.in` → `/output/<id>.out`) and stream mode
(stdin → stdout, as in the public sample).

## How it is fast

- **Bidirectional BFS** — one frontier grows from `S`, the other from
  `E`, always expanding the smaller frontier one whole level at a time.
  On maze-like grids the searches meet after visiting a small fraction
  of the cells a one-way BFS touches; level-synchronous expansion makes
  the first contact between the two sides the exact shortest length.
- **Wall border padding** — each maze is embedded in a one-cell `#`
  border in a flat `bytes` grid, so the inner loop needs no row/column
  bounds checks.
- **Two search flavours, picked per maze** — dense corridor mazes use
  plain distance lists (zero setup, tiny frontiers), while sparser grids
  pre-mark walls inside the distance lists with `bytes.translate()`,
  removing a comparison from every neighbour check. Wall density plus
  two sample rows choose the flavour.
- **C-speed parsing** — the whole batch is tokenised once with
  `bytes.split()`.

## Benchmark

Local CPU time for a full batch of 64 mazes at the maximum 120×120 size
(best of 5 runs; limit is 0.75 s):

| Maze style | Time per batch |
|---|---|
| Open grid (worst case) | ~309 ms |
| Random walls, 20% | ~206 ms |
| Random walls, 30% | ~116 ms |
| Serpentine corridors | ~197 ms |
| Perfect (generated) maze | ~12 ms |

Correctness was fuzz-checked against a naive reference BFS on 6,000
random mazes (sizes 2–30, wall densities 0–60%) with zero mismatches,
and the public sample produces `8` / `-1` as expected.

## Run

```bash
python3 main.py < sample.txt
```

With `/input/*.in` present, it instead writes `/output/*.out` for each
input file.

---

Built for [make.fun](https://make.fun/r/2behakk4) (ref=2behakk4).
