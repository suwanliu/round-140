# round-140

[![make.fun](https://make.fun/badge/u-bryanphan-sokoban-blitz-fewest-push-solver-in-least-10104419.svg)](https://make.fun/bounty/u-bryanphan-sokoban-blitz-fewest-push-solver-in-least-10104419)
[![rank](https://make.fun/badge/u-bryanphan-sokoban-blitz-fewest-push-solver-in-least-10104419/suwanliu/round-140/rank.svg)](https://make.fun/bounty/u-bryanphan-sokoban-blitz-fewest-push-solver-in-least-10104419/leaderboard)
[![reward](https://make.fun/badge/u-bryanphan-sokoban-blitz-fewest-push-solver-in-least-10104419/suwanliu/round-140/reward.svg)](https://make.fun/bounty/u-bryanphan-sokoban-blitz-fewest-push-solver-in-least-10104419)

Finds the minimum number of pushes needed to solve each Sokoban board in a batch. An impossible board returns `-1`.

## Run locally

Use Python 3.13. Put one input file such as `sample.in` in the input directory. The program writes one answer per board to `sample.out`.

```sh
mkdir -p input output
MAKEFUN_INPUT_DIR=input MAKEFUN_OUTPUT_DIR=output python3.13 -P -s main.py
```
