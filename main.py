#!/usr/bin/env python3
"""Exact set cover benchmark entry (Python, stdlib only).

Batch in, one integer per instance out: fewest subsets covering
{0..U-1}, or -1 if impossible (U <= 40, M <= 64, T <= 64).

Approach: branch and bound. A greedy cover caps the optimum from
above; the search branches on the uncovered element covered by
the fewest subsets, tries larger gains first, drops dominated
options, and prunes with a packing bound (uncovered elements no
single subset can pair up), a gain ceiling, and a visited map.
Implied elements (covered by every subset covering another) are
removed up front.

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
    ordered = sorted(uniq, key=lambda m: (-m.bit_count(), m))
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
    # Drop implied elements: if every subset covering e2 also covers
    # e1, covering e2 covers e1, so e1 needs no branch of its own.
    cover = [0] * universe
    for i, m in enumerate(masks):
        rest = m
        while rest:
            bit = rest & -rest
            cover[bit.bit_length() - 1] |= 1 << i
            rest ^= bit
    keep = full
    for e1 in range(universe):
        for e2 in range(universe):
            if (e1 != e2 and keep >> e2 & 1
                    and cover[e1] | cover[e2] == cover[e1]):
                keep &= ~(1 << e1)
                break
    if keep != full:
        masks = sorted({m & keep for m in masks if m & keep},
                       key=lambda m: (-m.bit_count(), m))
        maximal = []
        for m in masks:
            if all(m | big != big for big in maximal):
                maximal.append(m)
        masks, full = maximal, keep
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
    for opts in by_element:
        opts.sort(key=lambda m: (-m.bit_count(), m))
    widest = max(m.bit_count() for m in masks)

    def packing(left):
        # Two greedy maximal packings; take the stronger bound.
        best = 0
        for reverse in (False, True):
            rest, count = left, 0
            while rest:
                if reverse:
                    e = rest.bit_length() - 1
                else:
                    e = (rest & -rest).bit_length() - 1
                count += 1
                rest &= ~together[e]
            if count > best:
                best = count
        return best

    best = [greedy_count(full, masks)]
    memo = {}

    def search(left, used):
        if not left:
            if used < best[0]:
                best[0] = used
            return
        budget = best[0] - used - 1
        if budget < 0:
            return
        if memo.get(left, 99) <= used:
            return
        if packing(left) > budget:
            memo[left] = used
            return
        need = left.bit_count()
        if need > budget * widest:
            memo[left] = used
            return
        if need > (budget - 1) * widest and budget > 0:
            gains = sorted([(m & left).bit_count() for m in masks],
                           reverse=True)
            if sum(gains[:budget]) < need:
                memo[left] = used
                return
        memo[left] = used
        options, rest = None, left
        while rest:
            bit = rest & -rest
            opts = by_element[bit.bit_length() - 1]
            if options is None or len(opts) < len(options):
                options = opts
                if len(opts) == 1:
                    break
            rest ^= bit
        gains = []
        seen = set()
        for m in options:
            g = m & left
            if g not in seen:
                seen.add(g)
                gains.append(g)
        gains.sort(key=int.bit_count, reverse=True)
        maximal = []
        for g in gains:
            if all(g | big != big for big in maximal):
                maximal.append(g)
        for g in maximal:
            search(left & ~g, used + 1)

    search(full, 0)
    return best[0]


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
