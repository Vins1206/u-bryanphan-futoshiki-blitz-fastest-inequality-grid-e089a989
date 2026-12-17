import os
import sys

# Futoshiki solver: bitmask domains, MRV branching, propagation of
# row/column singletons, hidden singles, and inequality bounds
# (a < b forces b above min(a) and a below max(b), transitively
# through empty cells as domains shrink).

_TOPO = {}


def _topology(n):
    t = _TOPO.get(n)
    if t is None:
        m = n * n
        peers = []
        for i in range(m):
            r, c = divmod(i, n)
            ps = [r * n + cc for cc in range(n) if cc != c]
            ps += [rr * n + c for rr in range(n) if rr != r]
            peers.append(ps)
        units = []
        for r in range(n):
            units.append([r * n + c for c in range(n)])
        for c in range(n):
            units.append([r * n + c for r in range(n)])
        cell_units = [(i // n, n + i % n) for i in range(m)]
        t = (peers, units, cell_units, (1 << n) - 1)
        _TOPO[n] = t
    return t


def solve_puzzle(n, grid, ineq):
    peers, units, cell_units, full = _topology(n)
    m = n * n
    gt = [[] for _ in range(m)]  # gt[a]: cells that must exceed a
    lt = [[] for _ in range(m)]  # lt[a]: cells that must be below a
    degree = [0] * m
    for a, b in ineq:
        gt[a].append(b)
        lt[b].append(a)
        degree[a] += 1
        degree[b] += 1
    dom0 = [full] * m
    for i, v in enumerate(grid):
        if v:
            dom0[i] = 1 << (v - 1)

    def propagate(dom, stack):
        inq = bytearray(m)
        dflag = bytearray(2 * n)
        dirty = []
        for i in stack:
            inq[i] = 1
            for u in cell_units[i]:
                if not dflag[u]:
                    dflag[u] = 1
                    dirty.append(u)
        while True:
            while stack:
                i = stack.pop()
                inq[i] = 0
                d = dom[i]
                if not d:
                    return False
                if d & (d - 1) == 0:
                    nd_bit = ~d
                    for p in peers[i]:
                        pd = dom[p]
                        if pd & d:
                            pd &= nd_bit
                            if not pd:
                                return False
                            dom[p] = pd
                            if not inq[p]:
                                inq[p] = 1
                                stack.append(p)
                            for u in cell_units[p]:
                                if not dflag[u]:
                                    dflag[u] = 1
                                    dirty.append(u)
                # inequality bounds from i's current min/max
                lo = (d & -d).bit_length()  # min value
                hi = d.bit_length()  # max value
                if gt[i]:
                    allowed = full ^ ((1 << lo) - 1)  # values > lo
                    for b in gt[i]:
                        bd = dom[b]
                        nb = bd & allowed
                        if nb != bd:
                            if not nb:
                                return False
                            dom[b] = nb
                            if not inq[b]:
                                inq[b] = 1
                                stack.append(b)
                            for u in cell_units[b]:
                                if not dflag[u]:
                                    dflag[u] = 1
                                    dirty.append(u)
                if lt[i]:
                    allowed = (1 << (hi - 1)) - 1  # values < hi
                    for a in lt[i]:
                        ad = dom[a]
                        na = ad & allowed
                        if na != ad:
                            if not na:
                                return False
                            dom[a] = na
                            if not inq[a]:
                                inq[a] = 1
                                stack.append(a)
                            for u in cell_units[a]:
                                if not dflag[u]:
                                    dflag[u] = 1
                                    dirty.append(u)
            if not dirty:
                return True
            u = dirty.pop()
            dflag[u] = 0
            unit = units[u]
            seen = 0
            twice = 0
            for i in unit:
                d = dom[i]
                twice |= seen & d
                seen |= d
            if seen != full:
                return False
            uniq = seen & ~twice
            if uniq:
                for i in unit:
                    d = dom[i]
                    hit = d & uniq
                    if hit and d != hit:
                        dom[i] = hit
                        if not inq[i]:
                            inq[i] = 1
                            stack.append(i)
                        for uu in cell_units[i]:
                            if not dflag[uu]:
                                dflag[uu] = 1
                                dirty.append(uu)

    def search(dom, stack):
        if not propagate(dom, stack):
            return None
        # MRV: smallest domain > 1, tie-break by inequality degree
        best = -1
        best_cnt = 99
        best_deg = -1
        for i in range(m):
            d = dom[i]
            if d & (d - 1):
                cnt = d.bit_count()
                if cnt < best_cnt or (cnt == best_cnt and degree[i] > best_deg):
                    best = i
                    best_cnt = cnt
                    best_deg = degree[i]
                    if cnt == 2 and best_deg >= 4:
                        pass
        if best < 0:
            return dom
        d = dom[best]
        while d:
            # Descending value order: measurably fewer backtracks on the
            # practice batch and on generated minimal 8x8 puzzles.
            bit = 1 << (d.bit_length() - 1)
            d ^= bit
            child = dom[:]
            child[best] = bit
            r = search(child, [best])
            if r is not None:
                return r
        return None

    sol = search(dom0, list(range(m)))
    return [d.bit_length() for d in sol]


def solve_batch(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    t = nums[0]
    pos = 1
    out = []
    for _ in range(t):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        m = n * n
        grid = nums[pos:pos + m]
        pos += m
        ineq = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos], nums[pos + 1], nums[pos + 2], nums[pos + 3]
            pos += 4
            ineq.append((r1 * n + c1, r2 * n + c2))
        vals = solve_puzzle(n, grid, ineq)
        for r in range(n):
            out.append(" ".join(map(str, vals[r * n:(r + 1) * n])))
    return ("\n".join(out) + "\n").encode()


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    ins = [x for x in names if x.endswith(".in")]
    if ins:
        os.makedirs("/output", exist_ok=True)
        for name in ins:
            with open("/input/" + name, "rb") as f:
                data = f.read()
            result = solve_batch(data)
            with open("/output/" + name[:-3] + ".out", "wb") as f:
                f.write(result)
    else:
        data = sys.stdin.buffer.read()
        if data:
            sys.stdout.buffer.write(solve_batch(data))


if __name__ == "__main__":
    main()
