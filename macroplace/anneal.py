import heapq
import math
import os
import random
import time

from .evaluate import hpwl, net_hpwl, check_legal, halo_ok, boxes_overlap
from .pack import pack_floorplan
from . import quad, seed

TIME_BUDGET = float(os.environ.get("MP_TIME", "60"))
RUNS = int(os.environ.get("MP_RUNS", "1"))
PENALTY = 1e3


class Context:

    def __init__(self, fp):
        self.fp = fp
        G = fp.halo
        self.obstacles = [(b, 0) for b in fp.blockages]
        self.obstacles += [(fp.fixed_box(m), G) for m in fp.fixed]
        self.nets = []
        for net in fp.nets:
            fx, fy, mov = [], [], []
            for m, p in net.terms:
                if m is None:
                    x, y = fp.pads[p]
                elif m in fp.fixed:
                    X, Y, o = fp.fixed[m]
                    dx, dy = fp.macros[m].pin_off[o][p]
                    x, y = X + dx, Y + dy
                else:
                    mov.append((m, p))
                    continue
                fx.append(x)
                fy.append(y)
            self.nets.append((net.weight, fx, fy, mov))
        self.nets_of = {m: [] for m in fp.movable}
        for i, (_, _, _, mov) in enumerate(self.nets):
            for m in {mm for mm, _ in mov}:
                self.nets_of[m].append(i)


def axis_terms(ctx, pl):
    fp = ctx.fp
    res = []
    spans = []
    for w, fx, fy, mov in ctx.nets:
        if not mov:
            continue
        lox = loy = float("inf")
        hix = hiy = -float("inf")
        for m, p in mov:
            X, Y, o = pl[m]
            dx, dy = fp.macros[m].pin_off[o][p]
            x, y = X + dx, Y + dy
            if x < lox:
                lox = x
            if x > hix:
                hix = x
            if y < loy:
                loy = y
            if y > hiy:
                hiy = y
        spans.append((w, lox, hix, loy, hiy, fx, fy))
    for axis in (0, 1):
        K, A, B = 0, [], []
        for w, lox, hix, loy, hiy, fx, fy in spans:
            lo, hi, fixed = (lox, hix, fx) if axis == 0 else (loy, hiy, fy)
            if not fixed:
                K += w * (hi - lo)
                continue
            flo, fhi = min(fixed), max(fixed)
            K += w * (fhi - flo)
            A.append((fhi - hi, w))
            B.append((flo - lo, w))
        res.append((K, A, B))
    return res


def eval_sweep(K, A, B, cands):
    A = sorted(A)
    B = sorted(B)
    totW = sum(w for _, w in B)
    totWb = sum(w * b for b, w in B)
    out = []
    ia = ib = 0
    wa = swa = 0
    wb = swb = 0
    for d in cands:
        while ia < len(A) and A[ia][0] < d:
            wa += A[ia][1]
            swa += A[ia][1] * A[ia][0]
            ia += 1
        while ib < len(B) and B[ib][0] <= d:
            wb += B[ib][1]
            swb += B[ib][1] * B[ib][0]
            ib += 1
        f = K + (d * wa - swa) + ((totWb - swb) - d * (totW - wb))
        out.append((f, d))
    return out


def forbidden_rects(ctx, pl):
    rects = []
    if not ctx.obstacles:
        return rects
    for m, (X, Y, o) in pl.items():
        w, h = ctx.fp.macros[m].size(o)
        for (ox, oy, ow, oh), g in ctx.obstacles:
            rects.append((ox - g - w - X, ox + ow + g - X, oy - g - h - Y, oy + oh + g - Y))
    return rects


