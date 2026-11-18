def read_sp(path):
    from .floorplan import tokens
    gp, gn, orient = [], [], {}
    for t in tokens(path):
        if t[0] == "GP":
            gp = t[1:]
        elif t[0] == "GN":
            gn = t[1:]
        elif t[0] == "ORIENT":
            orient[t[1]] = t[2]
    return gp, gn, orient


def pack(gp, gn, sizes, G):
    pos_p = {m: i for i, m in enumerate(gp)}
    x, y = {}, {}
    for j, b in enumerate(gn):
        xb = yb = 0
        pb = pos_p[b]
        for a in gn[:j]:
            wa, ha = sizes[a]
            if pos_p[a] < pb:
                xb = max(xb, x[a] + wa + G)
            else:
                yb = max(yb, y[a] + ha + G)
        x[b], y[b] = xb, yb
    return {m: (x[m], y[m]) for m in gn}


def pack_floorplan(fp, gp, gn, orient):
    sizes = {m: fp.macros[m].size(orient[m]) for m in gn}
    xy = pack(gp, gn, sizes, fp.halo)
    return {m: (xy[m][0], xy[m][1], orient[m]) for m in gn}
