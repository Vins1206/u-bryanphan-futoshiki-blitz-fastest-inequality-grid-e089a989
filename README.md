# Futoshiki Blitz: Fastest Inequality Grid Solver

[![make.fun](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/Vins1206/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/Vins1206/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Fast pure-stdlib Python Futoshiki solver (`main.py`).

In grading it reads each batch from `/input/<id>.in` and writes the solved
grids to `/output/<id>.out`; run by hand with no `/input` files it reads the
batch from stdin and writes to stdout.

Approach: bitmask candidate domains per cell, queue-driven propagation of
row/column singletons and hidden singles, inequality bound propagation
(`a < b` forces `b` above `min(a)` and `a` below `max(b)`, transitively
through empty cells), and MRV branching (smallest domain, inequality-degree
tie-break, descending value order). Only units touched by a changed cell are
rescanned for hidden singles.
