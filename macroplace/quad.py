REG = 1e-9


def objects_of(fp, net):
    seen = []
    for m, p in net.terms:
        o = p if m is None else m
        if o not in seen:
            seen.append(o)
    return seen


def anchor_pos(fp, o):
    if o in fp.pads:
        return fp.pads[o]
    X, Y, w, h = fp.fixed_box(o)
    return (X + w / 2, Y + h / 2)


def clique_edges(fp):
    edges = []
    for net in fp.nets:
        objs = objects_of(fp, net)
        k = len(objs)
        for i in range(k):
            for j in range(i + 1, k):
                edges.append((objs[i], objs[j], net.weight / (k - 1)))
    return edges


def solve(A, b):
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        piv = M[c][c]
        for r in range(c + 1, n):
            f = M[r][c] / piv
            if f:
                Mr, Mc = M[r], M[c]
                for k in range(c, n + 1):
                    Mr[k] -= f * Mc[k]
    x = [0.0] * n
    for r in range(n - 1, -1, -1):
        s = M[r][n] - sum(M[r][k] * x[k] for k in range(r + 1, n))
        x[r] = s / M[r][r]
    return x


def quadratic_place(fp):
    mov = fp.movable
    idx = {m: i for i, m in enumerate(mov)}
    n = len(mov)
    A = [[0.0] * n for _ in range(n)]
    bx = [0.0] * n
    by = [0.0] * n
    total = 0.0
    for u, v, w in clique_edges(fp):
        total += w
        for a, b in ((u, v), (v, u)):
            if a not in idx:
                continue
            i = idx[a]
            A[i][i] += w
            if b in idx:
                A[i][idx[b]] -= w
            else:
                ax, ay = anchor_pos(fp, b)
                bx[i] += w * ax
                by[i] += w * ay
    eps = REG * (total or 1.0)
    for i in range(n):
        A[i][i] += eps
        bx[i] += eps * fp.W / 2
        by[i] += eps * fp.H / 2
    xs = solve(A, bx)
    ys = solve(A, by)
    return {m: (xs[i], ys[i]) for m, i in idx.items()}


def phi(fp, pos):
    tot = 0.0
    for u, v, w in clique_edges(fp):
        a = pos[u] if u in pos else anchor_pos(fp, u)
        b = pos[v] if v in pos else anchor_pos(fp, v)
        tot += w * ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2)
    return tot


def fmt(v):
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def format_points(pos):
    return "\n".join(f"{m} {fmt(x)} {fmt(y)}" for m, (x, y) in sorted(pos.items()))


def read_points(path):
    from .floorplan import tokens
    return {t[0]: (float(t[1]), float(t[2])) for t in tokens(path)}
