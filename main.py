"""Futoshiki Blitz solver.

Bitmask candidate domains per cell, inequality value-window bounds from
longest chains, arc propagation on inequality pairs, row/column singleton
and hidden-single propagation, and MRV branching.
"""
import os
import sys

_cache = {}


def _tables(n):
    t = _cache.get(n)
    if t is None:
        peers = []
        for r in range(n):
            for c in range(n):
                p = [r * n + cc for cc in range(n) if cc != c]
                p += [rr * n + c for rr in range(n) if rr != r]
                peers.append(tuple(p))
        units = []
        for r in range(n):
            units.append(tuple(r * n + c for c in range(n)))
        for c in range(n):
            units.append(tuple(r * n + c for r in range(n)))
        t = (tuple(peers), tuple(units))
        _cache[n] = t
    return t


def _propagate(dom, queue, peers, units, adj, full):
    """Propagate constraints in place; return False on contradiction."""
    stack = list(queue)
    inqueue = bytearray(len(dom))
    for cell in stack:
        inqueue[cell] = 1
    while True:
        while stack:
            cell = stack.pop()
            inqueue[cell] = 0
            d = dom[cell]
            if d == 0:
                return False
            if d & (d - 1) == 0:
                for p in peers[cell]:
                    if dom[p] & d:
                        nd = dom[p] & ~d
                        if nd == 0:
                            return False
                        dom[p] = nd
                        if not inqueue[p]:
                            inqueue[p] = 1
                            stack.append(p)
            for other, is_less in adj[cell]:
                if is_less:
                    # cell < other: other must exceed cell's minimum.
                    nd = dom[other] & ~(((d & -d) << 1) - 1)
                else:
                    # cell > other: other must stay below cell's maximum.
                    nd = dom[other] & ((1 << (d.bit_length() - 1)) - 1)
                if nd != dom[other]:
                    if nd == 0:
                        return False
                    dom[other] = nd
                    if not inqueue[other]:
                        inqueue[other] = 1
                        stack.append(other)
        # Hidden singles: a value with one home in a row/column is forced.
        forced = False
        for unit in units:
            once = 0
            twice = 0
            singles = 0
            for cell in unit:
                d = dom[cell]
                twice |= once & d
                once |= d
                if d & (d - 1) == 0:
                    singles |= d
            if once != full:
                return False
            m = once & ~twice & ~singles
            while m:
                bit = m & -m
                m ^= bit
                for cell in unit:
                    if dom[cell] & bit:
                        dom[cell] = bit
                        if not inqueue[cell]:
                            inqueue[cell] = 1
                            stack.append(cell)
                        forced = True
                        break
        if not forced:
            return True


def _search(dom, peers, units, adj, full):
    # MRV: branch on the smallest domain larger than one.
    best = -1
    best_size = 99
    best_mask = 0
    for i, d in enumerate(dom):
        size = d.bit_count()
        if 1 < size < best_size:
            best = i
            best_size = size
            best_mask = d
            if size == 2:
                break
    if best < 0:
        return dom
    m = best_mask
    while m:
        bit = m & -m
        m ^= bit
        trial = dom[:]
        trial[best] = bit
        if _propagate(trial, (best,), peers, units, adj, full):
            solved = _search(trial, peers, units, adj, full)
            if solved is not None:
                return solved
    return None


def solve_puzzle(n, givens, cons):
    peers, units = _tables(n)
    cells = n * n
    full = (1 << n) - 1
    adj = [[] for _ in range(cells)]
    lo = [1] * cells
    hi = [n] * cells
    for a, b in cons:
        adj[a].append((b, True))
        adj[b].append((a, False))
    # Value windows: longest inequality chain below/above each cell.
    for _ in range(cells):
        changed = False
        for a, b in cons:
            if lo[b] < lo[a] + 1:
                lo[b] = lo[a] + 1
                changed = True
            if hi[a] > hi[b] - 1:
                hi[a] = hi[b] - 1
                changed = True
        if not changed:
            break
    dom = []
    for i in range(cells):
        g = givens[i]
        if g:
            dom.append(1 << (g - 1))
        else:
            dom.append(((1 << hi[i]) - 1) & ~((1 << (lo[i] - 1)) - 1))
    adj = [tuple(x) for x in adj]
    seed = [i for i in range(cells)
            if adj[i] or dom[i] & (dom[i] - 1) == 0]
    if not _propagate(dom, seed, peers, units, adj, full):
        return None
    return _search(dom, peers, units, adj, full)


def solve_text(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 1
    out_lines = []
    for _ in range(nums[0]):
        n, k = nums[pos], nums[pos + 1]
        pos += 2
        cells = n * n
        givens = nums[pos:pos + cells]
        pos += cells
        cons = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            cons.append((r1 * n + c1, r2 * n + c2))
        dom = solve_puzzle(n, givens, cons)
        for r in range(n):
            row = dom[r * n:(r + 1) * n]
            out_lines.append(" ".join(str(d.bit_length()) for d in row))
    return "\n".join(out_lines) + "\n"


def main():
    in_dir = sys.argv[1] if len(sys.argv) > 1 else "/input"
    out_dir = sys.argv[2] if len(sys.argv) > 2 else "/output"
    for name in sorted(os.listdir(in_dir)):
        if not name.endswith(".in"):
            continue
        with open(in_dir + "/" + name, "rb") as f:
            text = solve_text(f.read())
        with open(out_dir + "/" + name[:-3] + ".out", "w") as f:
            f.write(text)


if __name__ == "__main__":
    main()
