from .quad import objects_of, anchor_pos

TIE = 1e-6


def sequence_pair(points, names):
    gp = sorted(names, key=lambda m: (points[m][0] - points[m][1], m))
    gn = sorted(names, key=lambda m: (points[m][0] + points[m][1], m))
    return gp, gn


def object_pos(fp, points, o):
    if o in points:
        return points[o]
    return anchor_pos(fp, o)


def pin_targets(fp, points):
    out = {m: [] for m in fp.movable}
    for net in fp.nets:
        objs = objects_of(fp, net)
        for m, p in net.terms:
            if m is None or m not in out:
                continue
            others = [object_pos(fp, points, o) for o in objs if o != m]
            if not others:
                continue
            tx = sum(q[0] for q in others) / len(others)
            ty = sum(q[1] for q in others) / len(others)
            out[m].append((p, net.weight, (tx, ty)))
    return out


def orient_cost(fp, m, o, centre, targets):
    mac = fp.macros[m]
    w, h = mac.size(o)
    X, Y = centre[0] - w / 2, centre[1] - h / 2
    off = mac.pin_off[o]
    cost = 0.0
    for p, wt, (tx, ty) in targets:
        dx, dy = off[p]
        cost += wt * (abs(X + dx - tx) + abs(Y + dy - ty))
    return cost


def choose_orients(fp, points):
    tg = pin_targets(fp, points)
    orient = {}
    for m in fp.movable:
        best, best_o = None, None
        for o in fp.macros[m].orients:
            c = orient_cost(fp, m, o, points[m], tg[m])
            if best is None or c < best - TIE:
                best, best_o = c, o
        orient[m] = best_o
    return orient


def make_seed(fp, points):
    gp, gn = sequence_pair(points, fp.movable)
    return gp, gn, choose_orients(fp, points)


def format_seed(gp, gn, orient):
    lines = ["GP " + " ".join(gp), "GN " + " ".join(gn)]
    lines += [f"ORIENT {m} {orient[m]}" for m in sorted(orient)]
    return "\n".join(lines)
