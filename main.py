"""Exact 0/1 knapsack, fastest method per case.

Reads the batch from the only file in /input and writes one optimum per
line to the matching file in /output (the kit rules replace stdin/stdout).
Falls back to stdin/stdout when /input does not exist, for local runs.

Every case is solved exactly.  The method is picked by estimated cost:
capacity DP, value DP, meet-in-the-middle, the all-items-fit sum, or a
Pareto-frontier DP when none of those is cheap.  No heuristic is used.
"""

from bisect import bisect_right
from os import listdir, makedirs


def capacity_dp(items, cap, total_value=None):
    """Best value for each capacity, updated item by item."""
    if len(items) > 3 * (cap + 1):
        # Many items share a weight when the capacity is small.  For a
        # weight w at most cap//w copies can ever be taken, so keep only
        # that many of the most valuable ones.
        by_weight = {}
        for w, v in items:
            by_weight.setdefault(w, []).append(v)
        items = []
        for w, values in by_weight.items():
            values.sort(reverse=True)
            items.extend((w, v) for v in values[: cap // w])
    # Values below 2**53 are exact in a float, and float addition is
    # faster than big-int addition when values run to 1e9 and beyond.
    if total_value is not None and total_value < 9007199254740992:
        items = [(w, float(v)) for w, v in items]
        dp = [0.0] * (cap + 1)
    else:
        dp = [0] * (cap + 1)
    reachable = 0
    for w, v in items:
        # Only capacities up to the weight seen so far can change.  The
        # newly reachable capacities first inherit the best value so
        # far, so the row stays non-decreasing.
        prev = reachable
        reachable = min(cap, reachable + w)
        if reachable > prev:
            dp[prev + 1 : reachable + 1] = [dp[prev]] * (reachable - prev)
        # zip reads the pre-update row: the left slice is a copy and the
        # new row is fully built before it is stored back.
        dp[w : reachable + 1] = [
            a if a >= b + v else b + v for a, b in zip(dp[w : reachable + 1], dp)
        ]
    return int(dp[reachable])


def value_dp(items, cap, total_value):
    """Least weight reaching each value; answer is the largest value
    whose least weight fits."""
    if len(items) > 3 * (total_value + 1):
        by_value = {}
        for w, v in items:
            by_value.setdefault(v, []).append(w)
        items = []
        for v, weights in by_value.items():
            weights.sort()
            items.extend((w, v) for w in weights[: total_value // v])
    # Weights are exact in a float below 2**53: any table entry at or
    # under the capacity is then an exact integer, and an entry over the
    # capacity can never round back down to it.  Float addition beats
    # big-int addition for the 1e9..1e12 weights this path exists for.
    if cap < 9007199254740992:
        items = [(float(w), v) for w, v in items]
        over = float(cap + 1)
        dp = [over] * (total_value + 1)
        dp[0] = 0.0
    else:
        over = cap + 1
        dp = [over] * (total_value + 1)
        dp[0] = 0
    reachable = 0
    for w, v in items:
        reachable += v
        dp[v : reachable + 1] = [
            a if a <= b + w else b + w for a, b in zip(dp[v : reachable + 1], dp)
        ]
    for v in range(reachable, -1, -1):
        if dp[v] <= cap:
            return v
    return 0


def _subsets(part, cap):
    pairs = [(0, 0)]
    for w, v in part:
        pairs += [(pw + w, pv + v) for pw, pv in pairs if pw + w <= cap]
    return pairs


def _prune(pairs):
    """Drop pairs beaten on both weight and value, sorted by weight."""
    weights = []
    values = []
    best = -1
    for w, v in sorted(pairs):
        if v > best:
            weights.append(w)
            values.append(v)
            best = v
    return weights, values


def meet_in_middle(items, cap):
    half = len(items) // 2
    left_w, left_v = _prune(_subsets(items[:half], cap))
    right_w, right_v = _prune(_subsets(items[half:], cap))
    best = 0
    for w, v in zip(left_w, left_v):
        i = bisect_right(right_w, cap - w) - 1
        if i >= 0 and v + right_v[i] > best:
            best = v + right_v[i]
    return best


def frontier_dp(items, cap):
    """Pareto frontier of (weight, value) pairs no other pair beats."""
    weights = [0]
    values = [0]
    for w, v in items:
        merged_w = []
        merged_v = []
        i = j = 0
        size = len(weights)
        best = -1
        while i < size or j < size:
            if j >= size or (i < size and weights[i] <= weights[j] + w):
                cw, cv = weights[i], values[i]
                i += 1
            else:
                cw, cv = weights[j] + w, values[j] + v
                j += 1
                if cw > cap:
                    continue
            if cv > best:
                if merged_w and merged_w[-1] == cw:
                    merged_v[-1] = cv
                else:
                    merged_w.append(cw)
                    merged_v.append(cv)
                best = cv
        weights, values = merged_w, merged_v
    return values[-1]


def solve(items, cap):
    base = 0
    usable = []
    total_w = 0
    total_v = 0
    for w, v in items:
        if w <= 0:
            if v > 0:
                base += v
                cap -= w
        else:
            usable.append((w, v))
            total_w += w
            total_v += v
    if not usable:
        return base
    if total_w <= cap:
        return base + total_v
    n = len(usable)
    cap_cost = n * (cap + 1)
    val_cost = n * (total_v + 1)
    mitm_cost = (1 << ((n + 1) // 2)) * 6 if n <= 36 else None
    cheapest = min(cap_cost, val_cost)
    if mitm_cost is not None:
        cheapest = min(cheapest, mitm_cost)
    if cheapest > 4_000_000:
        return base + frontier_dp(usable, cap)
    if mitm_cost is not None and mitm_cost <= cap_cost and mitm_cost <= val_cost:
        return base + meet_in_middle(usable, cap)
    if cap_cost <= val_cost:
        return base + capacity_dp(usable, cap, total_v)
    return base + value_dp(usable, cap, total_v)


def run(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 1
    answers = []
    for _ in range(nums[0]):
        n, cap = nums[pos], nums[pos + 1]
        pos += 2
        weights = nums[pos : pos + 2 * n : 2]
        values = nums[pos + 1 : pos + 2 * n : 2]
        pos += 2 * n
        if n == 0:
            answers.append("0")
        elif min(weights) >= 0 and min(values) >= 0 and sum(weights) <= cap:
            # Every usable item fits (a too-heavy item would push the
            # weight sum over the capacity on its own).
            answers.append(str(sum(values)))
        else:
            items = [(w, v) for w, v in zip(weights, values) if v > 0 and w <= cap]
            answers.append(str(solve(items, cap)))
    return "\n".join(answers) + "\n"


def main():
    try:
        names = listdir("/input")
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as fh:
            result = run(fh.read())
        makedirs("/output", exist_ok=True)
        stem = name[:-3] if name.endswith(".in") else name
        with open("/output/" + stem + ".out", "w") as fh:
            fh.write(result)
    else:
        import sys

        sys.stdout.write(run(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
