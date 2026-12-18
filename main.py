import sys, os

def solve_one(N, givens, ineqs):
    FULL = (1 << N) - 1
    rows = [0] * N
    cols = [0] * N
    cands = [FULL] * (N * N)
    given = [False] * (N * N)
    for (r, c, v) in givens:
        b = 1 << (v - 1)
        rows[r] |= b
        cols[c] |= b
        cands[r * N + c] = b
        given[r * N + c] = True
    changed = True
    while changed:
        changed = False
        for i in range(N * N):
            if given[i]:
                continue
            r, c = divmod(i, N)
            m = cands[i] & FULL & ~(rows[r] | cols[c])
            if m != cands[i]:
                if m == 0:
                    return None
                cands[i] = m
                changed = True
        for (a, b) in ineqs:
            ca, cb = cands[a], cands[b]
            # a < b: a at most (max possible of b) - 1
            maxb = cb.bit_length()
            na = ca & ((1 << (maxb - 1)) - 1)
            # b > a: b at least (min possible of a) + 1
            mina = (ca & -ca).bit_length()
            nb = cb & (FULL << mina) & FULL
            if na != ca:
                if na == 0:
                    return None
                cands[a] = na
                changed = True
            if nb != cb:
                if nb == 0:
                    return None
                cands[b] = nb
                changed = True
        # fix singles
        for i in range(N * N):
            m = cands[i]
            if given[i] or not m or (m & (m - 1)):
                continue
            r, c = divmod(i, N)
            given[i] = True
            if not (rows[r] & m):
                rows[r] |= m
                changed = True
            if not (cols[c] & m):
                cols[c] |= m
                changed = True
    return search(N, cands, rows, cols, ineqs, FULL, given)

def search(N, cands, rows, cols, ineqs, FULL, given):
    # pick MRV cell
    best = -1
    bestm = 0
    bestn = 99
    for i in range(N * N):
        if given[i]:
            continue
        m = cands[i]
        n = bin(m).count("1")
        if n > 1 and n < bestn:
            bestn = n
            best = i
            bestm = m
            if n == 2:
                break
    if best < 0:
        # verify complete grid
        if 0 in cands:
            return None
        grid = [m.bit_length() for m in cands]
        for (a, b) in ineqs:
            if grid[a] >= grid[b]:
                return None
        seen_r = [0] * N
        seen_c = [0] * N
        for r in range(N):
            for c in range(N):
                b = 1 << (grid[r * N + c] - 1)
                if (seen_r[r] | seen_c[c]) & b:
                    return None
                seen_r[r] |= b
                seen_c[c] |= b
        return cands
    r, c = divmod(best, N)
    m = bestm
    while m:
        b = m & -m
        m ^= b
        nc = cands[:]
        nr = rows[:]
        ncl = cols[:]
        ng = given[:]
        ng[best] = True
        nc[best] = b
        nr[r] |= b
        ncl[c] |= b
        ok = True
        # propagate bounds only (singles/rows already consistent via masks)
        stack = [(a2, b2) for (a2, b2) in ineqs]
        # simple fixpoint loop
        again = True
        while again and ok:
            again = False
            for i in range(N * N):
                if ng[i]:
                    continue
                rr, cc = divmod(i, N)
                mm = nc[i] & FULL & ~(nr[rr] | ncl[cc])
                if mm != nc[i]:
                    if mm == 0:
                        ok = False
                        break
                    nc[i] = mm
                    again = True
            if not ok:
                break
            for (a2, b2) in ineqs:
                ca, cb = nc[a2], nc[b2]
                na = ca & ((1 << (cb.bit_length() - 1)) - 1)
                nb = cb & (FULL << ((ca & -ca).bit_length())) & FULL
                if na != ca:
                    if na == 0:
                        ok = False
                        break
                    nc[a2] = na
                    again = True
                if nb != cb:
                    if nb == 0:
                        ok = False
                        break
                    nc[b2] = nb
                    again = True
            if not ok:
                break
            for i in range(N * N):
                mm = nc[i]
                if ng[i] or not mm or (mm & (mm - 1)):
                    continue
                rr, cc = divmod(i, N)
                ng[i] = True
                nr[rr] |= mm
                ncl[cc] |= mm
        if ok:
            res = search(N, nc, nr, ncl, ineqs, FULL, ng)
            if res is not None:
                return res
    return None

def main():
    src = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    dst = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    ids = [f[:-3] for f in os.listdir(src) if f.endswith(".in")]
    for fid in ids:
        data = open(os.path.join(src, fid + ".in")).read().split()
        pos = 0
        T = int(data[pos]); pos += 1
        out = []
        for _ in range(T):
            N = int(data[pos]); K = int(data[pos + 1]); pos += 2
            givens = []
            for r in range(N):
                for c in range(N):
                    v = int(data[pos]); pos += 1
                    if v:
                        givens.append((r, c, v))
            ineqs = []
            for _ in range(K):
                a = int(data[pos]) * N + int(data[pos + 1])
                b = int(data[pos + 2]) * N + int(data[pos + 3])
                pos += 4
                ineqs.append((a, b))
            sol = solve_one(N, givens, ineqs)
            for r in range(N):
                out.append(" ".join(str((sol[r * N + c].bit_length())) for c in range(N)))
        os.makedirs(dst, exist_ok=True)
        with open(os.path.join(dst, fid + ".out"), "w") as f:
            f.write("\n".join(out) + "\n")

main()