def best_offset(ctx, pl, bw, bh):
    fp = ctx.fp
    xmax, ymax = fp.W - bw, fp.H - bh
    (Kx, Ax, Bx), (Ky, Ay, By) = axis_terms(ctx, pl)
    rects = forbidden_rects(ctx, pl)
    cx = {0, xmax}
    cy = {0, ymax}
    for v, _ in Ax + Bx:
        cx.add(min(max(v, 0), xmax))
    for v, _ in Ay + By:
        cy.add(min(max(v, 0), ymax))
    for a, b, c, d in rects:
        for v in (a, b):
            if 0 <= v <= xmax:
                cx.add(v)
        for v in (c, d):
            if 0 <= v <= ymax:
                cy.add(v)
    xs = sorted(eval_sweep(Kx, Ax, Bx, sorted(cx)))
    ys = sorted(eval_sweep(Ky, Ay, By, sorted(cy)))
    if not rects:
        return xs[0][0] + ys[0][0], (xs[0][1], ys[0][1])
    heap = [(xs[0][0] + ys[0][0], 0, 0)]
    seen = {(0, 0)}
    tries = 0
    while heap and tries < 3000:
        cost, i, j = heapq.heappop(heap)
        tries += 1
        dx, dy = xs[i][1], ys[j][1]
        if not any(a < dx < b and c < dy < d for a, b, c, d in rects):
            return cost, (dx, dy)
        for ni, nj in ((i + 1, j), (i, j + 1)):
            if ni < len(xs) and nj < len(ys) and (ni, nj) not in seen:
                seen.add((ni, nj))
                heapq.heappush(heap, (xs[ni][0] + ys[nj][0], ni, nj))
    return None, (xs[0][1], ys[0][1])


def clear(box, ob, g):
    return not boxes_overlap(box, ob) if g == 0 else halo_ok(box, ob, g)


def nearest_legal(ctx, w, h, X, Y, placed):
    fp, G = ctx.fp, ctx.fp.halo
    obs = [(b, g) for b, g in ctx.obstacles] + [(b, G) for b in placed]
    cxs = {min(max(X, 0), fp.W - w), 0, fp.W - w}
    cys = {min(max(Y, 0), fp.H - h), 0, fp.H - h}
    for (ox, oy, ow, oh), g in obs:
        cxs.update((ox - g - w, ox + ow + g))
        cys.update((oy - g - h, oy + oh + g))
    cands = sorted((abs(x - X) + abs(y - Y), x, y)
                   for x in cxs if 0 <= x <= fp.W - w
                   for y in cys if 0 <= y <= fp.H - h)
    for _, x, y in cands:
        box = (x, y, w, h)
        if all(clear(box, b, g) for b, g in obs):
            return x, y
    return None


def legalise(ctx, pl):
    fp = ctx.fp
    keep, move = {}, []
    for m, (X, Y, o) in pl.items():
        w, h = fp.macros[m].size(o)
        box = (X, Y, w, h)
        inside = X >= 0 and Y >= 0 and X + w <= fp.W and Y + h <= fp.H
        if inside and all(clear(box, b, g) for b, g in ctx.obstacles):
            keep[m] = (X, Y, o)
        else:
            move.append(m)
    out = dict(keep)
    placed = [(X, Y) + fp.macros[m].size(o) for m, (X, Y, o) in keep.items()]
    for m in sorted(move, key=lambda m: -fp.macros[m].w * fp.macros[m].h):
        X, Y, o = pl[m]
        w, h = fp.macros[m].size(o)
        spot = nearest_legal(ctx, w, h, X, Y, placed)
        if spot is None:
            return None
        out[m] = (spot[0], spot[1], o)
        placed.append((spot[0], spot[1], w, h))
    return out


def realise(ctx, gp, gn, orient):
    fp = ctx.fp
    pl = pack_floorplan(fp, gp, gn, orient)
    bw = max(X + fp.macros[m].size(o)[0] for m, (X, Y, o) in pl.items())
    bh = max(Y + fp.macros[m].size(o)[1] for m, (X, Y, o) in pl.items())
    over = max(0, bw - fp.W) + max(0, bh - fp.H)
    if over:
        return hpwl_full(fp, pl) + PENALTY * over, None
    cost, (dx, dy) = best_offset(ctx, pl, bw, bh)
    res = {m: (X + dx, Y + dy, o) for m, (X, Y, o) in pl.items()}
    if cost is not None:
        return cost, res
    res = legalise(ctx, res)
    if res is None:
        return hpwl_full(fp, pl) + PENALTY * 1000, None
    return hpwl_full(fp, res), res


