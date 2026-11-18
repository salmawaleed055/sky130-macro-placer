from .floorplan import ORIENTS


def pin_pos(fp, pl, macro, pin):
    X, Y, o = pl[macro]
    dx, dy = fp.macros[macro].pin_off[o][pin]
    return X + dx, Y + dy


def net_hpwl(fp, pl, net):
    xs, ys = [], []
    for m, p in net.terms:
        if m is not None and m not in pl:
            continue
        x, y = fp.pads[p] if m is None else pin_pos(fp, pl, m, p)
        xs.append(x)
        ys.append(y)
    if len(xs) < 2:
        return 0
    return net.weight * (max(xs) - min(xs) + max(ys) - min(ys))


def hpwl(fp, pl):
    return sum(net_hpwl(fp, pl, n) for n in fp.nets)


def boxes_overlap(a, b):
    return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]


def halo_ok(a, b, G):
    return (a[0] + a[2] + G <= b[0] or b[0] + b[2] + G <= a[0] or
            a[1] + a[3] + G <= b[1] or b[1] + b[3] + G <= a[1])


def check_legal(fp, pl):
    if set(pl) != set(fp.macros):
        missing = sorted(set(fp.macros) - set(pl))
        extra = sorted(set(pl) - set(fp.macros))
        return False, f"missing {missing} / unknown {extra}"
    box = {}
    for m, (X, Y, o) in pl.items():
        mac = fp.macros[m]
        if o not in ORIENTS:
            return False, f"{m}: bad orientation {o}"
        w, h = mac.size(o)
        box[m] = (X, Y, w, h)
        if m in fp.fixed:
            if (X, Y, o) != fp.fixed[m]:
                return False, f"fixed macro {m} moved"
            continue
        if o not in mac.orients:
            return False, f"{m}: orientation {o} not allowed"
        if X < 0 or Y < 0 or X + w > fp.W or Y + h > fp.H:
            return False, f"{m} leaves the core"
        for b in fp.blockages:
            if boxes_overlap(box[m], b):
                return False, f"{m} overlaps a blockage"
    names = sorted(pl)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if a in fp.fixed and b in fp.fixed:
                continue
            if not halo_ok(box[a], box[b], fp.halo):
                return False, f"{a} and {b} closer than halo {fp.halo}"
    return True, ""
