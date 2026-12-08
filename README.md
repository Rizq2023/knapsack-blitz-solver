# Knapsack Blitz Solver

[![bounty](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/RizQ2023/knapsack-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/RizQ2023/knapsack-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver in one Python file. For each case it picks
whichever exact method is cheapest for that case's shape — capacity DP,
value DP, meet-in-the-middle, the all-items-fit sum, or a Pareto-frontier
DP — so huge capacities and huge values never force a huge table.

It reads the batch from the file in `/input` and writes one optimum per
line to the matching file in `/output`, as the bounty rules require.
Standard library only, no network.

Run it with:

```sh
python3 main.py
```
