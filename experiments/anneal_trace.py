import argparse
import csv
import json
import math
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from macroplace import floorplan, quad, seed, pack, evaluate, anneal


def nice_ticks(lo, hi, n=5):
    span = hi - lo
    if span <= 0:
        return [lo]
    raw = span / n
    mag = 10 ** math.floor(math.log10(raw))
    step = min((m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw), default=10 * mag)
    start = math.ceil(lo / step) * step
    out = []
    v = start
    while v <= hi + 1e-9:
        out.append(v)
        v += step
    return out


def svg_plot(rows, title, ref=None, seed_hpwl=None):
    W, H = 860, 500
    L, R, T, B = 90, 30, 60, 70
    temps = [r[0] for r in rows]
    best = [r[2] for r in rows]
    cur = [r[1] for r in rows]
    floor = min(best)
    pool = sorted(cur[1:] or cur)
    y_hi = min(pool[int(len(pool) * 0.97)], floor * 2.2)
    y_hi = max(y_hi, floor * 1.5, ref * 1.4 if ref else 0)
    y_lo = min(floor, ref or floor) * 0.94
    clipped = any(v > y_hi for v in cur + best)
    t_hi, t_lo = math.log10(max(temps)), math.log10(min(temps))

    def X(t):
        return L + (W - L - R) * (t_hi - math.log10(t)) / ((t_hi - t_lo) or 1)

    def Y(v):
        v = min(v, y_hi)
        return T + (H - T - B) * (1 - (v - y_lo) / ((y_hi - y_lo) or 1))

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
           f'font-family="Helvetica, Arial, sans-serif" font-size="13">',
           f'<rect width="{W}" height="{H}" fill="white"/>',
           f'<text x="{L}" y="30" font-size="18" font-weight="bold">{title}</text>']
    for v in nice_ticks(y_lo, y_hi):
        y = Y(v)
        out.append(f'<line x1="{L}" x2="{W - R}" y1="{y:.1f}" y2="{y:.1f}" stroke="#e5e7eb"/>')
        out.append(f'<text x="{L - 8}" y="{y + 4:.1f}" text-anchor="end" fill="#4b5563">{int(round(v)):,}</text>')
    for e in range(math.floor(t_lo), math.ceil(t_hi) + 1):
        t = 10 ** e
        if not (min(temps) <= t <= max(temps)):
            continue
        x = X(t)
        out.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{T}" y2="{H - B}" stroke="#f1f5f9"/>')
        out.append(f'<text x="{x:.1f}" y="{H - B + 20}" text-anchor="middle" fill="#4b5563">1e{e}</text>')
    out.append(f'<line x1="{L}" x2="{W - R}" y1="{H - B}" y2="{H - B}" stroke="#111827"/>')
    out.append(f'<line x1="{L}" x2="{L}" y1="{T}" y2="{H - B}" stroke="#111827"/>')
    out.append(f'<text x="{(L + W - R) / 2}" y="{H - 22}" text-anchor="middle" fill="#111827">'
               f'Temperature (log scale, cooling from left to right)</text>')
    out.append(f'<text transform="translate(22 {(T + H - B) / 2}) rotate(-90)" text-anchor="middle" fill="#111827">HPWL</text>')
    if ref:
        for k, dash, name, dy in ((1.0, "", "reference", 16), (1.25, ' stroke-dasharray="6 5"', "1.25 bound", -6)):
            y = Y(ref * k)
            out.append(f'<line x1="{L}" x2="{W - R}" y1="{y:.1f}" y2="{y:.1f}" stroke="#15803d" stroke-width="1.5"{dash}/>')
            out.append(f'<text x="{W - R - 4}" y="{y + dy:.1f}" text-anchor="end" fill="#15803d">{name} {int(ref * k):,}</text>')
    pc = " ".join(f"{X(t):.1f},{Y(c):.1f}" for t, c, _ in rows)
    pb = " ".join(f"{X(t):.1f},{Y(b):.1f}" for t, _, b in rows)
    out.append(f'<polyline points="{pc}" fill="none" stroke="#9ca3af" stroke-width="1"/>')
    out.append(f'<polyline points="{pb}" fill="none" stroke="#1d5e95" stroke-width="2.5"/>')
    lx, ly = W - R - 250, T + 22
    items = [("#9ca3af", 1, "current state"), ("#1d5e95", 2.5, "best so far")]
    if ref:
        items.append(("#15803d", 1.5, "reference and 1.25 bound"))
    out.append(f'<rect x="{lx - 10}" y="{ly - 14}" width="230" height="{22 * len(items) + 8}" fill="white" stroke="#e5e7eb"/>')
    for i, (col, w, name) in enumerate(items):
        y = ly + 22 * i
        out.append(f'<line x1="{lx}" x2="{lx + 26}" y1="{y - 4}" y2="{y - 4}" stroke="{col}" stroke-width="{w}"/>')
        out.append(f'<text x="{lx + 34}" y="{y}" fill="#111827">{name}</text>')
    if clipped:
        out.append(f'<text x="{L + 6}" y="{T - 8}" fill="#6b7280" font-size="12">Values above {int(y_hi):,} are cut off: the early states do not fit the core and carry a penalty.</text>')
    if seed_hpwl is not None:
        out.append(f'<text x="{W - R}" y="30" text-anchor="end" fill="#4b5563">packed seed HPWL {seed_hpwl:,}</text>')
    out.append("</svg>")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description="Log HPWL against temperature for one annealing run")
    ap.add_argument("fp")
    ap.add_argument("--ref", help="expected JSON with ref_hpwl")
    ap.add_argument("--budget", type=float, default=anneal.TIME_BUDGET)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out", default=os.path.join(ROOT, "experiments", "results"))
    a = ap.parse_args()

    fp = floorplan.parse(a.fp)
    name = os.path.splitext(os.path.basename(a.fp))[0]
    pts = quad.quadratic_place(fp)
    gp, gn, orient = seed.make_seed(fp, pts)
    packed = pack.pack_floorplan(fp, gp, gn, orient)
    full = dict(packed)
    full.update(fp.fixed)
    seed_hpwl = evaluate.hpwl(fp, full)

    trace = []
    t0 = time.time()
    pl = anneal.place(fp, budget=a.budget, trace=trace, rng_seed=a.seed, runs=1)
    secs = time.time() - t0
    final = evaluate.hpwl(fp, pl)
    legal = evaluate.check_legal(fp, pl)[0]
    best_annealed = min(r[2] for r in trace) if trace else final

    ref = None
    if a.ref:
        with open(a.ref) as f:
            ref = json.load(f).get("ref_hpwl")

    os.makedirs(a.out, exist_ok=True)
    csv_path = os.path.join(a.out, f"anneal_trace_{name}.csv")
    with open(csv_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["step", "temperature", "current_hpwl", "best_hpwl"])
        for i, (T, c, b) in enumerate(trace):
            w.writerow([i, f"{T:.6g}", round(c), round(b)])
    svg_path = os.path.join(a.out, f"anneal_trace_{name}.svg")
    with open(svg_path, "w") as f:
        f.write(svg_plot(trace, f"HPWL against temperature, {name}", ref, seed_hpwl))

    print(f"floorplan        {name}")
    print(f"packed seed HPWL {seed_hpwl}")
    print(f"best annealed    {best_annealed:.0f}")
    print(f"final HPWL       {final} ({'legal' if legal else 'ILLEGAL'})")
    if ref:
        print(f"reference        {ref} (final is {final / ref:.3f} x reference)")
    print(f"temperature      {trace[0][0]:.4g} down to {trace[-1][0]:.4g}, {len(trace)} samples")
    print(f"run time         {secs:.1f} s")
    print(f"wrote {csv_path}")
    print(f"wrote {svg_path}")


if __name__ == "__main__":
    main()
