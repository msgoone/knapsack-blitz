"""0/1 Knapsack Blitz solver.

Reads the single batch file in /input and writes one answer per case to
/output. Each case is solved exactly by whichever method its shape makes
cheapest: a sparse Pareto frontier, a capacity DP, a value DP, or meet
in the middle. Cases where every item fits are answered by a plain sum.
"""

import os


def dp_capacity(pairs, cap):
    """Max value with total weight at most cap; dp[c] is the best value
    using capacity c. Each item updates a slice of dp in one list
    comprehension instead of a Python loop over capacities."""
    dp = [0] * (cap + 1)
    cur = 0  # largest capacity reachable so far
    for w, v in pairs:
        hi = cur + w
        if hi > cap:
            hi = cap
        dp[w:hi + 1] = [a if a >= (t := b + v) else t
                        for a, b in zip(dp[w:hi + 1], dp)]
        cur = hi
    return max(dp)


def dp_value(pairs, total_v, cap):
    """Min weight achieving each total value; weights above cap are
    clamped to cap + 1, which is all the answer needs to distinguish."""
    inf = cap + 1
    dp = [inf] * (total_v + 1)
    dp[0] = 0
    cur = 0  # largest value reachable so far
    for w, v in pairs:
        hi = cur + v
        if hi > total_v:
            hi = total_v
        dp[v:hi + 1] = [a if a <= (t := b + w) else t
                        for a, b in zip(dp[v:hi + 1], dp)]
        cur = hi
    for v in range(total_v, -1, -1):
        if dp[v] <= cap:
            return v
    return 0


def frontier(pairs, cap, guard, budget):
    """Sparse DP over Pareto-optimal (weight, -value) pairs. Very fast
    when the frontier stays small; returns None once it grows past the
    guard or the work budget, so the caller can fall back to a method
    whose cost the case's bound guarantees."""
    front = [(0, 0)]
    work = 0
    for w, v in pairs:
        work += len(front)
        if len(front) > guard or work > budget:
            return None
        shifted = [(x + w, y - v) for x, y in front if x + w <= cap]
        merged = sorted(front + shifted)
        kept = []
        best = 1  # -value must drop below this to be worth keeping
        for x, y in merged:
            if y < best:
                kept.append((x, y))
                best = y
        front = kept
    return -front[-1][1]


def _subsets(part):
    ws = [0]
    vs = [0]
    for w, v in part:
        ws += [x + w for x in ws]
        vs += [x + v for x in vs]
    return ws, vs


def _pareto(ws, vs, cap):
    """Subsets sorted by weight, keeping only those whose value beats
    every lighter subset. Both lists come back ascending."""
    pw = []
    pv = []
    best = -1
    for w, v in sorted(zip(ws, vs)):
        if w > cap:
            break
        if v > best:
            pw.append(w)
            pv.append(v)
            best = v
    return pw, pv


def meet_in_middle(pairs, cap):
    from bisect import bisect_right
    half = len(pairs) // 2
    aw, av = _subsets(pairs[:half])
    bw, bv = _pareto(*_subsets(pairs[half:]), cap)
    ans = 0
    for w, v in zip(aw, av):
        if w <= cap:
            tot = v + bv[bisect_right(bw, cap - w) - 1]
            if tot > ans:
                ans = tot
    return ans


def prune_by_weight(pairs, cap):
    """With far more items than capacity, at most cap // w items of
    weight w can ever be taken, so keep only that many best values."""
    groups = {}
    for w, v in pairs:
        g = groups.get(w)
        if g is None:
            groups[w] = [v]
        else:
            g.append(v)
    kept = []
    for w, g in groups.items():
        k = cap // w
        if k >= len(g):
            kept += [(w, v) for v in g]
        elif k == 1:
            kept.append((w, max(g)))
        else:
            kept += [(w, v) for v in sorted(g)[-k:]]
    return kept


def solve(pairs, cap):
    n = len(pairs)
    sum_w = 0
    sum_v = 0
    for w, v in pairs:
        sum_w += w
        sum_v += v
    if sum_w <= cap:
        return sum_v
    if n <= 34:
        ans = frontier(pairs, cap, 3000, 1 << 62)
        return ans if ans is not None else meet_in_middle(pairs, cap)
    eff_cap = cap if cap < sum_w else sum_w
    cap_cost = n * eff_cap
    val_cost = n * sum_v
    if cap_cost <= val_cost:
        if cap_cost <= 400000:
            ans = frontier(pairs, cap, eff_cap + 1, cap_cost // 4)
            if ans is not None:
                return ans
        if n > 8 * eff_cap:
            pairs = prune_by_weight(pairs, eff_cap)
        elif n > 40:
            pairs.sort()
        return dp_capacity(pairs, eff_cap)
    if n > 40:
        pairs.sort(key=lambda p: p[1])
    return dp_value(pairs, sum_v, cap)


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        a = list(map(int, f.read().split()))
    out = []
    p = 1
    for _ in range(a[0]):
        n = a[p]
        cap = a[p + 1]
        p += 2
        if n == 0 or cap == 0:
            p += 2 * n
            out.append("0")
            continue
        ws = a[p:p + 2 * n:2]
        vs = a[p + 1:p + 2 * n:2]
        p += 2 * n
        if sum(ws) <= cap:
            out.append(str(sum(vs)))
            continue
        pairs = [(w, v) for w, v in zip(ws, vs) if w <= cap and v]
        out.append(str(solve(pairs, cap)) if pairs else "0")
    with open("/output/" + name[:-2] + "out", "w") as f:
        f.write("\n".join(out) + "\n")


main()
