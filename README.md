# 64-Maze Blitz

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Meledak666/64-maze-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Meledak666/64-maze-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Fastest exact shortest-path solver for batches of grid mazes, in pure
Python 3.13 standard library.

## Architecture

Hybrid, chosen by measurement rather than tuning:

- **Bidirectional bit-parallel BFS** for open mazes: the whole grid is one
  Python big int (newline bytes become wall bits that stop row wrap), and
  each BFS level is four shifts and a few AND/OR operations executed in C.
  Both frontiers expand alternately and meet in the middle.
- **Per-cell level BFS** for corridor mazes, where frontiers stay narrow
  and bit-parallel levels would waste work on the full grid width: a
  `bytearray` seen-map (walls pre-marked by a C-speed `bytes.translate`),
  one flat list as the queue, unrolled neighbour checks.
- Selection: large mazes with wall density above 44% (above 50% at medium
  size) go straight to per-cell BFS; otherwise bit-parallel runs with a
  frontier probe at depth 20 — if both frontiers are still narrow on a
  large maze, it falls back to per-cell BFS.

Parsing is offset-based over the raw input bytes (no token splitting), and
each maze is solved from its raw byte slice.

## Local measurements (Python 3.12, this machine)

- Kit examples ex1/ex2/p1-practice: exact match; p1-practice (40 mazes,
  215 KB) solves in ~8 ms.
- 120x120 open maze: ~1.0 ms. 120x120 snake corridor: ~2.7 ms.
  120x120 perfect maze: ~1.0 ms.
- Fuzzed against a reference BFS on 400 random mazes: 0 mismatches.
