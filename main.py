#!/usr/bin/env python3
"""Exact set cover benchmark entry (Python, stdlib only).

Batch in, one integer per instance out: fewest subsets covering
{0..U-1}, or -1 if impossible (U <= 40, M <= 64, T <= 64).

Approach: iterative deepening on the answer. A greedy cover caps
the optimum from above and a packing bound floors it; for each
candidate k in between, a depth-limited exact search either finds
a k-cover or proves none exists. The search branches on the
uncovered element covered by the fewest subsets, tries larger
gains first, and prunes with the packing bound (uncovered
elements no single subset can pair up) plus a gain ceiling.

Grader IO: the only /input/<id>.in -> /output/<id>.out. A file
argument or stdin answers on stdout for local checks.
"""

import os
import sys

sys.setrecursionlimit(10000)


def prepare(universe, masks):
    """Return (full, useful masks) or None when uncoverable."""
    full = (1 << universe) - 1
    uniq = {m & full for m in masks if m & full}
    union = 0
    for m in uniq:
        union |= m
    if union != full:
        return None
    # Keep only maximal sets: a subset of another is never better.
    ordered = sorted(uniq, key=lambda m: m.bit_count(), reverse=True)
    maximal = []
    for m in ordered:
        if all(m | big != big for big in maximal):
            maximal.append(m)
    return full, maximal


def greedy_count(full, masks):
    """Best of two deterministic greedy passes (gain, then density)."""
    best = None
    for key in (lambda m, left: (m & left).bit_count(),
                lambda m, left: (m & left).bit_count() / m.bit_count()):
        left, used = full, 0
        while left:
            pick = max(masks, key=lambda m: key(m, left))
            left &= ~pick
            used += 1
        best = used if best is None else min(best, used)
    return best


def min_cover(universe, raw_masks):
    if universe == 0:
        return 0
    prepared = prepare(universe, raw_masks)
    if prepared is None:
        return -1
    full, masks = prepared
    if full in masks:
        return 1
    by_element = [[] for _ in range(universe)]
    together = [0] * universe
    for m in masks:
        rest = m
        while rest:
            bit = rest & -rest
            e = bit.bit_length() - 1
            by_element[e].append(m)
            together[e] |= m
            rest ^= bit

    def packing(left):
        count = 0
        while left:
            bit = left & -left
            count += 1
            left &= ~together[bit.bit_length() - 1]
        return count

    def can(left, budget, memo):
        if not left:
            return True
        if budget == 0:
            return False
        if packing(left) > budget:
            return False
        widest = max((m & left).bit_count() for m in masks)
        if -(-left.bit_count() // widest) > budget:
            return False
        if memo.get(left, -1) >= budget:
            return False
        memo[left] = budget
        # Element with the fewest covering subsets branches least.
        options, rest = None, left
        while rest:
            bit = rest & -rest
            opts = by_element[bit.bit_length() - 1]
            if options is None or len(opts) < len(options):
                options = opts
                if len(opts) == 1:
                    break
            rest ^= bit
        for m in sorted(options, key=lambda s: -(s & left).bit_count()):
            if can(left & ~m, budget - 1, memo):
                return True
        return False

    upper = greedy_count(full, masks)
    for k in range(max(1, packing(full)), upper):
        if can(full, k, {}):
            return k
    return upper


def run_batch(data):
    values = [int(tok) for tok in data.split()]
    if not values:
        return ""
    cursor, answers = 1, []
    for _ in range(values[0]):
        universe, total = values[cursor], values[cursor + 1]
        cursor += 2
        masks = []
        for _ in range(total):
            size = values[cursor]
            cursor += 1
            mask = 0
            for element in values[cursor:cursor + size]:
                mask |= 1 << element
            cursor += size
            masks.append(mask)
        answers.append(str(min_cover(universe, masks)))
    return "\n".join(answers) + "\n"


def main():
    if len(sys.argv) > 1:
        with open(sys.argv[1], "rb") as fh:
            sys.stdout.write(run_batch(fh.read()))
        return 0
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    found = []
    if os.path.isdir(in_dir):
        found = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
    if found:
        with open(os.path.join(in_dir, found[0]), "rb") as fh:
            answer = run_batch(fh.read())
        out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
        os.makedirs(out_dir, exist_ok=True)
        target = os.path.join(out_dir, found[0][:-3] + ".out")
        with open(target, "w", encoding="utf-8") as fh:
            fh.write(answer)
        return 0
    sys.stdout.write(run_batch(sys.stdin.buffer.read()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
