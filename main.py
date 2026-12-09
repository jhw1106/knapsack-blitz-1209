"""0/1 Knapsack Blitz: exact solver, Python 3.13, standard library only.

Reads one batch file from /input/<id>.in, writes one answer per case to
/output/<id>.out. Input format: T, then per case N W, then N lines of
weight value. Every case meets at least one of four bounds (rules):
  (1) n*W <= 2,000,000        -> DP over capacities
  (2) n*total_value <= 2M     -> DP over values (min weight per value)
  (3) n <= 30                 -> meet in the middle
  (4) total weight <= W       -> every usable item fits
The cheapest applicable method is chosen per case. A Pareto-frontier
method is kept as a safety net for any case the four bounds do not cover.
All DP inner loops run as C-level map/list operations over slices, never
as Python-level per-cell loops, so the largest bounded cases stay fast.
"""

import os
import sys
from bisect import bisect_right

CAP = 2000000


def dp_capacity(items, W):
    """Max value with capacity W. items: list of (weight, value)."""
    dp = [0] * (W + 1)
    for w, v in items:
        if w > W:
            continue
        # dp[i] = max(dp[i], dp[i-w] + v) for i >= w; the shifted list is
        # materialised before the slice assignment, so dp[i-w] is pre-item.
        sh = [x + v for x in dp[:W + 1 - w]]
        dp[w:] = [a if a >= b else b for a, b in zip(dp[w:], sh)]
    return dp[W]


def dp_value(items, W, total_value):
    """Max value with capacity W, via min weight per achievable value."""
    inf = 1 << 62
    dp = [inf] * (total_value + 1)
    dp[0] = 0
    for w, v in items:
        if v == 0:
            continue
        sh = [x + w for x in dp[:total_value + 1 - v]]
        dp[v:] = [a if a <= b else b for a, b in zip(dp[v:], sh)]
    flags = [d <= W for d in dp]
    return len(flags) - 1 - flags[::-1].index(True)


def _subsets(items, W):
    """All (weight, value) pairs of subsets with weight <= W, Pareto-pruned:
    sorted by weight, values strictly increasing."""
    subs = [(0, 0)]
    for w, v in items:
        subs += [(sw + w, sv + v) for sw, sv in subs if sw + w <= W]
    subs.sort()
    pruned = []
    best = -1
    for sw, sv in subs:
        if sv > best:
            pruned.append((sw, sv))
            best = sv
    return pruned


def meet_in_middle(items, W):
    """Exact meet in the middle for small n."""
    half = len(items) // 2
    left = _subsets(items[:half], W)
    right = _subsets(items[half:], W)
    rweights = [w for w, _ in right]
    rvalues = [v for _, v in right]
    best = 0
    for w1, v1 in left:
        i = bisect_right(rweights, W - w1) - 1
        if i >= 0:
            tot = v1 + rvalues[i]
            if tot > best:
                best = tot
    return best


def pareto(items, W):
    """Exact Pareto-frontier DP; safety net when no bound applies."""
    frontier = [(0, 0)]
    for w, v in items:
        if w > W or v == 0:
            continue
        merged = frontier + [(fw + w, fv + v)
                             for fw, fv in frontier if fw + w <= W]
        merged.sort()
        pruned = []
        best = -1
        for fw, fv in merged:
            if fv > best:
                pruned.append((fw, fv))
                best = fv
        frontier = pruned
    return frontier[-1][1]


def solve_case(items, W):
    """items: list of (weight, value) as read. Returns the optimal value."""
    if W <= 0:
        return 0
    usable = [(w, v) for w, v in items if w <= W and v > 0]
    n = len(usable)
    if n == 0:
        return 0
    total_w = 0
    total_v = 0
    for w, v in usable:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    # Cheapest applicable exact method (cell counts are C-level work).
    inf = float("inf")
    cost_cap = n * W if n * W <= CAP else inf
    cost_val = n * total_v if n * total_v <= CAP else inf
    cost_mitm = (1 << (n // 2)) * 8 if n <= 36 else inf
    best_cost = min(cost_cap, cost_val, cost_mitm)
    if best_cost is inf:
        return pareto(usable, W)
    if best_cost == cost_cap:
        return dp_capacity(usable, W)
    if best_cost == cost_val:
        return dp_value(usable, W, total_v)
    return meet_in_middle(usable, W)


def solve_all(nums):
    """nums: flat ints of the whole batch. Returns list of answers."""
    it = iter(nums)
    t = next(it)
    answers = []
    for _ in range(t):
        n = next(it)
        W = next(it)
        items = [(next(it), next(it)) for _ in range(n)]
        answers.append(solve_case(items, W))
    return answers


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    in_path = None
    in_id = None
    try:
        names = os.listdir(in_dir)
    except OSError:
        names = []
    for name in names:
        if name.endswith(".in"):
            in_path = os.path.join(in_dir, name)
            in_id = name[:-3]
            break
    if in_path is None:
        # Local use: a file path argument, else standard input.
        if len(sys.argv) > 1:
            data = open(sys.argv[1], "rb").read()
            in_id = os.path.splitext(os.path.basename(sys.argv[1]))[0]
        else:
            data = sys.stdin.buffer.read()
            in_id = "stdin"
    else:
        with open(in_path, "rb") as f:
            data = f.read()
    nums = list(map(int, data.split()))
    answers = solve_all(nums) if nums else []
    out = "\n".join(str(a) for a in answers)
    if out:
        out += "\n"
    if in_path is not None:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, in_id + ".out"), "w") as f:
            f.write(out)
    elif len(sys.argv) > 2:
        with open(sys.argv[2], "w") as f:
            f.write(out)
    else:
        sys.stdout.write(out)


if __name__ == "__main__":
    main()
