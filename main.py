import os
import sys
sys.setrecursionlimit(10000)


_STRUCT = {}


def _struct(n):
    # Per-size tables shared by every puzzle in the batch: peers (same row
    # or column), the 2n lines, each cell's two line indices, and masks
    # gt[v] = values > v, lt[v] = values < v.
    s = _STRUCT.get(n)
    if s is None:
        full = (1 << n) - 1
        peers = []
        for r in range(n):
            for c in range(n):
                ps = []
                base = r * n
                for k in range(n):
                    if k != c:
                        ps.append(base + k)
                    if k != r:
                        ps.append(k * n + c)
                peers.append(tuple(ps))
        lines = [tuple(r * n + c for c in range(n)) for r in range(n)]
        lines += [tuple(r * n + c for r in range(n)) for c in range(n)]
        cell_lines = tuple((i // n, n + i % n) for i in range(n * n))
        gt = tuple(full & ~((1 << v) - 1) for v in range(n + 2))
        lt = tuple((1 << (v - 1)) - 1 if v else 0 for v in range(n + 2))
        s = (tuple(peers), tuple(lines), cell_lines, gt, lt)
        _STRUCT[n] = s
    return s


def solve_one(n, grid, cons):
    nn = n * n
    full = (1 << n) - 1
    peers, lines, cell_lines, gt, lt = _struct(n)
    dom = [full] * nn
    for i, v in enumerate(grid):
        if 1 <= v <= n:
            dom[i] = 1 << (v - 1)
    # greater[i]: cells that must exceed i ; lesser[i]: cells below i.
    # Duplicate clues are dropped so no edge is propagated twice.
    greater = [[] for _ in range(nn)]
    lesser = [[] for _ in range(nn)]
    for a, b in dict.fromkeys(cons):
        if 0 <= a < nn and 0 <= b < nn:
            greater[a].append(b)
            lesser[b].append(a)
    greater = [tuple(g) for g in greater]
    lesser = [tuple(g) for g in lesser]
    degree = [len(greater[i]) + len(lesser[i]) for i in range(nn)]
    # Inequality-chain bounds: a cell with a chain of d cells below it is
    # at least d + 1, and with u cells above it at most n - u. Longest
    # paths in the clue DAG (skipped if clues ever formed a cycle).
    indeg = [len(lesser[i]) for i in range(nn)]
    topo = [i for i in range(nn) if not indeg[i]]
    down = [0] * nn
    for i in topo:
        for g in greater[i]:
            if down[g] < down[i] + 1:
                down[g] = down[i] + 1
            indeg[g] -= 1
            if not indeg[g]:
                topo.append(g)
    if len(topo) == nn:
        up = [0] * nn
        for i in reversed(topo):
            for a in lesser[i]:
                if up[a] < up[i] + 1:
                    up[a] = up[i] + 1
        for i in range(nn):
            if down[i] or up[i]:
                dom[i] &= gt[down[i]] & lt[n - up[i] + 1]

    def propagate(dom, stack, fired):
        # Returns False on contradiction; dom and fired mutated. fired[i]
        # marks a singleton whose value already left its peers, so search
        # branches never redo that elimination. Only lines touched by a
        # changed cell are rescanned for hidden singles, and a cell whose
        # min/max are unchanged since its last visit skips its inequality
        # edges (the neighbour's own visit covers each edge both ways).
        inq = bytearray(nn)
        dirty = bytearray(2 * n)
        for i in stack:
            inq[i] = 1
            r, c = cell_lines[i]
            dirty[r] = dirty[c] = 1
        seen_lo = [0] * nn
        seen_hi = [0] * nn
        while True:
            while stack:
                i = stack.pop()
                inq[i] = 0
                d = dom[i]
                if d == 0:
                    return False
                if d & (d - 1) == 0 and not fired[i]:
                    fired[i] = 1
                    nd = ~d
                    for p in peers[i]:
                        pd = dom[p]
                        if pd & d:
                            pd &= nd
                            if pd == 0:
                                return False
                            dom[p] = pd
                            r, c = cell_lines[p]
                            dirty[r] = dirty[c] = 1
                            if not inq[p]:
                                inq[p] = 1
                                stack.append(p)
                lo_i = (d & -d).bit_length()  # min value of i
                hi_i = d.bit_length()         # max value of i
                if lo_i == seen_lo[i] and hi_i == seen_hi[i]:
                    continue
                seen_lo[i] = lo_i
                seen_hi[i] = hi_i
                # i < g  =>  g above min(i); i below max(g)
                for g in greater[i]:
                    gd = dom[g]
                    ng = gd & gt[lo_i]
                    if ng != gd:
                        if ng == 0:
                            return False
                        dom[g] = ng
                        r, c = cell_lines[g]
                        dirty[r] = dirty[c] = 1
                        if not inq[g]:
                            inq[g] = 1
                            stack.append(g)
                        gd = ng
                    nd2 = dom[i] & lt[gd.bit_length()]
                    if nd2 != dom[i]:
                        if nd2 == 0:
                            return False
                        dom[i] = nd2
                        r, c = cell_lines[i]
                        dirty[r] = dirty[c] = 1
                        if not inq[i]:
                            inq[i] = 1
                            stack.append(i)
                # a < i  =>  a below max(i); i above min(a)
                for a in lesser[i]:
                    ad = dom[a]
                    na = ad & lt[hi_i]
                    if na != ad:
                        if na == 0:
                            return False
                        dom[a] = na
                        r, c = cell_lines[a]
                        dirty[r] = dirty[c] = 1
                        if not inq[a]:
                            inq[a] = 1
                            stack.append(a)
                        ad = na
                    ni = dom[i] & gt[(ad & -ad).bit_length()]
                    if ni != dom[i]:
                        if ni == 0:
                            return False
                        dom[i] = ni
                        r, c = cell_lines[i]
                        dirty[r] = dirty[c] = 1
                        if not inq[i]:
                            inq[i] = 1
                            stack.append(i)
            # Hidden singles, only in lines a change has touched. An
            # assignment re-dirties its lines, so a value left with no
            # home in a line is caught on the rescan (once != full).
            todo = [j for j in range(2 * n) if dirty[j]]
            if not todo:
                return True
            for j in todo:
                dirty[j] = 0
            for j in todo:
                line = lines[j]
                once = 0
                twice = 0
                pair_seen = []
                pair_dups = []
                pair_mask = 0
                for i in line:
                    d = dom[i]
                    twice |= once & d
                    once |= d
                    if d.bit_count() == 2:
                        if d in pair_seen:
                            if d not in pair_dups:
                                pair_dups.append(d)
                                pair_mask |= d
                        else:
                            pair_seen.append(d)
                if once != full:
                    return False
                # Naked pairs: two cells sharing the same two candidates
                # reserve those values, so no other cell in the line may
                # take them.
                if pair_mask:
                    for i in line:
                        d = dom[i]
                        if d & pair_mask and d not in pair_dups:
                            nd = d & ~pair_mask
                            if nd == 0:
                                return False
                            dom[i] = nd
                            r, c = cell_lines[i]
                            dirty[r] = dirty[c] = 1
                            if not inq[i]:
                                inq[i] = 1
                                stack.append(i)
                singles = once & ~twice
                while singles:
                    bit = singles & -singles
                    singles ^= bit
                    for i in line:
                        if dom[i] & bit:
                            if dom[i] != bit:
                                dom[i] = bit
                                r, c = cell_lines[i]
                                dirty[r] = dirty[c] = 1
                                if not inq[i]:
                                    inq[i] = 1
                                    stack.append(i)
                            break

    def search(dom, fired):
        # Branch on the cell with fewest candidates > 1, breaking ties
        # toward the most inequality clues (the most constrained cell).
        best = -1
        best_cnt = n + 1
        best_deg = -1
        for i, d in enumerate(dom):
            cnt = d.bit_count()
            if 1 < cnt < best_cnt or (cnt == best_cnt and degree[i] > best_deg):
                best_cnt = cnt
                best_deg = degree[i]
                best = i
        if best < 0:
            return dom
        d = dom[best]
        while d:
            bit = d & -d
            d ^= bit
            nd = dom[:]
            nd[best] = bit
            nf = fired[:]
            if propagate(nd, [best], nf):
                res = search(nd, nf)
                if res is not None:
                    return res
        return None

    fired = bytearray(nn)
    if not propagate(dom, list(range(nn)), fired):
        return None
    sol = search(dom, fired)
    if sol is None:
        return None
    return [d.bit_length() for d in sol]


def run(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 0
    t = nums[pos]
    pos += 1
    out_lines = []
    for _ in range(t):
        if pos + 1 >= len(nums):
            break
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        if n <= 0 or pos + n * n + 4 * k > len(nums):
            break
        grid = nums[pos:pos + n * n]
        pos += n * n
        cons = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            cons.append((r1 * n + c1, r2 * n + c2))
        sol = solve_one(n, grid, cons)
        if sol is None:
            # Spec promises a unique solution; never let one bad puzzle
            # sink the rest of the batch.
            sol = grid
        for r in range(n):
            out_lines.append(" ".join(map(str, sol[r * n:(r + 1) * n])))
    return "\n".join(out_lines) + "\n"


def main():
    inp = "/input"
    if os.path.isdir(inp):
        names = [f for f in os.listdir(inp) if f.endswith(".in")]
        if names:
            name = sorted(names)[0]
            with open(os.path.join(inp, name), "rb") as fh:
                data = fh.read()
            result = run(data)
            os.makedirs("/output", exist_ok=True)
            with open(os.path.join("/output", name[:-3] + ".out"), "w") as fh:
                fh.write(result)
            return
    data = sys.stdin.buffer.read()
    sys.stdout.write(run(data))


if __name__ == "__main__":
    main()
