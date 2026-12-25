#!/usr/bin/env python3
"""Exact minimum set cover, least CPU.

Reads a batch: T, then per case 'U M' and M lines 'k e1..ek'.
Writes the minimum number of subsets covering {0..U-1}, or -1,
one per line. On the grader the batch is the single file in
/input/<id>.in and the answer goes to /output/<id>.out; with no
/input file it reads stdin and writes stdout (the public sample).

Method: bitmask sets; drop duplicates and dominated sets (a subset
of another never helps a minimum cover); greedy cover for an upper
bound; then iterative deepening from a counting lower bound with
branching on the uncovered element covered by the fewest sets
(MRV), trying its sets largest-coverage first, pruning by
ceil(uncovered / best single gain) and memoising failed masks.
"""
import os
import sys
sys.setrecursionlimit(10000)


def solve_one(U, masks):
    full = (1 << U) - 1
    masks = [m for m in set(masks) if m]
    union = 0
    for m in masks:
        union |= m
    if union != full:
        return -1
    # Drop dominated sets: keep maximal masks only.
    masks.sort(key=int.bit_count, reverse=True)
    keep = []
    for m in masks:
        for k in keep:
            if m & ~k == 0:
                break
        else:
            keep.append(m)
    masks = keep
    if full in masks:
        return 1
    # Greedy upper bound.
    uncovered, ub = full, 0
    while uncovered:
        best = max(masks, key=lambda m: (m & uncovered).bit_count())
        uncovered &= ~best
        ub += 1
    # Element -> covering set indices.
    coverers = [[] for _ in range(U)]
    for i, m in enumerate(masks):
        mm = m
        while mm:
            b = mm & -mm
            coverers[b.bit_length() - 1].append(i)
            mm ^= b
    max_gain = max(m.bit_count() for m in masks)
    # conflict[e]: elements some set covers together with e. A set of
    # pairwise non-conflicting uncovered elements needs one subset
    # each, so a greedy maximal packing is a lower bound.
    conflict = [0] * U
    for e in range(U):
        c = 0
        for i in coverers[e]:
            c |= masks[i]
        conflict[e] = c
    failed = {}

    def packing_lb(uncovered, left):
        lb, rest = 0, uncovered
        while rest:
            if lb >= left:
                return lb
            b = rest & -rest
            lb += 1
            rest &= ~conflict[b.bit_length() - 1]
        return lb

    def dfs(uncovered, left):
        if not uncovered:
            return True
        if left == 0:
            return False
        cnt = uncovered.bit_count()
        if cnt > left * max_gain:
            return False
        if packing_lb(uncovered, left + 1) > left:
            return False
        seen = failed.get(uncovered, -1)
        if seen >= left:
            return False
        # MRV: uncovered element with fewest covering sets.
        best_opts = None
        mm = uncovered
        while mm:
            b = mm & -mm
            opts = coverers[b.bit_length() - 1]
            if best_opts is None or len(opts) < len(best_opts):
                best_opts = opts
                if len(opts) <= 2:
                    break
            mm ^= b
        ordered = sorted(best_opts, key=lambda i: -(masks[i] & uncovered).bit_count())
        for i in ordered:
            if dfs(uncovered & ~masks[i], left - 1):
                return True
        if failed.get(uncovered, -1) < left:
            failed[uncovered] = left
        return False

    lb = max(-(-U // max_gain), packing_lb(full, ub))
    for k in range(lb, ub):
        failed.clear()
        if dfs(full, k):
            return k
    return ub


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos, out = 1, []
    for _ in range(nums[0]):
        U, M = nums[pos], nums[pos + 1]
        pos += 2
        masks = []
        for _ in range(M):
            k = nums[pos]
            pos += 1
            m = 0
            for e in nums[pos:pos + k]:
                m |= 1 << e
            pos += k
            masks.append(m)
        out.append(str(solve_one(U, masks)))
    return "\n".join(out) + "\n"


def main():
    inp = "/input"
    if os.path.isdir(inp):
        names = [n for n in os.listdir(inp) if n.endswith(".in")]
        if names:
            name = names[0]
            with open(os.path.join(inp, name), "rb") as f:
                data = f.read().decode()
            os.makedirs("/output", exist_ok=True)
            with open(os.path.join("/output", name[:-3] + ".out"), "w") as f:
                f.write(solve(data))
            return
    sys.stdout.write(solve(sys.stdin.read()))


if __name__ == "__main__":
    main()
