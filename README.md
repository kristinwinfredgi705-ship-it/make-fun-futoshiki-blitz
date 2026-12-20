# make-fun-futoshiki-blitz

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/kristinwinfredgi705-ship-it/make-fun-futoshiki-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/kristinwinfredgi705-ship-it/make-fun-futoshiki-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Repository: kristinwinfredgi705-ship-it/make-fun-futoshiki-blitz

A fast Python solver for batches of Futoshiki puzzles: Latin-square grids
(N = 4..8) with inequality clues. Each cell keeps a bitmask of candidate
values. Inequality-chain lengths bound every cell before search starts
(a cell with d clues chained below it is at least d + 1), then a work
queue propagates singleton elimination across rows and columns and
inequality bounds through empty cells — skipping cells whose min/max
have not moved and rescanning only rows and columns a change touched
for hidden singles and naked pairs. Per-size peer/line/mask tables are cached across
the batch, duplicate clues are dropped, and search branches on the
cell with the fewest candidates left, breaking ties toward the most
inequality clues. One malformed or unsolvable puzzle never sinks the
rest of the batch.

## Run it

In grading, the program reads the batch from `/input/<id>.in` and writes
the solved grids to `/output/<id>.out`:

```sh
python3 main.py
```

Run by hand, it also reads standard input and writes standard output:

```sh
python3 main.py < sample.txt
```

Input: line 1 is `T` (1..32). Each puzzle starts with `N K`, followed by
N lines of N integers (0 for empty), then K lines `r1 c1 r2 c2` meaning
`grid[r1][c1] < grid[r2][c2]`. Output is each solved grid as N lines of
space-separated integers, in input order.

---

Entered on [make.fun](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989).