def hpwl_full(fp, pl):
    full = dict(pl)
    full.update(fp.fixed)
    return hpwl(fp, full)


def neighbour(rng, fp, gp, gn, orient):
    gp, gn, orient = gp[:], gn[:], dict(orient)
    n = len(gp)
    r = rng.random()
    flippable = [m for m in gp if len(fp.macros[m].orients) > 1]
    if (r < 0.2 or n < 2) and flippable:
        m = rng.choice(flippable)
        orient[m] = rng.choice([o for o in fp.macros[m].orients if o != orient[m]])
    elif n >= 2 and r < 0.45:
        i, j = rng.sample(range(n), 2)
        gp[i], gp[j] = gp[j], gp[i]
    elif n >= 2 and r < 0.7:
        i, j = rng.sample(range(n), 2)
        gn[i], gn[j] = gn[j], gn[i]
    elif n >= 2 and r < 0.85:
        a, b = rng.sample(gp, 2)
        for s in (gp, gn):
            i, j = s.index(a), s.index(b)
            s[i], s[j] = s[j], s[i]
    elif n >= 2:
        s = gp if rng.random() < 0.5 else gn
        m = s.pop(rng.randrange(n))
        s.insert(rng.randrange(n), m)
    return gp, gn, orient


def anneal(ctx, start, deadline, rng, trace=None):
    fp = ctx.fp
    gp, gn, orient = start
    cur_cost, cur_pl = realise(ctx, gp, gn, orient)
    best = (cur_cost, cur_pl, (gp, gn, orient))
    n = len(gp)
    if n < 2 and all(len(fp.macros[m].orients) < 2 for m in gp):
        return best
    ups = []
    for _ in range(min(100, 10 * n)):
        c, _ = realise(ctx, *neighbour(rng, fp, gp, gn, orient))
        if c > cur_cost:
            ups.append(c - cur_cost)
    T0 = (sum(ups) / len(ups)) / math.log(2) if ups else 1.0
    T_end = max(T0 * 1e-5, 1e-3)
    t_start = time.time()
    span = max(deadline - t_start, 1e-3)
    ratio = math.log(T_end / T0)
    it = 0
    T = T0
    while True:
        if it % 20 == 0:
            frac = (time.time() - t_start) / span
            if frac >= 1:
                break
            T = T0 * math.exp(ratio * frac)
            if trace is not None and it % 400 == 0:
                trace.append((T, cur_cost, best[0]))
        it += 1
        cand = neighbour(rng, fp, gp, gn, orient)
        c, p = realise(ctx, *cand)
        dc = c - cur_cost
        if dc <= 0 or rng.random() < math.exp(-dc / T):
            gp, gn, orient = cand
            cur_cost, cur_pl = c, p
            if p is not None and c < best[0]:
                best = (c, p, cand)
    return best


def nets_cost(fp, full, idxs):
    return sum(net_hpwl(fp, full, fp.nets[i]) for i in idxs)


