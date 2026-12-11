# 0/1 Knapsack Blitz — Fastest Exact Solver

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/msgoone/knapsack-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/msgoone/knapsack-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

A Python 3.13 (standard library only) entry for make.fun's
**0/1 Knapsack Blitz: Fastest Solver Wins** bounty ($2). It reads the
batch in `/input/<id>.in` and writes one exact answer per case to
`/output/<id>.out`.

## Method selection

Every case meets at least one of the four bounds, so the solver picks
per case whichever exact method that shape makes cheapest:

- **All fit** — if the usable items' total weight is at most `W`, the
  answer is their total value: two C-level `sum()` calls, no DP.
- **Sparse Pareto frontier** — for `n ≤ 34`, and for capacity-shaped
  cases up to 400k DP cells, it keeps only non-dominated
  `(weight, -value)` pairs, merged with a built-in sort each item.
  A size guard (3,000 pairs) and a work budget abort to a guaranteed
  method if the frontier explodes (e.g. value proportional to weight),
  so worst-case cost stays bounded by the case's own bound.
- **Meet in the middle** — the fallback for small `n` with a huge
  frontier: enumerate both halves, Pareto-prune one, bisect the other.
- **Capacity DP** — `dp[c]` = best value within capacity `c`, updated
  one item at a time as a single slice list comprehension
  (`[a if a >= (t := b + v) else t for a, b in zip(...)]`), items in
  ascending weight order. When items far outnumber capacity
  (`n > 8·W`), each weight group first keeps only its `W // w` best
  values — more than that can never be taken.
- **Value DP** — `dp[v]` = minimum weight achieving value `v`, weights
  clamped to `W + 1`, items in ascending value order, same slice trick.

Parsing is one `map(int, data.split())`; per case, weights and values
are strided slices, so all-fit detection and filtering run at C speed.

## Verification

- All 4 public examples (`ex1-brief`, `ex2-brief`, `ex3-edges`,
  `p1-practice`) match the reference outputs exactly.
- 600 random small cases (including `W = 0`, zero values, huge `W`)
  match brute-force enumeration.
- 300 random medium cases across all four bound shapes match an
  independent unbounded-frontier computation.
- A synthetic suite mirroring the 10 hidden tests (1,500 small cases;
  3×15,000 all-fit; `N=20,000, W=4,000` with 250 usable; 40 mixed;
  meet-in-the-middle `n=26/28/30` including value ≈ weight/1000;
  `N=150, W=8,000`, value = weight+800; `N=20,000, W=60`; 20
  practice-shaped cases; 2× `N=500` values 1–4) runs in **~0.78 s
  total** locally including interpreter start per file, worst single
  file **111 ms** against its 1.6 s cap, deterministic across runs.
