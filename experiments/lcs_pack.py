import argparse
import csv
import math
import os
import random
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from macroplace.pack import pack


class PrefixMax:
    def __init__(self, n):
        self.n = n
        self.t = [0] * (n + 1)

    def update(self, i, v):
        i += 1
        while i <= self.n:
            if self.t[i] < v:
                self.t[i] = v
            i += i & -i

    def query(self, i):
        best = 0
        while i > 0:
            if self.t[i] > best:
                best = self.t[i]
            i -= i & -i
        return best


def pack_lcs(gp, gn, sizes, G):
    n = len(gp)
    pos_n = {m: i for i, m in enumerate(gn)}
    x, y = {}, {}
    tree = PrefixMax(n)
    for b in gp:
        p = pos_n[b]
        x[b] = tree.query(p)
        tree.update(p, x[b] + sizes[b][0] + G)
    tree = PrefixMax(n)
    for b in reversed(gp):
        p = pos_n[b]
        y[b] = tree.query(p)
        tree.update(p, y[b] + sizes[b][1] + G)
    return {m: (x[m], y[m]) for m in gn}


def random_case(n, rng):
    names = [f"b{i}" for i in range(n)]
    sizes = {m: (rng.randint(20, 400), rng.randint(20, 400)) for m in names}
    gp = names[:]
    gn = names[:]
    rng.shuffle(gp)
    rng.shuffle(gn)
    return gp, gn, sizes


def timed(fn, *args, repeat=3):
    best = float("inf")
    for _ in range(repeat):
        t = time.perf_counter()
        fn(*args)
        best = min(best, time.perf_counter() - t)
    return best


def check_same(trials, rng):
    for _ in range(trials):
        n = rng.randint(1, 60)
        gp, gn, sizes = random_case(n, rng)
        G = rng.choice([0, 5, 10])
        if pack(gp, gn, sizes, G) != pack_lcs(gp, gn, sizes, G):
            return False
    return True


def svg_plot(rows):
    W, H = 760, 460
    L, R, T, B = 80, 30, 56, 64
    ns = [r[0] for r in rows]
    vals = [v for r in rows for v in (r[1], r[2])]
    x_lo, x_hi = math.log10(min(ns)), math.log10(max(ns))
    y_lo, y_hi = math.floor(math.log10(min(vals))), math.ceil(math.log10(max(vals)))

    def X(n):
        return L + (W - L - R) * (math.log10(n) - x_lo) / ((x_hi - x_lo) or 1)

    def Y(v):
        return T + (H - T - B) * (1 - (math.log10(v) - y_lo) / ((y_hi - y_lo) or 1))

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
           f'font-family="Helvetica, Arial, sans-serif" font-size="13">',
           f'<rect width="{W}" height="{H}" fill="white"/>',
           f'<text x="{L}" y="30" font-size="18" font-weight="bold">Packing time against number of macros</text>']
    for e in range(y_lo, y_hi + 1):
        y = Y(10 ** e)
        label = f"{10 ** e * 1000:g} ms"
        out.append(f'<line x1="{L}" x2="{W - R}" y1="{y:.1f}" y2="{y:.1f}" stroke="#e5e7eb"/>')
        out.append(f'<text x="{L - 8}" y="{y + 4:.1f}" text-anchor="end" fill="#4b5563">{label}</text>')
    for n in ns:
        x = X(n)
        out.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{T}" y2="{H - B}" stroke="#f1f5f9"/>')
        out.append(f'<text x="{x:.1f}" y="{H - B + 20}" text-anchor="middle" fill="#4b5563">{n}</text>')
    out.append(f'<line x1="{L}" x2="{W - R}" y1="{H - B}" y2="{H - B}" stroke="#111827"/>')
    out.append(f'<line x1="{L}" x2="{L}" y1="{T}" y2="{H - B}" stroke="#111827"/>')
    out.append(f'<text x="{(L + W - R) / 2}" y="{H - 20}" text-anchor="middle">Number of macros n (log scale)</text>')
    out.append(f'<text transform="translate(20 {(T + H - B) / 2}) rotate(-90)" text-anchor="middle">Time per packing (log scale)</text>')
    for k, col, name in ((1, "#c2410c", "O(n²) packer, pack.py"), (2, "#1d5e95", "O(n log n) LCS packer")):
        pts = " ".join(f"{X(r[0]):.1f},{Y(r[k]):.1f}" for r in rows)
        out.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2.5"/>')
        for r in rows:
            out.append(f'<circle cx="{X(r[0]):.1f}" cy="{Y(r[k]):.1f}" r="3.5" fill="{col}"/>')
    lx, ly = L + 18, T + 18
    out.append(f'<rect x="{lx - 10}" y="{ly - 14}" width="230" height="52" fill="white" stroke="#e5e7eb"/>')
    for i, (col, name) in enumerate((("#c2410c", "O(n²) packer, pack.py"), ("#1d5e95", "O(n log n) LCS packer"))):
        y = ly + 22 * i
        out.append(f'<line x1="{lx}" x2="{lx + 26}" y1="{y - 4}" y2="{y - 4}" stroke="{col}" stroke-width="2.5"/>')
        out.append(f'<text x="{lx + 34}" y="{y}">{name}</text>')
    out.append("</svg>")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description="Compare the O(n^2) packer with an O(n log n) LCS packer")
    ap.add_argument("--sizes", default="8,16,32,64,128,256,512,1024,2048")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out", default=os.path.join(ROOT, "experiments", "results"))
    a = ap.parse_args()
    rng = random.Random(a.seed)

    same = check_same(500, rng)
    print(f"same coordinates as pack.py on 500 random sequence pairs: {'yes' if same else 'NO'}")
    if not same:
        sys.exit(1)

    rows = []
    print(f"{'n':>6} {'O(n^2) ms':>12} {'LCS ms':>10} {'speed-up':>9}")
    for n in (int(v) for v in a.sizes.split(",")):
        gp, gn, sizes = random_case(n, rng)
        t1 = timed(pack, gp, gn, sizes, 10)
        t2 = timed(pack_lcs, gp, gn, sizes, 10)
        rows.append((n, t1, t2))
        print(f"{n:>6} {t1 * 1000:>12.3f} {t2 * 1000:>10.3f} {t1 / t2:>8.1f}x")

    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "lcs_pack_timing.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["n", "quadratic_ms", "lcs_ms", "speedup"])
        for n, t1, t2 in rows:
            w.writerow([n, f"{t1 * 1000:.4f}", f"{t2 * 1000:.4f}", f"{t1 / t2:.2f}"])
    with open(os.path.join(a.out, "lcs_pack_timing.svg"), "w") as f:
        f.write(svg_plot(rows))
    print(f"wrote {os.path.join(a.out, 'lcs_pack_timing.csv')}")
    print(f"wrote {os.path.join(a.out, 'lcs_pack_timing.svg')}")


if __name__ == "__main__":
    main()
