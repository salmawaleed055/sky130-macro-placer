import argparse
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from macroplace import floorplan, quad, seed, pack, evaluate, anneal, draw


def with_fixed(fp, pl):
    full = dict(pl)
    full.update(fp.fixed)
    return full


def main():
    ap = argparse.ArgumentParser(description="Report 1: HPWL of the packed seed against the annealed placement")
    ap.add_argument("fp")
    ap.add_argument("--ref", help="expected JSON with ref_hpwl and ref_seed_hpwl")
    ap.add_argument("--budget", type=float, default=anneal.TIME_BUDGET)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out", default=os.path.join(ROOT, "experiments", "results"))
    a = ap.parse_args()

    fp = floorplan.parse(a.fp)
    name = os.path.splitext(os.path.basename(a.fp))[0]
    # Round-trip the points through the printed format, exactly as `run.py quad`
    # then `run.py seed` do, so near-ties in the orientation match the graded seed.
    pts = {m: (float(x), float(y)) for m, x, y in
           (l.split() for l in quad.format_points(quad.quadratic_place(fp)).splitlines())}
    gp, gn, orient = seed.make_seed(fp, pts)

    packed = with_fixed(fp, pack.pack_floorplan(fp, gp, gn, orient))
    packed_hpwl = evaluate.hpwl(fp, packed)
    packed_legal, packed_why = evaluate.check_legal(fp, packed)

    ctx = anneal.Context(fp)
    slid_cost, slid = anneal.realise(ctx, gp, gn, orient)
    slid_hpwl = evaluate.hpwl(fp, with_fixed(fp, slid)) if slid is not None else None

    t0 = time.time()
    final = anneal.place(fp, budget=a.budget, rng_seed=a.seed)
    secs = time.time() - t0
    final_hpwl = evaluate.hpwl(fp, final)
    final_legal = evaluate.check_legal(fp, final)[0]

    ref = ref_seed = None
    if a.ref:
        with open(a.ref) as f:
            j = json.load(f)
        ref, ref_seed = j.get("ref_hpwl"), j.get("ref_seed_hpwl")

    os.makedirs(a.out, exist_ok=True)
    seed_svg = os.path.join(a.out, f"{name}_seed_packed.svg")
    final_svg = os.path.join(a.out, f"{name}_annealed.svg")
    with open(seed_svg, "w") as f:
        f.write(draw.svg(fp, packed))
    with open(final_svg, "w") as f:
        f.write(draw.svg(fp, final))

    rows = [("Packed seed (quad, seed, pack from the origin)", packed_hpwl,
             "legal" if packed_legal else "not legal: " + packed_why)]
    if slid_hpwl is not None:
        rows.append(("Packed seed slid to its best legal spot", slid_hpwl, "legal"))
    else:
        rows.append(("Packed seed slid to its best legal spot", None, "does not fit the core"))
    rows.append((f"After annealing and clean-up ({secs:.1f} s)", final_hpwl, "legal" if final_legal else "not legal"))

    lines = [f"# Report 1: seed against annealed HPWL on {name}", "",
             "| Placement | HPWL | Status |", "|---|---:|---|"]
    for label, h, status in rows:
        lines.append(f"| {label} | {h:,} | {status} |" if h is not None else f"| {label} | | {status} |")
    lines.append("")
    if ref_seed:
        lines.append(f"Reference seed HPWL: {ref_seed:,}. Ours: {packed_hpwl:,} ({packed_hpwl / ref_seed:.3f} x).")
    if ref:
        lines.append(f"Reference HPWL: {ref:,}. Bound (1.25 x): {int(1.25 * ref):,}. Ours: {final_hpwl:,} ({final_hpwl / ref:.3f} x).")
    lines.append(f"Annealing cut HPWL by {100 * (1 - final_hpwl / packed_hpwl):.1f} % against the packed seed "
                 f"({packed_hpwl / final_hpwl:.2f} x shorter).")
    lines.append("")
    lines.append("Orientations, seed against final:")
    lines.append("")
    lines.append("| Macro | Seed | Final |")
    lines.append("|---|---|---|")
    for m in fp.movable:
        lines.append(f"| {m} | {orient[m]} | {final[m][2]} |")
    lines.append("")
    lines.append(f"Pictures: `{os.path.basename(seed_svg)}` and `{os.path.basename(final_svg)}`.")
    md_path = os.path.join(a.out, f"seed_vs_annealed_{name}.md")
    with open(md_path, "w") as f:
        f.write("\n".join(lines) + "\n")

    print("\n".join(lines))
    print(f"\nwrote {md_path}\nwrote {seed_svg}\nwrote {final_svg}")


if __name__ == "__main__":
    main()