def refine(ctx, pl, deadline):
    fp, G = ctx.fp, ctx.fp.halo
    full = dict(pl)
    full.update(fp.fixed)
    improved = True
    while improved and time.time() < deadline:
        improved = False
        mov = fp.movable
        for i, a in enumerate(mov):
            for b in mov[i + 1:]:
                if time.time() > deadline:
                    break
                Xa, Ya, oa = full[a]
                Xb, Yb, ob = full[b]
                sa = fp.macros[a].size(oa)
                if sa != fp.macros[b].size(ob):
                    continue
                idxs = set(ctx.nets_of[a]) | set(ctx.nets_of[b])
                cur = nets_cost(fp, full, idxs)
                best = (cur, None)
                for na in fp.macros[a].orients:
                    if fp.macros[a].size(na) != sa:
                        continue
                    for nb in fp.macros[b].orients:
                        if fp.macros[b].size(nb) != sa:
                            continue
                        full[a], full[b] = (Xb, Yb, na), (Xa, Ya, nb)
                        c = nets_cost(fp, full, idxs)
                        if c < best[0] - 1e-9:
                            best = (c, (na, nb))
                if best[1] is None:
                    full[a], full[b] = (Xa, Ya, oa), (Xb, Yb, ob)
                else:
                    full[a], full[b] = (Xb, Yb, best[1][0]), (Xa, Ya, best[1][1])
                    improved = True
        for m in fp.movable:
            if time.time() > deadline:
                break
            X0, Y0, o0 = full[m]
            idxs = ctx.nets_of[m]
            cur = nets_cost(fp, full, idxs)
            others = [(X, Y) + fp.macros[k].size(o) for k, (X, Y, o) in full.items()
                      if k != m and k not in fp.fixed]
            obs = list(ctx.obstacles) + [(bx, G) for bx in others]
            best = (cur, None)
            for o in fp.macros[m].orients:
                w, h = fp.macros[m].size(o)
                off = fp.macros[m].pin_off[o]
                xs = {X0, 0, fp.W - w}
                ys = {Y0, 0, fp.H - h}
                for i in idxs:
                    for mm, p in fp.nets[i].terms:
                        if mm == m:
                            continue
                        if mm is None:
                            tx, ty = fp.pads[p]
                        else:
                            X, Y, oo = full[mm]
                            dx, dy = fp.macros[mm].pin_off[oo][p]
                            tx, ty = X + dx, Y + dy
                        for px, py in off.values():
                            xs.add(tx - px)
                            ys.add(ty - py)
                for (ox, oy, ow, oh), g in obs:
                    xs.update((ox - g - w, ox + ow + g))
                    ys.update((oy - g - h, oy + oh + g))
                xs = [x for x in xs if 0 <= x <= fp.W - w]
                ys = [y for y in ys if 0 <= y <= fp.H - h]
                for x in xs:
                    for y in ys:
                        box = (x, y, w, h)
                        if not all(clear(box, bx, g) for bx, g in obs):
                            continue
                        full[m] = (x, y, o)
                        c = nets_cost(fp, full, idxs)
                        if c < best[0] - 1e-9:
                            best = (c, (x, y, o))
            full[m] = best[1] if best[1] is not None else (X0, Y0, o0)
            if best[1] is not None:
                improved = True
    return {m: full[m] for m in pl}


def seed_state(fp):
    pts = quad.quadratic_place(fp)
    return seed.make_seed(fp, pts)


def place(fp, budget=TIME_BUDGET, trace=None, rng_seed=1, runs=RUNS):
    t0 = time.time()
    rng = random.Random(rng_seed)
    ctx = Context(fp)
    out = dict(fp.fixed)
    if not fp.movable:
        return out
    start = seed_state(fp)
    best_cost, best_pl = realise(ctx, *start)
    sa_end = t0 + 0.85 * budget
    for r in range(runs):
        now = time.time()
        deadline = now + (sa_end - now) / (runs - r)
        c, p, _ = anneal(ctx, start, deadline, rng, trace if r == 0 else None)
        if p is not None and (best_pl is None or c < best_cost):
            best_cost, best_pl = c, p
    if best_pl is None:
        best_pl = legalise(ctx, realise_unchecked(ctx, start))
    if best_pl is None:
        raise RuntimeError("no legal placement found")
    best_pl = refine(ctx, best_pl, t0 + 0.97 * budget)
    out.update(best_pl)
    return out


def realise_unchecked(ctx, state):
    return pack_floorplan(ctx.fp, *state)
