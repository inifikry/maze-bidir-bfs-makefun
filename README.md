[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![make.fun · rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/inifikry/maze-bidir-bfs-makefun/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![make.fun · reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/inifikry/maze-bidir-bfs-makefun/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

# Fastest Python 3.13 Maze Shortest-Path Solver

Reads the single `<id>.in` file from `MAKEFUN_INPUT_DIR` (fallback
`/input`), solves every maze in it, and writes one answer line per maze
to `<id>.out` in `MAKEFUN_OUTPUT_DIR` (fallback `/output`).

## Approach

Each maze is solved with a bidirectional breadth-first search that
expands one whole level at a time, always expanding the smaller
frontier. When an expansion first touches a cell visited from the other
end, that cell must lie exactly on the other side's current frontier
level, so the answer is the sum of the two level numbers and the search
stops immediately, with no distance array.

Two engines share that idea:

- **Cell search** over a padded byte grid. Row separators and padding
  rows become walls, so moves can never wrap around an edge. Bytes mark
  open cells, walls, and cells visited from each end, so each neighbour
  check is a single byte lookup. This handles corridors, perfect
  mazes, enclosed regions, and unreachable exits well because the
  smaller frontier dies or meets quickly.
- **Bitset search** for large, fairly open mazes: the whole grid is one
  Python integer, one bit per cell, and a level expansion is a few
  shifts and masks evaluated in C. It runs only when the maze is large,
  the wall share is moderate, the Manhattan distance is sizeable, and
  the maze has no wall-heavy rows or columns (the sign of serpentine
  corridors), and only up to a level budget slightly above the
  Manhattan distance; past that budget it abandons the bitset and falls
  back to the cell search, so long corridors never pay much of the
  bitset's per-level cost.

Shortcuts: adjacent S and E answer 1, and a maze with no walls answers
the Manhattan distance directly.

Python 3.13 standard library only, single file `main.py`.
