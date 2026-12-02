import argparse
import csv
import json
import math
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))


def load_solver(code_dir):
    sys.path.insert(0, os.path.abspath(code_dir))
    from macroplace import floorplan, quad, seed, pack, evaluate, anneal
    return floorplan, quad, seed, pack, evaluate, anneal


def describe(fp):
    return {
        "W": fp.W, "H": fp.H, "halo": fp.halo,
        "pads": [[n, x, y] for n, (x, y) in sorted(fp.pads.items())],
        "blockages": [list(b) for b in fp.blockages],
        "macros": [{"name": m.name, "w": m.w, "h": m.h, "orients": m.orients,
                    "pins": [[p, x, y] for p, (x, y) in m.pins.items()],
                    "fixed": list(fp.fixed[m.name]) if m.name in fp.fixed else None}
                   for m in sorted(fp.macros.values(), key=lambda m: m.name)],
        "nets": [{"name": n.name, "weight": n.weight,
                  "terms": [[m, p] for m, p in n.terms]} for n in fp.nets],
    }


def encode(fp, pl):
    return [[pl[m][0], pl[m][1], pl[m][2]] for m in fp.movable]


def run_case(path, budget, frames_wanted, ref_path, rng_seed, mods):
    floorplan, quad, seed, pack, evaluate, anneal = mods
    fp = floorplan.parse(path)
    out = {"name": os.path.splitext(os.path.basename(path))[0], "fp": describe(fp),
           "movable": fp.movable}

    pts = quad.quadratic_place(fp)
    out["points"] = [[pts[m][0], pts[m][1]] for m in fp.movable]
    out["phi"] = quad.phi(fp, pts)

    gp, gn, orient = seed.make_seed(fp, pts)
    out["seed"] = {"gp": gp, "gn": gn, "orient": [orient[m] for m in fp.movable]}
    packed = pack.pack_floorplan(fp, gp, gn, orient)
    full = dict(packed)
    full.update(fp.fixed)
    out["packed"] = {"pl": encode(fp, packed), "hpwl": evaluate.hpwl(fp, full),
                     "legal": evaluate.check_legal(fp, full)[0]}

    ctx = anneal.Context(fp)
    rng = random.Random(rng_seed)
    cost, real = anneal.realise(ctx, gp, gn, orient)
    out["seed_placed"] = None if real is None else {
        "pl": encode(fp, real), "hpwl": cost}

    frames = []
    state = (gp, gn, orient)
    cur_cost, cur_pl = cost, real
    best = (cur_cost, cur_pl)
    t_start = time.time()
    sa_budget = budget * 0.85
    ups = []
    n = len(gp)
    for _ in range(min(100, 10 * n)):
        c, _ = anneal.realise(ctx, *anneal.neighbour(rng, fp, *state))
        if c > cur_cost:
            ups.append(c - cur_cost)
    T0 = (sum(ups) / len(ups)) / math.log(2) if ups else 1.0
    T_end = max(T0 * 1e-5, 1e-3)
    ratio = math.log(T_end / T0)
    t_start = time.time()
    next_frame = 0.0
    step = sa_budget / frames_wanted
    it = 0
    shown = real if real is not None else packed
    while True:
        frac = (time.time() - t_start) / sa_budget
        if frac >= 1:
            break
        T = T0 * math.exp(ratio * frac)
        if frac >= next_frame / sa_budget:
            if cur_pl is not None:
                shown = cur_pl
            frames.append({"it": it, "T": T, "cost": cur_cost if cur_pl is not None else None,
                           "best": best[0] if best[1] is not None else None,
                           "pl": encode(fp, shown)})
            next_frame += step
        for _ in range(20):
            it += 1
            cand = anneal.neighbour(rng, fp, *state)
            c, p = anneal.realise(ctx, *cand)
            dc = c - cur_cost
            if dc <= 0 or rng.random() < math.exp(-dc / T):
                state, cur_cost, cur_pl = cand, c, p
                if p is not None and (best[1] is None or c < best[0]):
                    best = (c, p)

    if best[1] is None:
        best = (None, anneal.legalise(ctx, packed))
    annealed = best[1]
    full = dict(annealed)
    full.update(fp.fixed)
    out["annealed"] = {"pl": encode(fp, annealed), "hpwl": evaluate.hpwl(fp, full)}
    frames.append({"it": it, "T": T_end, "cost": out["annealed"]["hpwl"],
                   "best": out["annealed"]["hpwl"], "pl": encode(fp, annealed)})

    final = anneal.refine(ctx, annealed, time.time() + budget * 0.3)
    full = dict(final)
    full.update(fp.fixed)
    out["final"] = {"pl": encode(fp, final), "hpwl": evaluate.hpwl(fp, full),
                    "legal": evaluate.check_legal(fp, full)[0]}
    out["frames"] = frames
    out["iterations"] = it
    out["seconds"] = round(time.time() - t_start, 1)

    if ref_path and os.path.isfile(ref_path):
        with open(ref_path) as f:
            ref = json.load(f)
        out["ref"] = ref.get("ref_hpwl")
        out["ref_seed"] = ref.get("ref_seed_hpwl")
    return out


