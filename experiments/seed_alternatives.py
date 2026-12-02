"""Seed alternatives:

Three seeds go through exactly the same engine, so the only difference is the start:

  quadratic  the handout method: quadratic placement -> GP/GN -> orientations
  centroid   each macro at the weighted centroid of the pads and fixed macros
             on its nets (no linear system) -> same GP/GN and orientation rules
  random     random GP, random GN, random allowed orientations

"""
import argparse
import csv
import os
import random
import statistics
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from macroplace import floorplan, quad, seed, anneal, evaluate

METHODS = ["quadratic", "centroid", "random"]


# the three seeds

def quadratic_seed(fp, rng):
    pts = quad.quadratic_place(fp)
    return seed.make_seed(fp, pts), pts


def centroid_points(fp):
    """Each movable macro at the weight-averaged position of the anchors
    on its nets. Macros that touch no anchor
    go to the core centre."""
    sx = {m: 0.0 for m in fp.movable}
    sy = {m: 0.0 for m in fp.movable}
    sw = {m: 0.0 for m in fp.movable}
    for net in fp.nets:
        objs = quad.objects_of(fp, net)
        anchors = [quad.anchor_pos(fp, o) for o in objs if o not in sx]
        if not anchors:
            continue
        ax = sum(p[0] for p in anchors) / len(anchors)
        ay = sum(p[1] for p in anchors) / len(anchors)
        for o in objs:
            if o in sx:
                sx[o] += net.weight * ax
                sy[o] += net.weight * ay
                sw[o] += net.weight
    return {m: (sx[m] / sw[m], sy[m] / sw[m]) if sw[m] else (fp.W / 2, fp.H / 2)
            for m in fp.movable}


def centroid_seed(fp, rng):
    pts = centroid_points(fp)
    return seed.make_seed(fp, pts), pts


def random_seed(fp, rng):
    gp = fp.movable[:]
    gn = fp.movable[:]
    rng.shuffle(gp)
    rng.shuffle(gn)
    orient = {m: rng.choice(fp.macros[m].orients) for m in fp.movable}
    return (gp, gn, orient), None


SEEDS = {"quadratic": quadratic_seed, "centroid": centroid_seed, "random": random_seed}


def packed_hpwl(fp, state):
    """HPWL of the seed packed from the origin (before annealing)."""
    pl = dict(fp.fixed)
    pl.update(anneal.realise_unchecked(anneal.Context(fp), state))
    return evaluate.hpwl(fp, pl)


def run_engine(fp, state, budget, rng_seed):
    """anneal.place() always starts from anneal.seed_state(fp).
    Swap that in for this run only, then put it back."""
    original = anneal.seed_state
    anneal.seed_state = lambda _fp: state
    try:
        t0 = time.time()
        pl = anneal.place(fp, budget=budget, rng_seed=rng_seed)
        secs = time.time() - t0
    finally:
        anneal.seed_state = original
    legal = evaluate.check_legal(fp, pl)[0]
    return evaluate.hpwl(fp, pl), legal, secs


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("fps", nargs="+")
    ap.add_argument("--budget", type=float, default=10.0,
                    help="annealing seconds per run (place uses 60)")
    ap.add_argument("--runs", type=int, default=3,
                    help="annealing runs per seed, each with another random seed")
    ap.add_argument("--out", default=os.path.join(ROOT, "experiments", "results"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    rows = []
    for path in a.fps:
        fp = floorplan.parse(path)
        name = os.path.splitext(os.path.basename(path))[0]
        for method in METHODS:
            rng = random.Random(1)
            t0 = time.time()
            state, pts = SEEDS[method](fp, rng)
            seed_secs = time.time() - t0
            phi = quad.phi(fp, pts) if pts else None
            start = packed_hpwl(fp, state)
            finals, legal_all, secs = [], True, []
            for r in range(a.runs):
                h, legal, s = run_engine(fp, state, a.budget, rng_seed=r + 1)
                finals.append(h)
                legal_all &= legal
                secs.append(s)
            row = {"floorplan": name, "macros": len(fp.movable), "method": method,
                   "seed_ms": round(1000 * seed_secs, 2),
                   "phi": round(phi) if phi is not None else "",
                   "packed_hpwl": start,
                   "best_hpwl": min(finals),
                   "median_hpwl": statistics.median(finals),
                   "worst_hpwl": max(finals),
                   "anneal_s": round(statistics.mean(secs), 1),
                   "legal": legal_all}
            rows.append(row)
            print(f"{name:10s} {method:9s} packed {start:>10,}  "
                  f"after annealing best {row['best_hpwl']:>10,}  "
                  f"median {row['median_hpwl']:>12,}  legal={legal_all}", flush=True)

    csv_path = os.path.join(a.out, "seed_alternatives.csv")
    with open(csv_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    lines = ["# Seed alternatives: quadratic against centroid and random", "",
             f"Each seed runs through the same `anneal.place` with a {a.budget:g} s budget, "
             f"{a.runs} runs with random seeds 1..{a.runs}. HPWL relative to the quadratic "
             "seed on the same floorplan is in brackets.", "",
             "| Floorplan | Macros | Seed | Seed time (ms) | Packed HPWL | Best after annealing | Median after annealing | Legal |",
             "|---|---:|---|---:|---:|---:|---:|---|"]
    base = {(r["floorplan"]): r for r in rows if r["method"] == "quadratic"}
    for r in rows:
        b = base[r["floorplan"]]
        rel = lambda k: f"{r[k]:,} ({r[k] / b[k]:.2f}x)" if b[k] else f"{r[k]:,}"
        lines.append(f"| {r['floorplan']} | {r['macros']} | {r['method']} | {r['seed_ms']} | "
                     f"{rel('packed_hpwl')} | {rel('best_hpwl')} | {rel('median_hpwl')} | "
                     f"{'yes' if r['legal'] else 'NO'} |")
    md_path = os.path.join(a.out, "seed_alternatives.md")
    with open(md_path, "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"\nwrote {csv_path}\nwrote {md_path}")


if __name__ == "__main__":
    main()