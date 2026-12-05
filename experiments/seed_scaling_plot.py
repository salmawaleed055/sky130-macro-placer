"""Plot how the seed alternatives scale with the number of movable macros.

Reads experiments/results/seed_alternatives.csv (written by seed_alternatives.py)
and writes experiments/results/seed_scaling.svg with three panels against n:
seed time (ms), packed-seed HPWL and median annealed HPWL, both relative to
the quadratic seed on the same floorplan. Standard library only.

    python3 experiments/seed_scaling_plot.py
"""
import csv
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "experiments", "results")
COLORS = {"quadratic": "#b03a2e", "centroid": "#1f6fb2", "random": "#7a7a7a"}


def load(path):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    base = {r["floorplan"]: r for r in rows if r["method"] == "quadratic"}
    data = {}
    for r in rows:
        b = base[r["floorplan"]]
        n = int(r["macros"])
        data.setdefault(r["method"], []).append((
            n, float(r["seed_ms"]),
            float(r["packed_hpwl"]) / float(b["packed_hpwl"]),
            float(r["median_hpwl"]) / float(b["median_hpwl"])))
    for v in data.values():
        v.sort()
    return data


def panel(x0, title, ylabel, series, logy):
    W, H, L, B = 300, 220, 50, 40
    xs = [p[0] for s in series.values() for p in s]
    ys = [p[1] for s in series.values() for p in s]
    fx = lambda v: math.log10(v)
    fy = (lambda v: math.log10(v)) if logy else (lambda v: v)
    xmin, xmax = fx(min(xs)) - 0.1, fx(max(xs)) + 0.1
    ylo, yhi = fy(min(ys)), fy(max(ys))
    pad = (yhi - ylo) * 0.1 or 0.1
    ylo, yhi = ylo - pad, yhi + pad
    X = lambda v: x0 + L + (fx(v) - xmin) / (xmax - xmin) * (W - L - 10)
    Y = lambda v: 30 + (1 - (fy(v) - ylo) / (yhi - ylo)) * (H - B - 30)
    out = [f'<text x="{x0 + W / 2}" y="18" text-anchor="middle" font-weight="bold">{title}</text>',
           f'<rect x="{x0 + L}" y="30" width="{W - L - 10}" height="{H - B - 30}" fill="none" stroke="#999"/>',
           f'<text x="{x0 + W / 2 + 20}" y="{H}" text-anchor="middle">movable macros n (log)</text>',
           f'<text transform="translate({x0 + 12},{(H - B) / 2 + 15}) rotate(-90)" text-anchor="middle">{ylabel}</text>']
    for n in sorted(set(xs)):
        out.append(f'<text x="{X(n):.1f}" y="{H - B + 14}" text-anchor="middle" font-size="10">{n}</text>')
    lo, hi = min(ys), max(ys)
    for v in (lo, (lo * hi) ** 0.5 if logy else (lo + hi) / 2, hi):
        out.append(f'<text x="{x0 + L - 4}" y="{Y(v) + 3:.1f}" text-anchor="end" font-size="10">{v:.3g}</text>')
    for m, pts in series.items():
        c = COLORS[m]
        out.append('<polyline fill="none" stroke="%s" stroke-width="2" points="%s"/>'
                   % (c, " ".join(f"{X(n):.1f},{Y(v):.1f}" for n, v in pts)))
        for n, v in pts:
            out.append(f'<circle cx="{X(n):.1f}" cy="{Y(v):.1f}" r="3" fill="{c}"/>')
    return out


def main():
    data = load(os.path.join(RES, "seed_alternatives.csv"))
    parts = []
    parts += panel(0, "Seed time", "ms (log)", {m: [(p[0], max(p[1], 0.01)) for p in v] for m, v in data.items()}, True)
    parts += panel(320, "Packed seed HPWL", "relative to quadratic", {m: [(p[0], p[2]) for p in v] for m, v in data.items()}, False)
    parts += panel(640, "Median HPWL after annealing", "relative to quadratic", {m: [(p[0], p[3]) for p in v] for m, v in data.items()}, False)
    for i, m in enumerate(COLORS):
        x = 250 + i * 160
        parts.append(f'<rect x="{x}" y="232" width="14" height="4" fill="{COLORS[m]}"/>'
                     f'<text x="{x + 20}" y="238">{m}</text>')
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="960" height="250" font-family="Helvetica" font-size="12">'
           '<rect width="960" height="250" fill="white"/>' + "".join(parts) + "</svg>")
    path = os.path.join(RES, "seed_scaling.svg")
    with open(path, "w") as f:
        f.write(svg)
    print("wrote", path)


if __name__ == "__main__":
    main()