def md_tables(path):
    tables, heading, cur = [], "", None
    with open(path, encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if line.startswith("#"):
                heading = line.lstrip("#").strip()
                cur = None
                continue
            if line.startswith("|"):
                cells = [c.strip() for c in line.strip("|").split("|")]
                if all(set(c) <= set("-: ") for c in cells):
                    continue
                if cur is None:
                    cur = {"title": heading, "head": cells, "rows": []}
                    tables.append(cur)
                else:
                    cur["rows"].append(cells)
            else:
                cur = None
    return tables


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_results(folder):
    if not folder or not os.path.isdir(folder):
        return None
    out = {}
    p = os.path.join(folder, "anneal_trace_d4.csv")
    if os.path.isfile(p):
        rows = read_csv(p)
        out["trace"] = [[float(r["temperature"]), float(r["current_hpwl"]), float(r["best_hpwl"])] for r in rows]
    p = os.path.join(folder, "seed_vs_annealed_d4.md")
    if os.path.isfile(p):
        out["report1"] = md_tables(p)
    p = os.path.join(folder, "phi_vs_hpwl_d4.md")
    if os.path.isfile(p):
        out["phi"] = md_tables(p)
    p = os.path.join(folder, "seed_alternatives.csv")
    if os.path.isfile(p):
        out["seeds"] = read_csv(p)
    p = os.path.join(folder, "lcs_pack_timing.csv")
    if os.path.isfile(p):
        out["lcs"] = [[int(r["n"]), float(r["quadratic_ms"]), float(r["lcs_ms"])] for r in read_csv(p)]
    return out or None


def main():
    ap = argparse.ArgumentParser(description="Run the placer on floorplans and build viewer.html")
    ap.add_argument("fp", nargs="+", help=".fp files; add :ref.json after a file to show its reference")
    ap.add_argument("--code", default=os.path.join(HERE, "..", ".."),
                    help="folder that contains the macroplace package")
    ap.add_argument("--budget", type=float, default=20.0, help="seconds per case")
    ap.add_argument("--frames", type=int, default=240)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out", default=os.path.join(HERE, "viewer.html"))
    ap.add_argument("--results", default=os.path.join(HERE, "..", "results"),
                    help="folder with the experiment results to show in the Results view")
    a = ap.parse_args()
    mods = load_solver(a.code)
    cases = []
    for spec in a.fp:
        path, _, ref = spec.partition(":ref=")
        print(f"running {path} ...", flush=True)
        c = run_case(path, a.budget, a.frames, ref, a.seed, mods)
        print(f"  seed packed HPWL {c['packed']['hpwl']}, annealed {c['annealed']['hpwl']}, "
              f"final {c['final']['hpwl']} ({'legal' if c['final']['legal'] else 'ILLEGAL'}), "
              f"{c['iterations']} moves", flush=True)
        cases.append(c)
    with open(os.path.join(HERE, "template.html"), encoding="utf-8") as f:
        html = f.read()
    data = json.dumps(cases, separators=(",", ":"))
    html = html.replace("/*CASES*/[]", data)
    html = html.replace("/*RESULTS*/null", json.dumps(load_results(a.results), separators=(",", ":")))
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"wrote {a.out}")


if __name__ == "__main__":
    main()
