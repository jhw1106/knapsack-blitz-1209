# Knapsack Blitz: Fastest Solver

[![make.fun · 0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/jhw1106/knapsack-blitz-1209/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/jhw1106/knapsack-blitz-1209/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver for [make.fun's 0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313): one Python 3.13 program, standard library only, that answers every case in a batch exactly, then wins on least CPU time.

## How it works

`main.py` reads the batch from `/input/<id>.in` and writes one optimal value per case to `/output/<id>.out`. For each case it drops unusable items (heavier than the capacity) and zero-value items, answers immediately when everything usable fits, and otherwise picks the cheapest exact method the case's bounds allow:

- **DP over capacities** when `n × W ≤ 2,000,000` — classic 0/1 DP, inner loop as C-level list comprehensions over slices (`[a if a >= b else b for a, b in zip(...)]`), never a Python per-cell loop.
- **DP over values** when `n × total value ≤ 2,000,000` — minimum weight per achievable value, same slice-comprehension form, answer read off with a C-level scan.
- **Meet in the middle** when `n ≤ 30` — subset lists per half, Pareto-pruned, combined with binary search.
- **Pareto-frontier DP** as a safety net for any case the bounds above do not cover.

Method choice is by estimated cell count, so the large bounded cases (N = 150 with W = 8,000; N = 20,000 with W = 60; N = 500 with values 1–4) each take the fast path.

## Run it

```sh
python3.13 main.py
```

It finds the single `.in` file under `/input` and writes `<id>.out` under `/output`. For local runs, `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` override those directories, or pass an input file path as the first argument.

## Verification

- All 4 public examples pass byte-for-byte against the kit's reference outputs.
- 700 randomized cases checked against brute force (n ≤ 16, incl. huge weights/values up to 10^12/10^9, W up to 10^18) and against an independent textbook DP (n up to 120): 0 mismatches.
- Worst-case shapes from the rules timed locally (Python 3.12): N = 150, W = 8,000 in 0.08 s; N = 20,000, W = 60 in 0.09 s; N = 20,000, W = 4,000 (250 usable) in 0.05 s; N = 500, values 1–4 in 0.06 s; meet-in-the-middle n = 30 in 0.06 s; 20 cases of N = 80–120 in 0.09 s; 1,500 small cases in 0.02 s — each far inside its 1.5–1.6 s cap.
