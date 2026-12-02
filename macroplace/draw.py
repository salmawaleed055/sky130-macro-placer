from xml.sax.saxutils import escape

from .evaluate import check_legal, hpwl
from .floorplan import xform

PALETTE = ["#2a6fdb", "#d9480f", "#2b8a3e", "#ae3ec9", "#e8590c", "#1098ad",
           "#c2255c", "#5f3dc4", "#74b816", "#f08c00"]


def svg(fp, pl):
    W, H, G = fp.W, fp.H, fp.halo
    margin = max(W, H) * 0.08
    legend_w = max(W, H) * 0.42
    fs = max(W, H) / 70
    x0, y0, x1, y1 = 0, 0, W, H
    for m, (X, Yp, o) in pl.items():
        if m in fp.macros and o in fp.macros[m].pin_off:
            w, h = fp.macros[m].size(o)
            x0, y0 = min(x0, X), min(y0, Yp)
            x1, y1 = max(x1, X + w), max(y1, Yp + h)
    vx, vy = x0 - margin, H - y1 - margin
    vw, vh = x1 - x0 + 2 * margin + legend_w, y1 - y0 + 2 * margin
    out = []
    a = out.append

    def Y(y):
        return H - y

    a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vx:.1f} {vy:.1f} {vw:.1f} {vh:.1f}" '
      f'width="{min(1400, vw * 1.2):.0f}" height="{min(1400, vw * 1.2) * vh / vw:.0f}" '
      f'font-family="Helvetica, Arial, sans-serif">')
    a(f'<rect x="{vx:.1f}" y="{vy:.1f}" width="{vw:.1f}" height="{vh:.1f}" fill="white"/>')
    a(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#f8f9fa" stroke="black" stroke-width="{fs / 5:.2f}"/>')
    a(f'<text x="0" y="{-fs * 0.6:.1f}" font-size="{fs:.1f}">core {W} x {H}, halo {G}</text>')
    for i, (x, y, w, h) in enumerate(fp.blockages):
        a(f'<rect x="{x}" y="{Y(y + h)}" width="{w}" height="{h}" fill="#adb5bd" fill-opacity="0.6" '
          f'stroke="#495057" stroke-dasharray="{fs / 2:.1f}"/>')
        a(f'<text x="{x + w / 2}" y="{Y(y + h / 2)}" font-size="{fs * 0.8:.1f}" text-anchor="middle">blockage{i}</text>')

    placed = {m: v for m, v in pl.items() if m in fp.macros}

    def term_pos(m, p):
        if m is None:
            return fp.pads[p]
        if m not in placed:
            return None
        X, Y0, o = placed[m]
        dx, dy = fp.macros[m].pin_off[o][p]
        return X + dx, Y0 + dy

    for k, (m, (X, Y0, o)) in enumerate(sorted(placed.items())):
        mac = fp.macros[m]
        w, h = mac.size(o)
        fixed = m in fp.fixed
        col = "#ffe8cc" if fixed else "#dbe4ff"
        if G:
            a(f'<rect x="{X - G / 2}" y="{Y(Y0 + h + G / 2)}" width="{w + G}" height="{h + G}" fill="none" '
              f'stroke="#868e96" stroke-width="{fs / 10:.2f}" stroke-dasharray="{fs / 3:.1f}"/>')
        a(f'<rect x="{X}" y="{Y(Y0 + h)}" width="{w}" height="{h}" fill="{col}" stroke="#1c3d8c" '
          f'stroke-width="{fs / 6:.2f}"/>')
        ox, oy = xform(0, 0, mac.w, mac.h, o)
        r = min(w, h) * 0.12
        sx = 1 if ox == 0 else -1
        sy = 1 if oy == 0 else -1
        px, py = X + ox, Y0 + oy
        a(f'<polygon points="{px},{Y(py)} {px + sx * r},{Y(py)} {px},{Y(py + sy * r)}" fill="#e03131"/>')
        label = escape(m)
        a(f'<text x="{X + w / 2}" y="{Y(Y0 + h / 2)}" font-size="{min(fs * 1.3, h / 3, w / 4):.1f}" '
          f'text-anchor="middle" font-weight="bold">{label}</text>')
        a(f'<text x="{X + w / 2}" y="{Y(Y0 + h / 2) + min(fs * 1.3, h / 3) * 1.1:.1f}" '
          f'font-size="{min(fs, h / 4, w / 5):.1f}" text-anchor="middle">{o}{" fixed" if fixed else ""}</text>')
        for p, (dx, dy) in mac.pin_off[o].items():
            a(f'<rect x="{X + dx - fs / 4:.1f}" y="{Y(Y0 + dy) - fs / 4:.1f}" width="{fs / 2:.1f}" '
              f'height="{fs / 2:.1f}" fill="#212529"><title>{label}.{escape(p)}</title></rect>')

    wmax = max([n.weight for n in fp.nets] or [1])
    for i, net in enumerate(fp.nets):
        pts = [q for q in (term_pos(m, p) for m, p in net.terms) if q is not None]
        if len(pts) < 2:
            continue
        cx = sum(q[0] for q in pts) / len(pts)
        cy = sum(q[1] for q in pts) / len(pts)
        sw = fs * (0.08 + 0.45 * net.weight / wmax)
        col = PALETTE[i % len(PALETTE)]
        a(f'<g stroke="{col}" stroke-width="{sw:.2f}" stroke-opacity="0.55"><title>{escape(net.name)} '
          f'(weight {net.weight})</title>')
        for q in pts:
            a(f'<line x1="{cx:.1f}" y1="{Y(cy):.1f}" x2="{q[0]}" y2="{Y(q[1])}"/>')
        a('</g>')

    for p, (x, y) in sorted(fp.pads.items()):
        a(f'<circle cx="{x}" cy="{Y(y)}" r="{fs * 0.45:.1f}" fill="#f59f00" stroke="black" stroke-width="{fs / 12:.2f}"/>')
        tx = x + (fs * 0.8 if x <= 0 else -fs * 0.8 if x >= W else 0)
        ty = Y(y) + (fs * 1.6 if y <= 0 else -fs * 0.9 if y >= H else fs * 0.35)
        anchor = "start" if x <= 0 else "end" if x >= W else "middle"
        if x <= 0:
            tx = x - fs * 0.8
            anchor = "end"
        a(f'<text x="{tx:.1f}" y="{ty:.1f}" font-size="{fs * 0.8:.1f}" text-anchor="{anchor}">{escape(p)}</text>')

    lx, ly = x1 + margin * 0.6, H - y1
    full = len(placed) == len(fp.macros)
    legal = check_legal(fp, placed)[0] if full else False
    h = hpwl(fp, placed) if full else None
    rows = [("rect", "#dbe4ff", "movable macro"), ("rect", "#ffe8cc", "fixed macro"),
            ("halo", "#868e96", f"halo ({G})"), ("rect", "#adb5bd", "blockage"),
            ("circle", "#f59f00", "pad"), ("pin", "#212529", "pin"),
            ("tri", "#e03131", "N-frame origin (orientation)"),
            ("line", "#2a6fdb", "net (width ~ bus weight)")]
    a(f'<text x="{lx}" y="{ly + fs}" font-size="{fs * 1.2:.1f}" font-weight="bold">Legend</text>')
    for j, (kind, col, txt) in enumerate(rows):
        yy = ly + fs * (2.8 + 1.8 * j)
        if kind in ("rect", "halo"):
            extra = f' fill="none" stroke="{col}" stroke-dasharray="{fs / 3:.1f}"' if kind == "halo" else \
                f' fill="{col}" stroke="#1c3d8c"'
            a(f'<rect x="{lx}" y="{yy - fs}" width="{fs * 1.6:.1f}" height="{fs:.1f}"{extra}/>')
        elif kind == "circle":
            a(f'<circle cx="{lx + fs * 0.8:.1f}" cy="{yy - fs / 2:.1f}" r="{fs * 0.45:.1f}" fill="{col}" stroke="black"/>')
        elif kind == "pin":
            a(f'<rect x="{lx + fs * 0.55:.1f}" y="{yy - fs * 0.75:.1f}" width="{fs / 2:.1f}" height="{fs / 2:.1f}" fill="{col}"/>')
        elif kind == "tri":
            a(f'<polygon points="{lx},{yy} {lx + fs:.1f},{yy} {lx},{yy - fs:.1f}" fill="{col}"/>')
        else:
            a(f'<line x1="{lx}" y1="{yy - fs / 2:.1f}" x2="{lx + fs * 1.6:.1f}" y2="{yy - fs / 2:.1f}" '
              f'stroke="{col}" stroke-width="{fs * 0.4:.1f}"/>')
        a(f'<text x="{lx + fs * 2.2:.1f}" y="{yy:.1f}" font-size="{fs:.1f}">{escape(txt)}</text>')
    yy = ly + fs * (2.8 + 1.8 * len(rows) + 1.5)
    if h is not None:
        a(f'<text x="{lx}" y="{yy:.1f}" font-size="{fs * 1.1:.1f}">HPWL {h}</text>')
        a(f'<text x="{lx}" y="{yy + fs * 1.6:.1f}" font-size="{fs * 1.1:.1f}" '
          f'fill="{"#2b8a3e" if legal else "#c92a2a"}">{"LEGAL" if legal else "ILLEGAL"}</text>')
    a('</svg>')
    return "\n".join(out)
